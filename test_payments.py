import unittest
from payments_analytics import summarize, report

class PaymentsTests(unittest.TestCase):
    def test_groups(self):
        rows = summarize()
        self.assertEqual(len(rows), 4)
        self.assertEqual(sum(r["transactions"] for r in rows), 410)

    def test_contribution(self):
        for row in summarize():
            self.assertEqual(row["contribution_cents"], row["revenue_cents"] - row["cost_cents"])

    def test_report(self):
        self.assertIn("Merchant economics", report(summarize()))

if __name__ == "__main__":
    unittest.main()
