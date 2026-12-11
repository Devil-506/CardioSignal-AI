import unittest
from public_benchmark import match,scores
class TestBenchmark(unittest.TestCase):
    def test_one_to_one(self):
        self.assertEqual(match([100,200],[95,103,205,300],10),(2,2,0))
    def test_empty(self):
        self.assertEqual(match([],[],10),(0,0,0));self.assertIsNone(scores(0,0,0)["f1"])
