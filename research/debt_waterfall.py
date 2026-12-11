"""Simplified annual debt accrual and enforcement waterfall.
Lower priority number ranks first; equal ranks share recoveries pro rata.
No intra-year timing, fees, tax, guarantees or intercreditor exceptions.
"""
from dataclasses import dataclass
from math import isfinite

@dataclass(frozen=True)
class Tranche:
    name: str
    principal: float
    cash_rate: float
    pik_rate: float
    priority: int

def waterfall(tranches, cfads, enterprise_value, enforcement_cost=0):
    tranches=tuple(tranches)
    if not all(isfinite(x) and x>=0 for x in (cfads,enterprise_value,enforcement_cost)):
        raise ValueError("Invalid cash or collateral")
    if len({t.name for t in tranches}) != len(tranches):
        raise ValueError("Duplicate tranche")
    for t in tranches:
        if not all(isfinite(x) and x>=0 for x in (t.principal,t.cash_rate,t.pik_rate)):
            raise ValueError("Invalid tranche")
    cash=cfads
    rows={}
    for rank in sorted({t.priority for t in tranches}):
        group=[t for t in tranches if t.priority==rank]
        due=sum(t.principal*t.cash_rate for t in group)
        paid=min(cash,due)
        cash-=paid
        for t in group:
            interest=t.principal*t.cash_rate
            payment=paid*interest/due if due else 0
            pik=t.principal*t.pik_rate
            rows[t.name]=dict(cash_interest=interest,cash_paid=payment,pik=pik,claim=t.principal+pik+interest-payment)
    available=max(0,enterprise_value-enforcement_cost)
    for rank in sorted({t.priority for t in tranches}):
        group=[t for t in tranches if t.priority==rank]
        total=sum(rows[t.name]["claim"] for t in group)
        paid=min(available,total)
        available-=paid
        for t in group:
            row=rows[t.name]
            row["recovery"]=paid*row["claim"]/total if total else 0
            row["loss"]=row["claim"]-row["recovery"]
    return dict(tranches=rows,cash_interest_shortfall=sum(r["cash_interest"]-r["cash_paid"] for r in rows.values()),residual_operating_cash=cash,residual_equity=available)
