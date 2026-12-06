import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]/'plugins/ninjaassist/skills'
sys.path.insert(0, str(ROOT/'ninjaassist/scripts'))
import analysis_consent as consent
import analysis_io


class InputConsent(unittest.TestCase):
    def test_boundary_resume_and_change(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root)/'small.csv'
            path.write_text('a\n1\n')
            def read(approval=None):
                with consent.input_consent('model', [(path,'csv')], ['2025-01'], approval):
                    with analysis_io.csv_rows(path) as reader:
                        return list(reader)
            with patch.object(consent,'CSV_WARNING_BYTES',4):
                self.assertEqual(read(), [{'a':'1'}])
            with patch.object(consent,'CSV_WARNING_BYTES',3):
                with self.assertRaises(consent.InputConfirmationRequired) as first:
                    read()
                job = json.loads(str(first.exception))['job_id']
                self.assertEqual(read(job), [{'a':'1'}])
                path.write_text('a\n2\n3\n')
                with self.assertRaises(consent.InputConfirmationRequired):
                    read(job)
                with patch.object(analysis_io, 'MAX_CSV_BYTES', 3):
                    with self.assertRaisesRegex(ValueError,'input bytes exceeds limit'):
                        read(job)

    def test_approval_is_bound_to_file_role_and_order(self):
        with tempfile.TemporaryDirectory() as root:
            prices = Path(root)/"prices.csv"
            settings = Path(root)/"settings.json"
            prices.write_text("date,A\n2024-01-02,100\n")
            settings.write_text('{"mode":"compare"}')
            files = [(prices, "csv"), (settings, "json")]
            with patch.object(consent, "CSV_WARNING_BYTES", 1), patch.object(consent, "JSON_WARNING_BYTES", 1):
                with self.assertRaises(consent.InputConfirmationRequired) as pending:
                    with consent.input_consent("backtest", files, [], None):
                        self.fail("missing approval")
                approved = json.loads(str(pending.exception))["job_id"]
                with consent.input_consent("backtest", files, [], approved):
                    pass
                for changed in (list(reversed(files)), [(prices, "json"), (settings, "csv")]):
                    with self.assertRaises(consent.InputConfirmationRequired) as revised:
                        with consent.input_consent("backtest", changed, [], approved):
                            self.fail("stale approval accepted")
                    self.assertNotEqual(json.loads(str(revised.exception))["job_id"], approved)

    def test_replaced_before_open(self):
        with tempfile.TemporaryDirectory() as root:
            path=Path(root)/'small.csv'
            path.write_text('a\n1\n')
            with consent.input_consent('survey', [(path,'csv')], [], None):
                other=Path(root)/'other.csv'
                other.write_text('a\n1\n')
                os.replace(other,path)
                with self.assertRaisesRegex(ValueError,'changed'):
                    with analysis_io.csv_rows(path) as reader:
                        list(reader)

    def test_preflight_refuses_symlinks_even_for_small_files(self):
        with tempfile.TemporaryDirectory() as root:
            actual = Path(root)/"small.csv"
            actual.write_text("a\n1\n")
            link = Path(root)/"link.csv"
            link.symlink_to(actual)
            with self.assertRaisesRegex(ValueError, "symbolic links"):
                with consent.input_consent("survey", [(link, "csv")], [], None):
                    self.fail("preflight accepted a link")

    def test_consent_does_not_allow_later_symbolic_link(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root)/"small.csv"
            path.write_text("a\n1\n")
            target = Path(root)/"target.csv"
            with consent.input_consent("survey", [(path, "csv")], [], None):
                path.rename(target)
                path.symlink_to(target)
                with self.assertRaisesRegex(ValueError, "symbolic links"):
                    with analysis_io.csv_rows(path):
                        self.fail("an input replaced with a link reached the parser")
