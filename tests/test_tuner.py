import tempfile
import unittest
from pathlib import Path
from tuner import KEYS, apply, restore, TunerError, plan

class Fake:
    def __init__(self): self.values=dict.fromkeys(KEYS,''); self.writes=[]; self.fail=None; self.device='test'
    def identity(self): return {'serial':self.device,'model':'Quest 3S','build':'test'}
    def get(self,k): return self.values[k]
    def put(self,k,v):
        self.values[k]=v; self.writes.append((k,v))
        if self.fail==k: self.fail=None; raise TunerError('simulated failed write after mutation')

class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.state=Path(self.tmp.name)/'state.json'; self.adb=Fake()
    def test_preview(self):
        apply(self.adb,'detail',state=self.state); self.assertFalse(self.adb.writes); self.assertFalse(self.state.exists())
    def test_restore(self):
        self.adb.values[KEYS[0]]='1800'; before=self.adb.values.copy(); apply(self.adb,'balanced',commit=True,state=self.state); self.assertTrue(self.state.exists()); restore(self.adb,self.state); self.assertEqual(self.adb.values,before); self.assertFalse(self.state.exists())
    def test_failure_after_write(self):
        self.adb.fail=KEYS[1]; before=self.adb.values.copy()
        with self.assertRaises(TunerError): apply(self.adb,'detail',commit=True,state=self.state)
        self.assertEqual(self.adb.values,before); self.assertFalse(self.state.exists())
    def test_pending_refused(self):
        apply(self.adb,'balanced',commit=True,state=self.state)
        with self.assertRaises(TunerError): apply(self.adb,'comfort',commit=True,state=self.state)
    def test_different_headset(self):
        apply(self.adb,'balanced',commit=True,state=self.state); self.adb.device='other'
        with self.assertRaises(TunerError): restore(self.adb,self.state)
        self.assertTrue(self.state.exists())
    def test_clocks_only_opt_in(self):
        self.assertNotIn(KEYS[3],plan('comfort')); self.assertEqual(plan('comfort',True)[KEYS[3]],'3')
    def test_bad_rate(self):
        with self.assertRaises(TunerError): plan('detail',rate=120)
    def test_unexpected_original(self):
        self.adb.values[KEYS[0]]='unexpected';
        with self.assertRaises(TunerError): apply(self.adb,'detail',commit=True,state=self.state)
        self.assertFalse(self.adb.writes)
    def test_lock(self):
        self.state.with_suffix('.json.lock').touch()
        with self.assertRaises(TunerError): apply(self.adb,'detail',state=self.state)

    def test_restore_failure_retains_journal(self):
        apply(self.adb,'comfort',commit=True,state=self.state)
        self.adb.fail=KEYS[0]
        with self.assertRaises(TunerError): restore(self.adb,self.state)
        self.assertTrue(self.state.exists()); restore(self.adb,self.state); self.assertFalse(self.state.exists())

class AdbTransportTests(unittest.TestCase):
    def test_empty_restore_quoted_and_verified(self):
        from tuner import Adb
        from unittest.mock import patch
        a=Adb('test')
        with patch.object(a,'run',return_value='') as run:
            a.put(KEYS[0],'')
            self.assertEqual(run.call_args_list[0].args,('shell',f"setprop {KEYS[0]} ''")); self.assertEqual(run.call_args_list[1].args,('shell','getprop',KEYS[0]))
    def test_readback_mismatch(self):
        from tuner import Adb
        from unittest.mock import patch
        a=Adb('test')
        with patch.object(a,'run',return_value='unmatched'):
            with self.assertRaises(TunerError): a.put(KEYS[0],'1680')
    def test_unauthorized_and_multiple(self):
        from tuner import Adb
        from unittest.mock import patch
        for output in ['List of devices attached\nabc unauthorized','List of devices attached\na device\nb device']:
            a=Adb()
            with patch.object(a,'run',return_value=output):
                with self.assertRaises(TunerError): a.connect()
    def test_wrong_model(self):
        from tuner import Adb
        from unittest.mock import patch
        a=Adb('test')
        with patch.object(a,'connect'),patch.object(a,'get',return_value='Pixel 8'):
            with self.assertRaises(TunerError): a.identity()
