from validation import evaluate
import unittest
class TestValidation(unittest.TestCase):
    def test_stress_report(self):
        r=evaluate();self.assertEqual(len(r['conditions']),4)
        for case in r['conditions']:
            self.assertEqual(sum(map(sum,case['confusion_matrix'])),40)
            self.assertTrue(0<=case['balanced_accuracy']<=1)
