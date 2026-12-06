import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

default = Path(__file__).resolve().parents[1]/'plugins/ninjaassist/skills/portfolio-backtest/scripts/backtest.py'
script = Path(os.environ.get('NINJAASSIST_BACKTEST_ENGINE', default)).resolve()
sys.path.insert(0,str(script.parent))
loader = importlib.util.spec_from_file_location('approval_backtest',script)
engine = importlib.util.module_from_spec(loader)
sys.modules[loader.name] = engine
loader.loader.exec_module(engine)


class CostConfirmation(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)/'prices.csv'
        self.path.write_text('date,A\n2024-01-02,100\n2024-01-03,102\n2024-02-02,103\n2024-03-04,108\n')
        self.spec = dict(mode='compare', portfolios=[dict(name='A',weights={'A':1})],
                         source='test', currency='USD',price_basis='close',initial=100)
        self.file = self.path.with_name('spec.json')

    def cli(self, spec, approved=None):
        self.file.write_text(json.dumps(spec))
        args = ['backtest',str(self.path),str(self.file)]
        if approved is not None:
            args += ['--approve-work',approved]
        out,err = io.StringIO(),io.StringIO()
        code=0
        with patch.object(sys,'argv',args),contextlib.redirect_stdout(out),contextlib.redirect_stderr(err):
            try:
                engine.main()
            except SystemExit as e:
                code=e.code
        return code,out.getvalue(),err.getvalue()

    def test_thresholds(self):
        self.assertEqual(engine.WORK_WARNING,{'compare':250000,'dca':15000000})

    def test_both_modes_consent_and_boundaries(self):
        for mode in ('compare','dca'):
            spec = self.spec if mode=='compare' else dict(self.spec,mode='dca',months=1,weights={'A':1})
            base = self.cli(spec)
            self.assertEqual(base[0],0)
            with patch.dict(engine.WORK_WARNING,{mode:1}):
                expensive = 'replay' if mode=='compare' else 'rolling_dca'
                with patch.object(engine, expensive, side_effect=AssertionError('ran before consent')):
                    code,out,err = self.cli(spec)
                    self.assertEqual((code,out),(3,''))
                    notice=json.loads(err)
                    self.assertEqual(notice['status'],'confirmation_required')
                    code,out,err=self.cli(dict(spec,approved_job=notice['job_id']))
                    self.assertEqual((code,out),(3,''))
                self.assertEqual(self.cli(spec,notice['job_id']),base)
                self.assertEqual(self.cli(dict(spec,initial=101),notice['job_id'])[0],3)
                with patch.dict(os.environ,{'NINJAASSIST_MAX_WORK_UNITS':'1'}):
                    self.assertEqual(self.cli(spec,notice['job_id'])[0],2)
                with patch.dict(engine.WORK_WARNING,{mode:notice['work_units']}):
                    self.assertEqual(self.cli(spec),base)

    def test_price_change_requires_new_confirmation(self):
        with patch.dict(engine.WORK_WARNING,compare=1):
            old=json.loads(self.cli(self.spec)[2])['job_id']
            self.path.write_text(self.path.read_text().replace(',102',',104'))
            code,out,err=self.cli(self.spec,old)
            self.assertEqual((code,out),(3,''))
            self.assertNotEqual(json.loads(err)['job_id'],old)
