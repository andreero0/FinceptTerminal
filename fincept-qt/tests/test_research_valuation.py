"""Financial invariants and independent hand calculations for valuation arithmetic."""
import copy
import importlib.util
import json
from pathlib import Path
import unittest

MODULE = Path(__file__).resolve().parents[1] / "scripts" / "fincept_mcp" / "research_valuation.py"
SPEC = importlib.util.spec_from_file_location("research_valuation", MODULE)
valuation = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(valuation)


def enterprise():
    return {
        "method": "enterprise_fcff",
        "valuation_date": "2026-11-11",
        "currency": "USD",
        "amount_unit": "millions",
        "annual_cash_flows": [10, 20],
        "discount_rate": 0.10,
        "share_count": 10000000,
        "share_basis": "Ten million fully diluted shares; no outstanding convertible claims",
        "current_cash": 30,
        "current_debt": 12,
        "current_other_claims": 3,
        "terminal_value": {"method": "perpetuity_growth", "next_year_fcff": 21, "growth_rate": 0.05},
        "sources": ["https://example.test/financial-statements"],
        "assumptions": ["Year-one/two FCFF are after explicit tax, reinvestment and working capital forecasts.", "10% WACC and 5% terminal growth are illustrative assumptions."],
    }


def equity():
    args = enterprise()
    args["method"] = "equity_exit_wealth"
    for key in ("current_cash", "current_debt", "current_other_claims"):
        del args[key]
    args.update({
        "annual_cash_flows": [0, 0, 0, 0, 0],
        "discount_rate": 0.15,
        "terminal_cash": 100,
        "terminal_debt": 0,
        "terminal_other_claims": 0,
        "terminal_value": {"method": "enterprise_exit_multiple", "metric": "fcff", "metric_amount": 20, "multiple": 10},
    })
    return args


class ValuationTests(unittest.TestCase):
    def test_enterprise_fcff_hand_calculation(self):
        result = valuation.calculate(enterprise())
        # 10/1.1 + 20/1.21 + (21/.05)/1.21 + 30 - 12 - 3.
        self.assertAlmostEqual(result["equity_value"], 387.7272727272727, places=10)
        self.assertAlmostEqual(result["per_share"], 38.77272727272727, places=10)
        self.assertAlmostEqual(result["terminal"]["enterprise_value"], 420)
        self.assertAlmostEqual(result["periods"][0]["present_value"], 9.09090909090909)
        self.assertAlmostEqual(result["periods"][1]["present_value"], 16.52892561983471)
        self.assertEqual(result["discount_rate_type"], "wacc")
        self.assertEqual(result["cash_debt_bridge"]["present_value"], 15)
        self.assertEqual(result["periods"][-1]["payment_date"], "2028-11-11")

    def test_future_cash_is_discounted_with_terminal_ev_regression(self):
        result = valuation.calculate(equity())
        # 1.15^5 = 2.0113571875. Both EV 200 and future cash 100 must divide by it.
        self.assertAlmostEqual(result["cash_debt_bridge"]["present_value"], 49.717673529829, places=10)
        self.assertAlmostEqual(result["equity_value"], 149.153020589487, places=10)
        self.assertAlmostEqual(result["per_share"], 14.9153020589487, places=10)
        old_wrong_value = 200 / 2.0113571875 + 100
        self.assertNotAlmostEqual(result["equity_value"], old_wrong_value)
        self.assertAlmostEqual(old_wrong_value - result["equity_value"], 50.282326470171, places=10)

    def test_equity_distributions_and_terminal_claims_hand_calculation(self):
        args = equity()
        args.update(annual_cash_flows=[5, 10], discount_rate=0.10, terminal_cash=30, terminal_debt=20, terminal_other_claims=5)
        result = valuation.calculate(args)
        # 5/1.1 + 10/1.21 + (200+30-20-5)/1.21.
        self.assertAlmostEqual(result["equity_value"], 182.23140495867767, places=10)
        self.assertAlmostEqual(result["terminal"]["equity_value"], 205)
        self.assertEqual(result["cash_flow_type"], "shareholder_distributions")
        self.assertEqual(result["discount_rate_type"], "cost_of_equity")
        self.assertIsNone(result["operating_enterprise_value"])

    def test_same_economics_in_units_or_millions(self):
        args = enterprise()
        expected = valuation.calculate(args)
        args["amount_unit"] = "units"
        args["annual_cash_flows"] = [10000000, 20000000]
        args["current_cash"], args["current_debt"], args["current_other_claims"] = 30000000, 12000000, 3000000
        args["terminal_value"]["next_year_fcff"] = 21000000
        actual = valuation.calculate(args)
        self.assertAlmostEqual(actual["per_share"], expected["per_share"], places=10)
        self.assertAlmostEqual(actual["equity_value"] / 1000000, expected["equity_value"], places=10)

    def test_current_cash_added_once_without_discounting(self):
        args = enterprise()
        base = valuation.calculate(args)["equity_value"]
        args["current_cash"] += 10
        self.assertAlmostEqual(valuation.calculate(args)["equity_value"] - base, 10)

    def test_each_terminal_claim_discounted_once(self):
        args = equity()
        base = valuation.calculate(args)["equity_value"]
        for field, sign in (("terminal_cash", 1), ("terminal_debt", -1), ("terminal_other_claims", -1)):
            case = copy.deepcopy(args)
            case[field] += 10
            self.assertAlmostEqual(valuation.calculate(case)["equity_value"] - base, sign * 4.9717673529829, places=10)

    def test_higher_discount_rate_reduces_positive_future_equity(self):
        low, high = equity(), equity()
        high["discount_rate"] = 0.20
        self.assertGreater(valuation.calculate(low)["per_share"], valuation.calculate(high)["per_share"])

    def test_doubling_actual_shares_halves_value_without_changing_equity(self):
        args = equity()
        base = valuation.calculate(args)
        args["share_count"] *= 2
        larger = valuation.calculate(args)
        self.assertEqual(base["equity_value"], larger["equity_value"])
        self.assertAlmostEqual(base["per_share"] / 2, larger["per_share"])

    def test_negative_fcff_preserved_without_floor(self):
        args = enterprise()
        args["annual_cash_flows"] = [-100, -100]
        args["terminal_value"]["next_year_fcff"] = 0
        result = valuation.calculate(args)
        self.assertLess(result["equity_value"], 0)
        self.assertTrue(any("not floored" in warning for warning in result["warnings"]))

    def test_zero_discount_rate_with_exit_multiple(self):
        args = equity()
        args["discount_rate"] = 0
        self.assertEqual(valuation.calculate(args)["equity_value"], 300)

    def test_leap_day_anniversaries(self):
        args = equity()
        args["valuation_date"] = "2024-02-29"
        dates = [row["payment_date"] for row in valuation.calculate(args)["periods"]]
        self.assertEqual(dates, ["2025-02-28", "2026-02-28", "2027-02-28", "2028-02-29", "2029-02-28"])

    def test_output_json_strict_and_provenance_preserved(self):
        args = equity()
        original = copy.deepcopy(args)
        result = valuation.calculate(args)
        json.dumps(result, allow_nan=False)
        self.assertEqual(args, original)
        self.assertEqual(result["sources"], args["sources"])
        self.assertEqual(result["status"], "calculated_from_unverified_assumptions")

    def test_timing_fields_rejected_even_when_zero(self):
        for method, wrong in ((enterprise, "terminal_cash"), (equity, "current_cash")):
            args = method()
            args[wrong] = 0
            with self.assertRaisesRegex(ValueError, "do not mix"):
                valuation.calculate(args)

    def test_missing_cash_claims_are_not_defaulted(self):
        for fixture, field in ((enterprise, "current_debt"), (equity, "terminal_other_claims")):
            args = fixture()
            del args[field]
            with self.assertRaisesRegex(ValueError, "explicit values"):
                valuation.calculate(args)

    def test_equity_cannot_use_gordon_enterprise_value_at_cost_of_equity(self):
        args = equity()
        args["terminal_value"] = enterprise()["terminal_value"]
        with self.assertRaisesRegex(ValueError, "requires enterprise_fcff"):
            valuation.calculate(args)

    def test_growth_must_be_below_wacc(self):
        for growth in (0.1, 0.11):
            args = enterprise()
            args["terminal_value"]["growth_rate"] = growth
            with self.assertRaisesRegex(ValueError, "strictly below"):
                valuation.calculate(args)

    def test_nonfinite_bool_string_and_huge_integer_rejected(self):
        for invalid in (float("nan"), float("inf"), -float("inf"), True, "10", 10**1000):
            for field in ("discount_rate", "share_count", "current_cash"):
                args = enterprise()
                args[field] = invalid
                with self.subTest(field=field, value=repr(invalid)[:40]), self.assertRaises(ValueError):
                    valuation.calculate(args)

    def test_invalid_bounds_dates_and_shapes(self):
        cases = [
            ("annual_cash_flows", []), ("annual_cash_flows", [1] * 51),
            ("annual_cash_flows", [False]), ("annual_cash_flows", "1,2"),
            ("share_count", 0), ("share_count", -1), ("discount_rate", -0.01),
            ("discount_rate", 11), ("current_cash", -1), ("currency", "usd"),
            ("valuation_date", "2026-02-30"), ("valuation_date", "20261111"),
            ("valuation_date", "9999-01-01"), ("sources", []), ("assumptions", [" "]),
            ("amount_unit", "trillions"), ("method", []), ("terminal_value", []),
        ]
        for field, invalid in cases:
            args = enterprise()
            args[field] = invalid
            with self.subTest(field=field, value=invalid), self.assertRaises(ValueError):
                valuation.calculate(args)

    def test_unknown_fields_and_equity_metrics_rejected(self):
        args = enterprise()
        args["future_cash"] = 100
        with self.assertRaisesRegex(ValueError, "unsupported"):
            valuation.calculate(args)
        args = equity()
        args["terminal_value"]["metric"] = "net_income"
        with self.assertRaisesRegex(ValueError, "enterprise metric"):
            valuation.calculate(args)
        args = equity()
        args["terminal_value"]["growth_rate"] = 0.02
        with self.assertRaisesRegex(ValueError, "unsupported"):
            valuation.calculate(args)


if __name__ == "__main__":
    unittest.main()
