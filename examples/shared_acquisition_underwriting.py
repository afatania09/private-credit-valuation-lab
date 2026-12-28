"""Shared synthetic acquisition underwriting benchmark (GBP millions)."""
import math

def underwrite(cfads, entry_ebitda, rate, dscr, leverage, exit_ev, hurdle, fees):
    """Fully amortising level-payment debt; annual cash flows, no cash retention.
    Excess CFADS after debt service is distributed to equity annually.
    Negative CFADS is excluded: distressed liquidity needs require a separate model.
    """
    cfads = tuple(cfads)
    vals = (*cfads, entry_ebitda, rate, dscr, leverage, exit_ev, hurdle, fees)
    if not cfads or not all(math.isfinite(v) and v >= 0 for v in vals) or dscr < 1:
        raise ValueError("Require finite nonnegative inputs and DSCR >= 1")
    n = len(cfads)
    annuity = sum((1 + rate)**-t for t in range(1, n+1))
    debt = min(min(cfads)/dscr*annuity, entry_ebitda*leverage)
    payment = debt/annuity
    balance = debt
    rows = []
    for t, cash in enumerate(cfads, 1):
        interest = balance*rate
        principal = payment-interest
        balance -= principal
        rows.append(dict(year=t, cfads=cash, interest=interest, principal=principal,
                         closing_debt=balance, equity_distribution=cash-payment))
    equity_pv = sum(r["equity_distribution"]/(1+hurdle)**r["year"] for r in rows)
    equity_pv += max(0, exit_ev-balance)/(1+hurdle)**n
    return dict(debt=debt, annual_service=payment, bid_ceiling=debt+equity_pv-fees, rows=rows)

def verify():
    a = underwrite([10]*5, 20, 0, 1.25, 5, 100, 0, 2)
    assert math.isclose(a["debt"],40)
    assert math.isclose(a["bid_ceiling"],148)
    assert abs(a["rows"][-1]["closing_debt"]) < 1e-9
    b = underwrite([13,12,9,11,14],24,.095,1.3,5,160,.2,4)
    assert all(r["cfads"] >= 1.3*b["annual_service"]-1e-9 for r in b["rows"])
    assert abs(b["rows"][-1]["closing_debt"]) < 1e-9
    assert math.isclose(sum(r["principal"] for r in b["rows"]),b["debt"])
    return b

if __name__ == "__main__":
    verify()
    for name, flows, ev in [("base",[13,14,15,16,17],240),
                            ("downside",[13,12,9,11,14],160),
                            ("severe",[8,6,4,5,7],100)]:
        result = underwrite(flows,24,.095,1.3,5,ev,.2,4)
        print(name, "debt", round(result["debt"],2), "bid", round(result["bid_ceiling"],2))
