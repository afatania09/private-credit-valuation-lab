"""Illustrative annual debt capacity screen; amounts in GBP millions."""
import math

def debt_capacity(cfads, rate, years, minimum_dscr, ebitda, leverage_limit):
    """Level annual debt service, fully amortising, no fees or balloon."""
    if not all(math.isfinite(x) for x in (cfads, rate, minimum_dscr, ebitda, leverage_limit)):
        raise ValueError("Inputs must be finite")
    if rate < 0 or not isinstance(years, int) or years <= 0 or minimum_dscr <= 0 or leverage_limit < 0:
        raise ValueError("Invalid financing assumptions")
    annuity = sum((1 + rate) ** -t for t in range(1, years + 1))
    service_capacity = max(0, cfads) / minimum_dscr * annuity
    leverage_capacity = max(0, ebitda) * leverage_limit
    return min(service_capacity, leverage_capacity)

def main():
    for name, ebitda in [("base", 24), ("downside", 19.2), ("severe", 16.8)]:
        # Fixed illustrative capex and cash taxes/working capital outflow.
        cfads = ebitda - 8 - 3
        capacity = debt_capacity(cfads, .095, 5, 1.3, ebitda, 5)
        print(f"{name}: CFADS={cfads:.2f}, maximum debt={capacity:.2f}")

if __name__ == "__main__":
    assert debt_capacity(13, 0, 5, 1.3, 24, 5) == 50
    assert debt_capacity(-1, .095, 5, 1.3, 24, 5) == 0
    assert debt_capacity(13, .095, 5, 1.3, 24, 5) < 50
    main()
