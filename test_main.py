import unittest
from main import ecg,analyze,experiment
class TestECG(unittest.TestCase):
    def test_regular(self): self.assertTrue(65<analyze(ecg())['heart_rate_bpm']<85)
    def test_variability(self): self.assertGreater(analyze(ecg(1,True))['rmssd_ms'],analyze(ecg(1,False))['rmssd_ms'])
    def test_short(self):
        with self.assertRaises(ValueError): analyze([0]*100)
    def test_model(self): self.assertGreaterEqual(experiment()['accuracy'],.8)
