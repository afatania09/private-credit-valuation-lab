"""Educational annual cash-flow screen; all amounts in consistent currency units.
No refinancing, tax modelling, fees or interim equity distributions.
"""
from dataclasses import dataclass
from math import isfinite

@dataclass(frozen=True)
class Year:
    revenue: float
    ebitda_margin: float
    capex: float
    cash_tax: float
    working_capital_increase: float

def screen(entry_ev, initial_debt, rate, exit_multiple, years, minimum_amortisation=0):
    years = tuple(years)
    if not years or not all(isfinite(x) for x in (entry_ev, initial_debt, rate, exit_multiple, minimum_amortisation)):
        raise ValueError("Invalid inputs")
    if not 0 <= initial_debt < entry_ev or min(rate, exit_multiple, minimum_amortisation) < 0:
        raise ValueError("Invalid capital structure")
    debt = initial_debt
    rows = []
    for y in years:
        if not all(isfinite(x) for x in vars(y).values()) or min(y.revenue,y.capex,y.cash_tax)<0:
            raise ValueError("Invalid operating assumptions")
        ebitda = y.revenue * y.ebitda_margin
        cfads = ebitda-y.capex-y.cash_tax-y.working_capital_increase
        interest = debt*rate
        required = min(debt, minimum_amortisation)
        service = interest+required
        shortfall = max(0, service-cfads)
        if shortfall > 0:
            rows.append(dict(ebitda=ebitda, cfads=cfads, interest=interest, shortfall=shortfall, debt=debt))
            return dict(default=True, years=rows, equity_proceeds=None, irr=None)
        repayment = min(debt,max(0,cfads-interest))
        debt -= repayment
        rows.append(dict(ebitda=ebitda,cfads=cfads,interest=interest,repayment=repayment,debt=debt,dscr=cfads/service if service else None))
    ev = max(0,rows[-1]["ebitda"]*exit_multiple)
    equity = max(0,ev-debt)
    moic = equity/(entry_ev-initial_debt)
    return dict(default=False,years=rows,exit_ev=ev,equity_proceeds=equity,moic=moic,irr=moic**(1/len(years))-1,lender_shortfall=max(0,debt-ev))

if __name__ == "__main__":
    for name,growth,margin in [("turnaround",.08,.22),("structural decline",-.12,.15)]:
        path=[Year(250*(1+growth)**i,margin,12,5,2) for i in range(1,6)]
        print(name,screen(400,240,.08,8,path,10))
