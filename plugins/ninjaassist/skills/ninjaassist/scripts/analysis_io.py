"""Resource limits for NinjaAssist's packaged analysis tools (Python 3.8+)."""
import argparse
import csv
import io
import json
import os
import stat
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


def regular_size(path, maximum):
    info = os.stat(path)
    _check_regular(info, maximum)
    return info.st_size


@contextmanager
def _open_regular(path, maximum):
    regular_size(path, maximum)
    flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOCTTY", 0)
    with os.fdopen(os.open(path, flags | getattr(os, "O_BINARY", 0)), "rb", buffering=0) as stream:
        info = os.fstat(stream.fileno())
        _check_regular(info, maximum)
        guard = INPUT_GUARD.get()
        if guard is not None:
            guard(path, info)
        with io.BufferedReader(_ByteReader(stream, info.st_size)) as snapshot:
            yield snapshot
        final = os.fstat(stream.fileno())
        _check_regular(final, maximum)
        if (info.st_size, info.st_mtime_ns) != (final.st_size, final.st_mtime_ns):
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
