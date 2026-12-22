import unittest
from telemetry import sample, summarize

class ResourceTests(unittest.TestCase):
    def test_multicore(self):
        before = dict(sample(), time=20, identity=5, ticks=100)
        after = dict(before, time=21, ticks=450)
        self.assertEqual(summarize(before,after,100)["cpu_percent"],350)
        after["identity"] = 6
        self.assertIsNone(summarize(before,after,100)["cpu_percent"])

    def test_missing(self):
        before = sample(None, "no-such-sensor")
        self.assertTrue(all(v is None for v in summarize(before,sample()).values()))
