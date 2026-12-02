"""Pure, auditable cash-flow valuation arithmetic; no data fetching or forecasts.

All monetary inputs use amount_unit in the stated currency; share_count is an
actual number of shares. Annual cash flows occur on valuation-date anniversaries.
The calculator checks arithmetic and timing, never economic input credibility.
"""
import calendar
import datetime
import math
import re

DESCRIPTION = (
    "Calculate a dated valuation from explicit, sourced assumptions. "
    "enterprise_fcff discounts annual FCFF and terminal enterprise value at WACC, "
    "then adds current cash and subtracts current debt/other claims. "
    "equity_exit_wealth discounts actual interim shareholder distributions and "
    "terminal EV plus terminal cash less terminal debt/claims at cost of equity; "
    "it never adds current cash. Annual amounts occur at valuation-date anniversaries. "
    "All cash amounts use amount_unit; share_count is actual shares. Sources and "
    "assumptions are required but are not verified by this arithmetic-only tool. "
    "Do not use retained cash as an interim distribution, double-count cash/claims, "
    "or treat assumed output as a verified fair value. No tax, reinvestment or "
    "cash-flow defaults are supplied."
)
_SCALES = {"units": 1, "thousands": 1000, "millions": 1000000, "billions": 1000000000}
_NUMBER = {"type": "number", "minimum": -1e18, "maximum": 1e18}
_NONNEGATIVE = {"type": "number", "minimum": 0, "maximum": 1e18}
_COMMON = [
    "method", "valuation_date", "currency", "amount_unit", "annual_cash_flows",
    "discount_rate", "share_count", "share_basis", "terminal_value", "sources",
    "assumptions",
]
_CURRENT = ["current_cash", "current_debt", "current_other_claims"]
_TERMINAL = ["terminal_cash", "terminal_debt", "terminal_other_claims"]
INPUT_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": _COMMON,
    "properties": {
        "method": {"type": "string", "enum": ["enterprise_fcff", "equity_exit_wealth"]},
        "valuation_date": {"type": "string", "format": "date",
                           "description": "YYYY-MM-DD. Payments occur on annual anniversaries."},
        "currency": {"type": "string", "pattern": "^[A-Z]{3}$"},
        "amount_unit": {"type": "string", "enum": list(_SCALES)},
        "annual_cash_flows": {
            "type": "array", "minItems": 1, "maxItems": 50, "items": _NUMBER,
            "description": "Years 1..N. FCFF for enterprise_fcff; actual shareholder distributions (negative for capital calls) for equity_exit_wealth. Retained cash is not a distribution.",
        },
        "discount_rate": {"type": "number", "minimum": 0, "maximum": 1,
                          "description": "Decimal: 0.11 means 11%. WACC for enterprise_fcff; cost of equity for equity_exit_wealth."},
        "share_count": {"type": "number", "exclusiveMinimum": 0, "maximum": 1e18,
                        "description": "Actual shares, never millions/billions of shares. Explicitly incorporate modeled dilution."},
        "share_basis": {"type": "string", "minLength": 1, "maxLength": 1000,
                        "description": "Explain share date, dilution and instruments counted; do not also subtract converted claims as debt."},
        "current_cash": dict(_NONNEGATIVE, description="Eligible cash at valuation date; enterprise_fcff only."),
        "current_debt": dict(_NONNEGATIVE, description="Debt at valuation date, excluding claims already counted in shares."),
        "current_other_claims": dict(_NONNEGATIVE, description="Other current claims not already included in cash flows/debt/share count."),
        "terminal_cash": dict(_NONNEGATIVE, description="Cash at final forecast year, including retained cash; equity_exit_wealth only."),
        "terminal_debt": dict(_NONNEGATIVE, description="Debt at final forecast year, excluding claims already counted in shares."),
        "terminal_other_claims": dict(_NONNEGATIVE, description="Other final-year claims not already included elsewhere."),
        "terminal_value": {
            "oneOf": [
                {
                    "type": "object", "additionalProperties": False,
                    "required": ["method", "next_year_fcff", "growth_rate"],
                    "properties": {
                        "method": {"const": "perpetuity_growth"},
                        "next_year_fcff": dict(_NONNEGATIVE, description="Explicit normalized FCFF for year N+1. Not inferred from year N."),
                        "growth_rate": {"type": "number", "exclusiveMinimum": -1, "maximum": 1,
                                        "description": "Decimal; strictly below WACC. enterprise_fcff only."},
                    },
                },
                {
                    "type": "object", "additionalProperties": False,
                    "required": ["method", "metric", "metric_amount", "multiple"],
                    "properties": {
                        "method": {"const": "enterprise_exit_multiple"},
                        "metric": {"type": "string", "enum": ["fcff", "ebitda", "ebit", "revenue"]},
                        "metric_amount": dict(_NONNEGATIVE, description="Final-year operating metric; excludes cash interest. Same currency/unit as all cash flows."),
                        "multiple": {"type": "number", "minimum": 0, "maximum": 1000,
                                     "description": "Enterprise value / metric, not equity P/E or P/FCFE."},
                    },
                },
            ],
        },
        "sources": {"type": "array", "minItems": 1, "maxItems": 50,
                    "items": {"type": "string", "minLength": 1, "maxLength": 2048},
                    "description": "Primary-source URLs or provenance identifiers for inputs; not fetched or verified here."},
        "assumptions": {"type": "array", "minItems": 1, "maxItems": 50,
                        "items": {"type": "string", "minLength": 1, "maxLength": 4000},
                        "description": "Explain forecasting, reinvestment, tax, discount rate, terminal value, cash and dilution assumptions; no implicit defaults."},
    },
    "allOf": [
        {"if": {"properties": {"method": {"const": "enterprise_fcff"}}},
         "then": {"required": _CURRENT, "not": {"anyOf": [{"required": [key]} for key in _TERMINAL]}}},
        {"if": {"properties": {"method": {"const": "equity_exit_wealth"}}},
         "then": {"required": _TERMINAL, "not": {"anyOf": [{"required": [key]} for key in _CURRENT]},
                  "properties": {"terminal_value": {"properties": {"method": {"const": "enterprise_exit_multiple"}}}}}},
    ],
}


def _number(value, name, minimum=-1e18, maximum=1e18, strict_minimum=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + " must be a finite JSON number, not a string or boolean")
    try:
        result = float(value)
    except (OverflowError, ValueError):
        raise ValueError(name + " must be a finite number within supported bounds") from None
    if not math.isfinite(result):
        raise ValueError(name + " must be finite")
    if result < minimum or result > maximum or (strict_minimum and result == minimum):
        comparison = "greater than" if strict_minimum else "at least"
        raise ValueError("%s must be %s %s and at most %s" % (name, comparison, minimum, maximum))
    return result


def _text(value, name, limit):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError("%s must be a nonempty string of at most %s characters" % (name, limit))
    return value.strip()


def _texts(value, name, limit):
    if not isinstance(value, list) or not 1 <= len(value) <= 50:
        raise ValueError(name + " must contain 1 to 50 provenance/assumption strings")
    return [_text(item, "%s[%s]" % (name, index), limit) for index, item in enumerate(value)]


def _keys(value, required, allowed, name):
    if not isinstance(value, dict):
        raise ValueError(name + " must be an object")
    missing = set(required) - set(value)
    unknown = set(value) - set(allowed)
    if missing:
        raise ValueError(name + " missing required fields: " + ", ".join(sorted(missing)))
    if unknown:
        raise ValueError(name + " contains unsupported fields: " + ", ".join(sorted(map(str, unknown))))


def _anniversary(start, year):
    target_year = start.year + year
    day = min(start.day, calendar.monthrange(target_year, start.month)[1])
    return datetime.date(target_year, start.month, day).isoformat()


def _terminal_value(spec, rate, method):
    if not isinstance(spec, dict):
        raise ValueError("terminal_value must be an object")
    terminal_method = spec.get("method")
    if terminal_method == "perpetuity_growth":
        if method != "enterprise_fcff":
            raise ValueError("perpetuity_growth requires enterprise_fcff and WACC; equity_exit_wealth requires an enterprise_exit_multiple")
        fields = ["method", "next_year_fcff", "growth_rate"]
        _keys(spec, fields, fields, "terminal_value")
        next_fcff = _number(spec["next_year_fcff"], "next_year_fcff", minimum=0)
        growth = _number(spec["growth_rate"], "growth_rate", minimum=-1, maximum=1, strict_minimum=True)
        if growth >= rate:
            raise ValueError("growth_rate must be strictly below discount_rate (WACC)")
        result = next_fcff / (rate - growth)
        details = {"method": terminal_method, "next_year_fcff": next_fcff,
                   "growth_rate": growth, "formula": "next_year_fcff / (WACC - growth_rate)"}
    elif terminal_method == "enterprise_exit_multiple":
        fields = ["method", "metric", "metric_amount", "multiple"]
        _keys(spec, fields, fields, "terminal_value")
        metric = spec["metric"]
        if not isinstance(metric, str) or metric not in ("fcff", "ebitda", "ebit", "revenue"):
            raise ValueError("terminal metric must be fcff, ebitda, ebit or revenue (an enterprise metric)")
        amount = _number(spec["metric_amount"], "metric_amount", minimum=0)
        multiple = _number(spec["multiple"], "multiple", minimum=0, maximum=1000)
        result = amount * multiple
        details = {"method": terminal_method, "metric": metric, "metric_amount": amount,
                   "multiple": multiple, "formula": "metric_amount * multiple"}
    else:
        raise ValueError("terminal_value.method must be perpetuity_growth or enterprise_exit_multiple")
    if not math.isfinite(result):
        raise ValueError("terminal enterprise value is not finite; check the growth-rate spread and amounts")
    return result, details


def calculate(args):
    """Return every cash-flow PV and equity bridge, or raise actionable ValueError."""
    _keys(args, _COMMON, INPUT_SCHEMA["properties"], "valuation arguments")
    method = args["method"]
    if not isinstance(method, str) or method not in ("enterprise_fcff", "equity_exit_wealth"):
        raise ValueError("method must be enterprise_fcff or equity_exit_wealth")
    selected = _CURRENT if method == "enterprise_fcff" else _TERMINAL
    forbidden = _TERMINAL if method == "enterprise_fcff" else _CURRENT
    if any(key in args for key in forbidden):
        raise ValueError(method + " forbids " + ", ".join(forbidden) + "; do not mix current and terminal cash/debt timing")
    missing = [key for key in selected if key not in args]
    if missing:
        raise ValueError(method + " requires explicit values (including zero) for " + ", ".join(missing))
    date_text = _text(args["valuation_date"], "valuation_date", 10)
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date_text):
        raise ValueError("valuation_date must be a valid YYYY-MM-DD date")
    try:
        start = datetime.date.fromisoformat(date_text)
    except ValueError:
        raise ValueError("valuation_date must be a valid YYYY-MM-DD date") from None
    if start.year > 9949:
        raise ValueError("valuation_date year must be at most 9949 to support a 50-year horizon")
    currency = _text(args["currency"], "currency", 3)
    if not re.fullmatch(r"[A-Z]{3}", currency):
        raise ValueError("currency must be three uppercase letters, such as USD")
    unit = args["amount_unit"]
    if not isinstance(unit, str) or unit not in _SCALES:
        raise ValueError("amount_unit must be units, thousands, millions or billions")
    raw_flows = args["annual_cash_flows"]
    if not isinstance(raw_flows, list) or not 1 <= len(raw_flows) <= 50:
        raise ValueError("annual_cash_flows must contain 1 to 50 explicit year-end amounts")
    flows = [_number(value, "annual_cash_flows[%s]" % index) for index, value in enumerate(raw_flows)]
    rate = _number(args["discount_rate"], "discount_rate", minimum=0, maximum=1)
    shares = _number(args["share_count"], "share_count", minimum=0, strict_minimum=True)
    share_basis = _text(args["share_basis"], "share_basis", 1000)
    sources = _texts(args["sources"], "sources", 2048)
    assumptions = _texts(args["assumptions"], "assumptions", 4000)
    cash, debt, other = [_number(args[key], key, minimum=0) for key in selected]
    terminal_ev, terminal_details = _terminal_value(args["terminal_value"], rate, method)
    periods = []
    for index, amount in enumerate(flows, start=1):
        factor = 1.0 / ((1.0 + rate) ** index)
        periods.append({"year": index, "payment_date": _anniversary(start, index),
                        "cash_flow": amount, "discount_factor": factor, "present_value": amount * factor})
    pv_flows = math.fsum(period["present_value"] for period in periods)
    final_factor = periods[-1]["discount_factor"]
    terminal_ev_pv = terminal_ev * final_factor
    net_bridge = cash - debt - other
    terminal_details.update({"year": len(flows), "payment_date": periods[-1]["payment_date"],
                             "enterprise_value": terminal_ev, "enterprise_value_present_value": terminal_ev_pv,
                             "discount_factor": final_factor})
    if method == "enterprise_fcff":
        operating_value = pv_flows + terminal_ev_pv
        equity_value = operating_value + net_bridge
        formula = "PV(annual FCFF) + PV(terminal EV) + current_cash - current_debt - current_other_claims"
        bridge = {"timing": "valuation_date", "date": date_text, "cash": cash,
                  "debt": debt, "other_claims": other, "net_cash_less_claims": net_bridge,
                  "present_value": net_bridge}
        cash_flow_type, discount_type = "fcff", "wacc"
    else:
        terminal_equity = terminal_ev + net_bridge
        terminal_equity_pv = terminal_equity * final_factor
        equity_value = pv_flows + terminal_equity_pv
        operating_value = None
        formula = "PV(interim shareholder distributions) + PV(terminal EV + terminal_cash - terminal_debt - terminal_other_claims)"
        bridge = {"timing": "terminal_date", "date": periods[-1]["payment_date"], "cash": cash,
                  "debt": debt, "other_claims": other, "net_cash_less_claims": net_bridge,
                  "present_value": net_bridge * final_factor}
        terminal_details.update({"equity_value": terminal_equity, "equity_value_present_value": terminal_equity_pv})
        cash_flow_type, discount_type = "shareholder_distributions", "cost_of_equity"
    try:
        per_share = equity_value * _SCALES[unit] / shares
    except OverflowError:
        raise ValueError("valuation result exceeds finite numeric limits") from None
    if not all(math.isfinite(value) for value in (pv_flows, equity_value, per_share, terminal_ev_pv)):
        raise ValueError("valuation result is not finite; check amounts, shares and growth-rate spread")
    warnings = [
        "Arithmetic and cash timing checked; sources, forecast assumptions, discount rate, dilution and terminal economics are NOT verified.",
        "Do not subtract claims already included in cash flows or converted/diluted shares; do not double-count interest income and separately added cash.",
        "Annual periods are valuation-date anniversaries, not fiscal year ends; leap-day anniversaries use February 28 in non-leap years.",
        "One share_count is used for all periods. Changing share counts, share splits or future financing require a consistent explicit dilution model outside this calculator.",
    ]
    if method == "equity_exit_wealth":
        warnings.append("Annual cash flows must be actual shareholder distributions/capital calls. Retained cash belongs in terminal_cash only; current cash is not added separately.")
    if equity_value < 0:
        warnings.append("Raw modeled equity is negative; it is not floored at zero and is not a tradable price. Review financing, insolvency and claim assumptions.")
    return {
        "status": "calculated_from_unverified_assumptions", "method": method,
        "valuation_date": date_text, "currency": currency, "amount_unit": unit,
        "amount_scale": _SCALES[unit], "per_share_unit": currency + " per actual share",
        "cash_flow_type": cash_flow_type, "discount_rate_type": discount_type,
        "discount_rate": rate, "horizon_years": len(flows), "periods": periods,
        "annual_cash_flows_present_value": pv_flows, "terminal": terminal_details,
        "cash_debt_bridge": bridge, "operating_enterprise_value": operating_value,
        "equity_value": equity_value, "share_count": args["share_count"],
        "share_basis": share_basis, "per_share": per_share, "formula": formula,
        "sources": sources, "assumptions": assumptions, "warnings": warnings,
    }
