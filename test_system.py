import unittest
from dataclasses import replace
from system import Assumptions, project, break_even, scenarios, render

class FinancialModelTests(unittest.TestCase):
    def test_first_month(self):
        row = project(Assumptions())[0]
        self.assertAlmostEqual(row["revenue"], 4600)
        self.assertAlmostEqual(row["variable"], 1600)
        self.assertAlmostEqual(row["contribution"], 3000)
        self.assertAlmostEqual(row["cash"], 17000)

    def test_cash_rollforward(self):
        a = Assumptions()
        rows = project(a)
        self.assertAlmostEqual(rows[-1]["cash"], a.opening_cash + sum(r["net"] for r in rows))

    def test_break_even(self):
        self.assertAlmostEqual(break_even(Assumptions()), 4000 / 0.0006)
        self.assertIsNone(break_even(replace(Assumptions(), net_bps=3)))

    def test_scenarios(self):
        paths = {k: project(v) for k,v in scenarios().items()}
        self.assertLess(paths["Downside"][-1]["cash"], paths["Base"][-1]["cash"])
        self.assertLess(paths["Base"][-1]["cash"], paths["Upside"][-1]["cash"])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            project(replace(Assumptions(), growth=-1))

    def test_report(self):
        svg, html = render()
        self.assertIn("<svg", svg)
        self.assertIn("Downside scenario", html)

if __name__ == "__main__":
    unittest.main()
