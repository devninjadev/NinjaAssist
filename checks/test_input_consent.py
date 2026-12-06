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
                    with self.assertRaisesRegex(ValueError,'input limit'):
                        read(job)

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
