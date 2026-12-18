import unittest
from recorded_benchmark import match,summarize
class MatchTest(unittest.TestCase):
    def test_duplicates(self):
        self.assertEqual(match([100],[90,100,110],15)[:3],(1,2,0))
    def test_missed_and_false(self):
        self.assertEqual(match([100,200,300],[101,500],10)[:3],(1,1,2))
    def test_empty(self):
        self.assertEqual(match([], [10], 5)[:3],(0,1,0))
        self.assertIsNone(summarize(0,0,0)["f1"])
    def test_boundary(self):
        self.assertEqual(match([100,200],[85,215],15)[:3],(2,0,0))
