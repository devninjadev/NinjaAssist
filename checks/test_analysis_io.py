import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "plugins/ninjaassist/skills/ninjaassist/scripts"
sys.path.insert(0, str(SCRIPTS))
import analysis_io as limits


class AnalysisIOTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "input"

    def rows(self):
        with limits.csv_rows(self.path) as reader:
            return reader.fieldnames, list(reader), reader.line_num

    def test_quoted_csv_and_missing_cell(self):
        self.path.write_bytes(b'\xef\xbb\xbfa,b\r\nx,"first\r\nsecond"\r\ny\r')
        self.assertEqual(self.rows(), (["a", "b"], [{"a": "x", "b": "first\r\nsecond"},
                                                   {"a": "y", "b": None}], 4))

    def test_csv_boundaries(self):
        data = b'a,b\n"x\ny",2\nq,r\n'
        self.path.write_bytes(data)
        for setting, boundary in (
            ("MAX_CSV_BYTES", len(data)), ("MAX_CSV_ROWS", 2), ("MAX_CSV_COLUMNS", 2),
            ("MAX_CSV_CELLS", 4), ("MAX_FIELD_CHARS", 3), ("MAX_RECORD_CHARS", 8),
            ("MAX_PHYSICAL_LINES", 4),
        ):
            with self.subTest(setting=setting):
                with patch.object(limits, setting, boundary):
                    self.assertEqual(len(self.rows()[1]), 2)
                with patch.object(limits, setting, boundary - 1):
                    with self.assertRaisesRegex(ValueError, "exceeds limit"):
                        self.rows()

    def test_json_depth_and_string_escapes(self):
        content = {"with\"quotes": ["braces [{ and escapes \\ and quote \""]}
        self.path.write_text(json.dumps(content))
        with patch.object(limits, "MAX_JSON_DEPTH", 2):
            self.assertEqual(limits.read_json(self.path), content)
        with patch.object(limits, "MAX_JSON_DEPTH", 1):
            with self.assertRaisesRegex(ValueError, "JSON depth"):
                limits.read_json(self.path)

    def test_json_shape_rejected_before_decode(self):
        self.path.write_text('{"a":[1,2]}')
        for name, limit in (("MAX_JSON_TOKENS", 4), ("MAX_JSON_BYTES", 5),
                            ("MAX_FIELD_CHARS", 0)):
            with self.subTest(name=name), patch.object(limits, name, limit):
                with patch.object(json, "loads", side_effect=AssertionError("decoded too early")):
                    with self.assertRaisesRegex(ValueError, "exceeds limit"):
                        limits.read_json(self.path)

    def test_non_regular_inputs(self):
        with self.assertRaisesRegex(ValueError, "regular file"):
            limits.read_json(self.path.parent)
        if hasattr(os, "mkfifo"):
            os.mkfifo(self.path)
            with self.assertRaisesRegex(ValueError, "regular file"):
                self.rows()

    def test_readers_refuse_file_and_directory_symlinks(self):
        actual = self.path.parent / "actual"
        actual.mkdir()
        record = actual / "record"
        record.write_text("a\n1\n")
        leaf_link = self.path.parent / "file-link"
        leaf_link.symlink_to(record)
        directory_link = self.path.parent / "directory-link"
        directory_link.symlink_to(actual, target_is_directory=True)
        for path in (leaf_link, directory_link / "record"):
            with self.subTest(path=path.name):
                with self.assertRaisesRegex(ValueError, "symbolic links"):
                    with limits.csv_rows(path):
                        self.fail("linked input reached the CSV parser")
                with self.assertRaisesRegex(ValueError, "symbolic links"):
                    limits.read_json(path)

    def test_relative_input_opens_from_current_directory(self):
        self.path.write_text('{"rows": 1}')
        original = os.getcwd()
        try:
            os.chdir(self.path.parent)
            self.assertEqual(limits.read_json("./input"), {"rows": 1})
        finally:
            os.chdir(original)

    def test_platform_without_no_follow_support_refuses_input(self):
        self.path.write_text('{"rows": 1}')
        with patch.object(os, "supports_dir_fd", set()):
            with self.assertRaisesRegex(ValueError, "requires descriptor-relative no-follow"):
                limits.read_json(self.path)

    def test_input_readers_use_descriptor_size(self):
        for data, read in ((b"a\n1\n", self.rows),
                           (b'{"a": 1}', lambda: limits.read_json(self.path))):
            with self.subTest(read=read), patch.object(limits, "_ByteReader", wraps=limits._ByteReader) as reader:
                self.path.write_bytes(data)
                read()
                self.assertEqual(reader.call_args.args[1], len(data))

    def test_snapshot_reader_rejects_bytes_beyond_its_end(self):
        snapshot_size = 3
        with io.BufferedReader(limits._ByteReader(io.BytesIO(b"data"), snapshot_size)) as reader:
            with self.assertRaisesRegex(ValueError, "input changed while reading"):
                reader.read()

    def test_verified_descriptor_and_changed_file(self):
        self.path.write_text("a\n1\n")
        seen = []
        token = limits.INPUT_GUARD.set(lambda path, info: seen.append((path, info.st_ino)))
        try:
            self.rows()
        finally:
            limits.INPUT_GUARD.reset(token)
        self.assertEqual(seen, [(self.path, self.path.stat().st_ino)] * 2)
        with self.assertRaisesRegex(ValueError, "input changed"):
            with limits.csv_rows(self.path) as reader:
                self.assertEqual(next(reader), {"a": "1"})
                with self.path.open("ab") as stream:
                    stream.write(b"2\n")

    def test_output_counts_bytes_and_preserves_previous_write(self):
        sink = io.StringIO()
        writer = limits.BoundedTextWriter(sink, limit=4)
        self.assertEqual(writer.write("한"), 1)
        with self.assertRaisesRegex(ValueError, "output UTF-8 bytes"):
            writer.write("글")
        self.assertEqual(sink.getvalue(), "한")
        writer.write("!")
        self.assertEqual(writer.written, 4)


if __name__ == "__main__":
    unittest.main()
