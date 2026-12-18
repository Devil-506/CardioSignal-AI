import unittest
from main import ecg,analyze,experiment
class TestECG(unittest.TestCase):
    def test_regular(self): self.assertTrue(65<analyze(ecg())['heart_rate_bpm']<85)
    def test_variability(self): self.assertGreater(analyze(ecg(1,True))['rmssd_ms'],analyze(ecg(1,False))['rmssd_ms'])
    def test_short(self):
        with self.assertRaises(ValueError): analyze([0]*100)
    def test_model(self): self.assertGreaterEqual(experiment()['accuracy'],.8)

    def test_invalid_signal(self):
        import numpy as np
        for signal,fs in [(np.zeros((1000,2)),250),(np.full(1000,np.nan),250),(np.full(1000,np.inf),250),(np.zeros(1000),float('nan'))]:
            with self.assertRaises(ValueError): analyze(signal,fs)
