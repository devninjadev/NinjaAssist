import contextlib
import csv
import importlib.util
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


SKILLS = Path(__file__).resolve().parents[1] / 'plugins/ninjaassist/skills'


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


model = module('starter_model', SKILLS / 'financial-research/assets/model.py')
model.configure_support(SKILLS / 'ninjaassist/scripts')
survey = module('survey_summary', SKILLS / 'macro-analysis/scripts/survey_summary.py')


class UtilityLimits(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.csv = self.folder / 'responses.csv'

    def write_groups(self, rows):
        with self.csv.open('w', encoding='utf-8', newline='') as stream:
            output = csv.writer(stream)
            output.writerow(survey.COLUMNS)
            for question, respondent, value in rows:
                output.writerow(['기대', '2024', 'KR', question, '2025', '%', respondent, value])

    def groups(self):
        with survey.analysis_io.csv_rows(self.csv, strict=True) as reader:
            return survey.read_groups(reader)

    def test_survey_group_boundary(self):
        self.write_groups([('A', '1', '1'), ('A', '2', '2')])
        with patch.object(survey, 'MAX_GROUPS', 1), patch.object(survey, 'MAX_RESPONDENTS_PER_GROUP', 2):
            self.assertEqual([len(g) for g in self.groups().values()], [2])
            self.write_groups([('A', '1', '1'), ('A', '2', ''), ('A', '3', '3')])
            with self.assertRaisesRegex(ValueError, 'Respondent limit'):
                self.groups()
            self.write_groups([('A', '1', '1'), ('B', '1', '2')])
            with self.assertRaisesRegex(ValueError, 'group limit'):
                self.groups()

    def test_survey_output_boundary_is_atomic(self):
        self.write_groups([('B', '1', '3'), ('A', '1', '1'), ('A', '2', '')])
        groups = self.groups()
        expected = json.dumps([
            {**dict(zip(survey.GROUP_COLUMNS, g)), **survey.summarize(groups[g])}
            for g in sorted(groups)], ensure_ascii=False, indent=2) + '\n'
        size = len(expected.encode('utf-8'))
        for limit in (size - 1, size):
            dest = io.StringIO()
            with patch.object(survey, 'MAX_SUMMARY_BYTES', limit):
                if limit < size:
                    with self.assertRaises(ValueError):
                        survey.write_summary(groups, dest)
                    self.assertEqual(dest.getvalue(), '')
                else:
                    survey.write_summary(groups, dest)
                    self.assertEqual(dest.getvalue(), expected)

    def test_survey_output_escapes_nonprinting_label_characters(self):
        marks = "\x7f\u0085\u200e\u2028"
        question = f"경제{marks}전망"
        self.write_groups([(question, '1', '1')])
        groups = self.groups()
        dest = io.StringIO()
        survey.write_summary(groups, dest)
        serialized = dest.getvalue()
        self.assertIn(r"경제\u007f\u0085\u200e\u2028전망", serialized)
        self.assertTrue(all(char not in serialized for char in marks))
        self.assertEqual(json.loads(serialized)[0]['question'], question)
        script = SKILLS / 'macro-analysis/scripts/survey_summary.py'
        result = subprocess.run([sys.executable, '-B', script, self.csv],
                                capture_output=True, encoding='utf-8', check=True)
        self.assertEqual(result.stdout, serialized)

        escaped_size = len(serialized.encode('utf-8'))
        dest = io.StringIO()
        with patch.object(survey, 'MAX_SUMMARY_BYTES', escaped_size - 1):
            with self.assertRaisesRegex(ValueError, 'output'):
                survey.write_summary(groups, dest)
        self.assertEqual(dest.getvalue(), '')

    def test_model_calendar_has_one_canonical_ascii_schema(self):
        self.assertEqual(model.month_key("2024-05", "month"), "2024-05")
        for value in ("２０２４-05", "٢٠٢٤-05", "0000-01", "2024-13"):
            with self.subTest(value=value), self.assertRaises(model.InputError):
                model.month_key(value, "month")

    def test_model_cli_escapes_control_characters_in_errors(self):
        self.csv.write_text("month,v\n2024-01,1\n")
        display_name = self.csv.with_name("경제" + chr(9) + "자료.csv")
        self.csv.rename(display_name)
        stream = io.StringIO()
        with contextlib.redirect_stderr(stream):
            self.assertEqual(model.main([str(display_name)]), 2)
        self.assertIn(r"경제\t자료.csv", stream.getvalue())
        self.assertNotIn(chr(9), stream.getvalue())
        self.assertEqual(len(stream.getvalue().splitlines()), 1)

    def test_model_source_row_and_cell_boundaries(self):
        self.csv.write_text('month,v\n2024-01,1\n2024-02,2\n2024-03,3\n')
        for limit, value in [('MAX_MODEL_ROWS', 2), ('MAX_MODEL_CELLS', 5)]:
            with patch.object(model, limit, value):
                with self.assertRaisesRegex(model.InputError, 'Model data limit'):
                    model.load_rows(self.csv, ['month', 'v'])
        with patch.object(model, 'MAX_MODEL_ROWS', 3), patch.object(model, 'MAX_MODEL_CELLS', 6):
            self.assertEqual(len(model.load_rows(self.csv, ['month', 'v'])), 3)

    def test_model_output_over_budget_is_atomic(self):
        out, err = io.StringIO(), io.StringIO()
        with patch.object(model, 'MAX_MODEL_OUTPUT_BYTES', 2), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            self.assertEqual(model.main([str(model.DEFAULT_CSV)]), 2)
        self.assertEqual(out.getvalue(), '')

    def test_copied_model_uses_explicit_trusted_helpers(self):
        model_path = SKILLS / 'financial-research/assets/model.py'
        support = SKILLS / 'ninjaassist/scripts'
        code = self.folder / 'code'
        data = self.folder / 'data'
        code.mkdir()
        data.mkdir()
        copied_model = code / 'model.py'
        example = data / 'example.csv'
        shutil.copy2(model_path, copied_model)
        shutil.copy2(model.DEFAULT_CSV, example)
        for name in ('statistics.py', 'analysis_io.py'):
            placeholder = code / name
            placeholder.write_text('Not Python source')
        command = [sys.executable, '-I', '-S', '-B']
        args = ['--support-dir', str(support), str(example)]
        trusted = subprocess.run(command + [str(model_path), *args], capture_output=True, check=True)
        copied = subprocess.run(command + [str(copied_model), *args], cwd=data,
                                capture_output=True, check=True)
        self.assertEqual(copied.stdout, trusted.stdout)
        self.assertEqual(json.loads(copied.stdout)['counts']['source_rows'], 48)

        different = self.folder / 'different'
        different.mkdir()
        for name in ('analysis_io.py', 'analysis_consent.py'):
            (different / name).write_text('Not the matching NinjaAssist file')
        unverified = subprocess.run(
            command + [str(copied_model), '--support-dir', str(different), str(example)],
            cwd=data, capture_output=True,
        )
        self.assertEqual(unverified.returncode, 2)
        self.assertIn(b'matching NinjaAssist helper files', unverified.stderr)
        self.assertEqual(unverified.stdout, b'')

        no_support = subprocess.run(command + [str(copied_model), str(example)], cwd=data,
                                    capture_output=True)
        self.assertEqual(no_support.returncode, 2)
        self.assertIn(b'supply the trusted NinjaAssist', no_support.stderr)
        self.assertEqual(no_support.stdout, b'')

        for flags in (['-S'], ['-I']):
            with self.subTest(flags=flags):
                no_isolation = subprocess.run([sys.executable, *flags, str(copied_model), *args],
                                              cwd=data, capture_output=True)
                self.assertEqual(no_isolation.returncode, 2)
                self.assertIn(b'python3 -I -S', no_isolation.stderr)
                self.assertEqual(no_isolation.stdout, b'')


if __name__ == '__main__':
    unittest.main()
