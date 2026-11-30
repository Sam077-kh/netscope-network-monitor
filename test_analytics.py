import unittest
import pandas as pd
from analytics import normalize_observations, summary_metrics, host_summary


class AnalyticsTests(unittest.TestCase):
    def observations(self):
        return pd.DataFrame([
            {"timestamp": "2026-11-30T11:00:00Z", "host": "github.com", "success": True, "total_ms": 100, "dns_ms": 10},
            {"timestamp": "2026-11-30T11:01:00Z", "host": "github.com", "success": True, "total_ms": 150, "dns_ms": 20},
            {"timestamp": "2026-11-30T11:02:00Z", "host": "github.com", "success": False, "total_ms": 300, "dns_ms": None},
        ])

    def test_metrics(self):
        data = normalize_observations(self.observations())
        m = summary_metrics(data)
        self.assertEqual(m["probes"], 3)
        self.assertEqual(m["successes"], 2)
        self.assertEqual(m["availability_pct"], 66.7)
        self.assertEqual(m["avg_duration_ms"], 125.0)
        self.assertEqual(m["jitter_ms"], 50.0)
        self.assertEqual(m["avg_dns_ms"], 15.0)
        self.assertEqual(len(host_summary(data)), 1)

    def test_missing_required_field(self):
        with self.assertRaisesRegex(ValueError, "Missing required"):
            normalize_observations(self.observations().drop(columns=["host"]))

    def test_invalid_success_flag(self):
        raw = self.observations()
        raw.loc[0, "success"] = "sometimes"
        with self.assertRaisesRegex(ValueError, "success"):
            normalize_observations(raw)

    def test_negative_duration(self):
        raw = self.observations()
        raw.loc[0, "total_ms"] = -5
        with self.assertRaisesRegex(ValueError, "negative"):
            normalize_observations(raw)

    def test_all_failed(self):
        raw = self.observations()
        raw["success"] = False
        metrics = summary_metrics(normalize_observations(raw))
        self.assertEqual(metrics["availability_pct"], 0.0)
        self.assertIsNone(metrics["avg_duration_ms"])
        self.assertIsNone(metrics["jitter_ms"])


if __name__ == "__main__":
    unittest.main()
