"""Resource limits for NinjaAssist's packaged analysis tools (Python 3.8+)."""
import argparse
import csv
import errno
import io
import json
import os
import stat
import sys
import unicodedata
from contextlib import contextmanager
from contextvars import ContextVar

MAX_CSV_BYTES = 32 * 1024 * 1024
MAX_JSON_BYTES = 1024 * 1024
MAX_CSV_ROWS = 100_000
MAX_CSV_COLUMNS = 512
MAX_CSV_CELLS = 1_000_000
MAX_PHYSICAL_LINES = 200_000
MAX_FIELD_CHARS = 16_384
MAX_RECORD_CHARS = 131_072
MAX_JSON_DEPTH = 32
MAX_JSON_TOKENS = 65_536
MAX_OUTPUT_BYTES = 32 * 1024 * 1024

INPUT_GUARD = ContextVar("input_guard", default=None)


def terminal_text(value):
    return "".join(
        ascii(char)[1:-1] if unicodedata.category(char) in {"Cc", "Cf", "Cs", "Zl", "Zp"} else char
        for char in str(value)
    )


class AnalysisArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        super().error(terminal_text(message))


def _limit(quantity, maximum):
    raise ValueError("{} exceeds limit {}; narrow or split the input".format(quantity, maximum))


def _check_regular(info, maximum):
    if not stat.S_ISREG(info.st_mode):
        raise ValueError("input must be a regular file")
    if info.st_size > maximum:
        _limit("input bytes", maximum)


def file_identity(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def _open_component(name, flags, parent):
    try:
        return os.open(name, flags, dir_fd=parent)
    except OSError as error:
        if error.errno in (errno.ELOOP, errno.ENOTDIR):
            raise ValueError("input path cannot contain symbolic links or non-directory parents") from None
        raise


def _system_alias(root, parts):
    # Reopen known OS-managed macOS aliases at fixed destinations, never
    # following the link target as a path supplied by the filesystem.
    if sys.platform != "darwin" or parts[0] not in {"var", "tmp", "etc"}:
        return parts
    info = os.stat(parts[0], dir_fd=root, follow_symlinks=False)
    if not stat.S_ISLNK(info.st_mode):
        return parts
    target = "private/" + parts[0]
    if os.readlink(parts[0], dir_fd=root) not in {target, "/" + target}:
        raise ValueError("input path cannot contain symbolic links")
    return ["private", *parts]


@contextmanager
def _regular_fd(path, maximum):
    if not (os.open in os.supports_dir_fd and os.stat in os.supports_dir_fd
            and os.stat in os.supports_follow_symlinks
            and hasattr(os, "O_NOFOLLOW") and hasattr(os, "O_DIRECTORY")):
        raise ValueError("secure input opening requires descriptor-relative no-follow support")
    name = os.fsdecode(path)
    parts = [part for part in name.split(os.sep) if part]
    if not parts or name.endswith(os.sep):
        raise ValueError("input must be a regular file")
    absolute = os.path.isabs(name)
    directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    parent = os.open(os.sep if absolute else ".", directory_flags)
    try:
        if absolute:
            parts = _system_alias(parent, parts)
        for component in parts[:-1]:
            directory = _open_component(component, directory_flags, parent)
            os.close(parent)
            parent = directory
        leaf = parts[-1]
        observed = os.stat(leaf, dir_fd=parent, follow_symlinks=False)
        if stat.S_ISLNK(observed.st_mode):
            raise ValueError("input path cannot contain symbolic links")
        _check_regular(observed, maximum)
        flags = os.O_RDONLY | os.O_NOFOLLOW | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOCTTY", 0)
        fd = _open_component(leaf, flags, parent)
        try:
            opened = os.fstat(fd)
            _check_regular(opened, maximum)
            if file_identity(opened) != file_identity(observed):
                raise ValueError("input changed before opening; retry with a stable copy")
            yield fd, opened
        finally:
            os.close(fd)
    finally:
        os.close(parent)


def regular_input_info(path, maximum):
    with _regular_fd(path, maximum) as (_, info):
        return info


@contextmanager
def _open_regular(path, maximum):
    with _regular_fd(path, maximum) as (fd, info):
        guard = INPUT_GUARD.get()
        if guard is not None:
            guard(path, info)
        with os.fdopen(fd, "rb", buffering=0, closefd=False) as stream:
            with io.BufferedReader(_ByteReader(stream, info.st_size)) as snapshot:
                yield snapshot
        final = os.fstat(fd)
        _check_regular(final, maximum)
        if file_identity(info) != file_identity(final):
            raise ValueError("input changed while reading; retry with a stable copy")
        if guard is not None:
            guard(path, final)


class _ByteReader(io.RawIOBase):
    def __init__(self, source, snapshot_size):
        self.source = source
        self.remaining = snapshot_size

    def readable(self):
        return True

    def readinto(self, buffer):
        count = self.source.readinto(memoryview(buffer)[:self.remaining + 1])
        if count > self.remaining:
            raise ValueError("input changed while reading; retry with a stable copy")
        self.remaining -= count
        return count


class _RecordLines:
    def __init__(self, stream):
        self.stream = stream
        self.record_chars = 0
        self.count = 0

    def __iter__(self):
        return self

    def __next__(self):
        line = self.stream.readline(MAX_RECORD_CHARS - self.record_chars + 1)
        if not line:
            raise StopIteration
        self.count += 1
        if self.count > MAX_PHYSICAL_LINES:
            _limit("CSV physical lines", MAX_PHYSICAL_LINES)
        self.record_chars += len(line)
        if self.record_chars > MAX_RECORD_CHARS:
            _limit("CSV record characters", MAX_RECORD_CHARS)
        return line


class _CSVRows:
    def __init__(self, stream, strict):
        self.lines = _RecordLines(stream)
        self.reader = csv.reader(self.lines, strict=strict)
        self.rows = self.cells = 0
        self.fieldnames = next(self.reader, None)
        if self.fieldnames is not None:
            self._check_fields(self.fieldnames)

    @property
    def line_num(self):
        return self.reader.line_num

    @staticmethod
    def _check_fields(fields):
        if len(fields) > MAX_CSV_COLUMNS:
            _limit("CSV columns", MAX_CSV_COLUMNS)
        if any(len(field) > MAX_FIELD_CHARS for field in fields):
            _limit("CSV field characters", MAX_FIELD_CHARS)

    def __iter__(self):
        return self

    def __next__(self):
        while True:
            self.lines.record_chars = 0
            fields = next(self.reader)
            if fields:
                break
        self._check_fields(fields)
        self.rows += 1
        if self.rows > MAX_CSV_ROWS:
            _limit("CSV rows", MAX_CSV_ROWS)
        names = self.fieldnames
        self.cells += max(len(names), len(fields))
        if self.cells > MAX_CSV_CELLS:
            _limit("CSV cells", MAX_CSV_CELLS)
        row = dict(zip(names, fields))
        if len(fields) > len(names):
            row[None] = fields[len(names):]
        elif len(fields) < len(names):
            row.update(dict.fromkeys(names[len(fields):]))
        return row


@contextmanager
def csv_rows(path, strict=False):
    with _open_regular(path, MAX_CSV_BYTES) as buffer:
        with io.TextIOWrapper(buffer, encoding="utf-8-sig", newline="") as stream:
            yield _CSVRows(stream, strict)


def _json_shape(text):
    depth = tokens = 0
    i = 0
    size = len(text)
    while i < size:
        char = text[i]
        i += 1
        if char.isspace() or char in ",:":
            continue
        if char in "]}":
            depth -= 1
            if depth < 0:
                raise ValueError("unbalanced JSON container")
            continue
        tokens += 1
        if tokens > MAX_JSON_TOKENS:
            _limit("JSON containers and scalar tokens", MAX_JSON_TOKENS)
        if char in "[{":
            depth += 1
            if depth > MAX_JSON_DEPTH:
                _limit("JSON depth", MAX_JSON_DEPTH)
        elif char == '"':
            start = i
            while i < size and text[i] != '"':
                i += 2 if text[i] == "\\" else 1
                if i - start > MAX_FIELD_CHARS:
                    _limit("JSON string source characters", MAX_FIELD_CHARS)
            i += 1
        else:
            start = i - 1
            while i < size and not text[i].isspace() and text[i] not in ',:[]{}"':
                i += 1
            if i - start > 1024:
                _limit("JSON primitive token characters", 1024)


def read_json(path):
    with _open_regular(path, MAX_JSON_BYTES) as stream:
        raw = stream.read()
    text = raw.decode("utf-8-sig")
    _json_shape(text)
    return json.loads(text)


class BoundedTextWriter:
    """Check UTF-8 bytes before appending to a private spool."""
    def __init__(self, stream, limit=None):
        self.stream = stream
        self.limit = MAX_OUTPUT_BYTES if limit is None else limit
        self.written = 0

    def write(self, value):
        remaining = self.limit - self.written
        if len(value) > remaining:
            _limit("output UTF-8 bytes", self.limit)
        length = len(value.encode("utf-8"))
        if length > remaining:
            _limit("output UTF-8 bytes", self.limit)
        count = self.stream.write(value)
        self.written += length
        return count
