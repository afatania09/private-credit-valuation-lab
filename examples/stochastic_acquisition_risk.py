"""Synthetic paired lender/sponsor risk simulation; standard library only."""
import math
import random
from statistics import mean

def simulate(n=10000, seed=42, volatility=.25, debt=30.0):
    if not isinstance(n,int) or n<1 or not math.isfinite(volatility) or volatility<0 or not math.isfinite(debt) or debt<0 or debt>=100:
        raise ValueError("Invalid simulation assumptions")
    rng=random.Random(seed)
    rate=.095
    service=debt/sum((1+rate)**-t for t in range(1,6))
    breaches=[]; defaults=[]; losses=[]; returns=[]
    for _ in range(n):
        balance=debt; cash_to_equity=[]; breached=False; defaulted=False; loss=0
        # Persistent borrower-level shock, shared across years.
        shock=math.exp(volatility*rng.gauss(0,1)-volatility**2/2)
        for t in range(1,6):
            cash=(12+t)*shock
            breached |= cash < 1.3*service
            if cash < service:
                defaulted=True
                claim=balance*(1+rate)
                recovery=min(claim, .5*8*24*shock)
                loss=(claim-recovery)/(1+rate)**t
                break
            balance=balance*(1+rate)-service
            cash_to_equity.append(cash-service)
        pv=sum(c/1.2**t for t,c in enumerate(cash_to_equity,1))
        if not defaulted:
            pv+=max(0,8*30*shock-balance)/1.2**5
        breaches.append(breached); defaults.append(defaulted); losses.append(loss)
        returns.append(pv-(100-debt))
    return {"covenant_breach_probability":mean(breaches),
            "default_probability":mean(defaults),
            "discounted_credit_loss":mean(losses),
            "sponsor_hurdle_failure_probability":mean(x<0 for x in returns),
            "mean_sponsor_npv":mean(returns)}

if __name__=="__main__":
    a=simulate(volatility=0)
    assert a["default_probability"]==0
    assert a["covenant_breach_probability"]==0
    assert simulate(n=100)==simulate(n=100)
    b=simulate()
    assert b["default_probability"]<=b["covenant_breach_probability"]
    print(b)
