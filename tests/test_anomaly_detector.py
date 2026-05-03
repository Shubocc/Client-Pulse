import sys
import os
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from agent.anomaly_detector import detect_anomalies


class TestAnomalyDetector(unittest.TestCase):

    def test_cpa_threshold_breach_returns_high_severity_problem(self):
        """CPA crossing the absolute ceiling should fire a high-severity problem."""
        profile = {
            "key_metrics": {
                "google_ads": {
                    "cpa": {"target": 45, "alert_if_above": 54}
                }
            }
        }
        today = {"google_ads": {"cpa": 62}}
        yesterday = {"google_ads": {"cpa": 44}}

        anomalies = detect_anomalies(profile, today, yesterday)

        self.assertEqual(len(anomalies), 1)
        a = anomalies[0]
        self.assertEqual(a["metric"], "cpa")
        self.assertEqual(a["type"], "problem")
        self.assertTrue(a["threshold_breached"])
        self.assertEqual(a["severity"], "high")

    def test_organic_sessions_spike_returns_win(self):
        """A 45% session spike against a 30% spike threshold should fire a win."""
        profile = {
            "key_metrics": {
                "seo": {
                    "organic_sessions": {"alert_on_drop_pct": 20, "alert_on_spike_pct": 30}
                }
            }
        }
        today = {"seo": {"organic_sessions": 1450}}
        yesterday = {"seo": {"organic_sessions": 1000}}

        anomalies = detect_anomalies(profile, today, yesterday)

        self.assertEqual(len(anomalies), 1)
        a = anomalies[0]
        self.assertEqual(a["metric"], "organic_sessions")
        self.assertEqual(a["type"], "win")

    def test_normal_day_returns_empty_list(self):
        """No anomalies should fire when all metrics stay within their thresholds."""
        profile = {
            "key_metrics": {
                "google_ads": {
                    "cpa": {"target": 45, "alert_if_above": 54},
                    "roas": {"target": 3.5, "alert_if_below": 2.8},
                },
                "seo": {
                    "organic_sessions": {"alert_on_drop_pct": 20, "alert_on_spike_pct": 30}
                },
            }
        }
        today = {
            "google_ads": {"cpa": 46.0, "roas": 3.2},
            "seo": {"organic_sessions": 3000},
        }
        yesterday = {
            "google_ads": {"cpa": 45.0, "roas": 3.3},
            "seo": {"organic_sessions": 2950},
        }

        anomalies = detect_anomalies(profile, today, yesterday)

        self.assertEqual(anomalies, [])


if __name__ == "__main__":
    unittest.main()
