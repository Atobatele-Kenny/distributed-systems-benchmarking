import unittest
from benchmark.runner import percentile, trial, experiment, work

class BenchmarkTests(unittest.TestCase):
    def test_percentile(self):
        self.assertEqual(percentile([4,1,3,2],50),2)
        self.assertEqual(percentile([4,1,3,2],95),4)
    def test_invalid_percentile(self):
        with self.assertRaises(ValueError):
            percentile([],95)
    def test_cpu(self):
        self.assertGreaterEqual(work("cpu",10,0,b"x"),0)
    def test_invalid_workload(self):
        with self.assertRaises(ValueError):
            work("invalid",10,0,b"x")
    def test_process_trial(self):
        r=trial("wait",2,8,3,10,0.001,16)
        self.assertEqual(r["requests"],8)
        self.assertGreater(r["throughput"],0)
        self.assertLessEqual(r["p50_ms"],r["p95_ms"])
        self.assertLessEqual(r["p95_ms"],r["p99_ms"])
    def test_invalid_parameters(self):
        with self.assertRaises(ValueError):
            trial("cpu",0,8,3)
    def test_baseline(self):
        r=experiment([1],4,2,1,10,0.001,16)
        self.assertEqual(len(r["trials"]),2)
        self.assertTrue(all(s["speedup"]==1 for s in r["summary"]))
