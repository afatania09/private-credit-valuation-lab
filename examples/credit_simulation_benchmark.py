"""Analytical benchmark for the persistent-shock acquisition simulation."""
import math
from statistics import NormalDist

def probability_below(threshold, volatility):
    if not math.isfinite(threshold) or not math.isfinite(volatility) or volatility < 0:
        raise ValueError("Invalid threshold or volatility")
    if threshold <= 0:
        return 0.0
    if volatility == 0:
        return float(1 < threshold)
    return NormalDist().cdf((math.log(threshold)+volatility**2/2)/volatility)

def benchmark(debt=30, volatility=.25):
    if not math.isfinite(debt) or not 0 <= debt < 100:
        raise ValueError("Invalid debt")
    service=debt/sum(1.095**-t for t in range(1,6))
    # First-year CFADS is the minimum under the common persistent shock.
    return {"default_probability":probability_below(service/13,volatility),
            "covenant_breach_probability":probability_below(1.3*service/13,volatility)}

def compare(n=100000, seed=42):
    try:
        from .stochastic_acquisition_risk import simulate
    except ImportError:
        from stochastic_acquisition_risk import simulate
    exact=benchmark()
    observed=simulate(n=n,seed=seed)
    for key,p in exact.items():
        se=math.sqrt(p*(1-p)/n)
        error=observed[key]-p
        print(key, "analytic",p,"simulation",observed[key],"MC standard error",se)
        assert abs(error)<=5*se+1/n
    assert benchmark(0)=={"default_probability":0,"covenant_breach_probability":0}
    assert benchmark(volatility=0)=={"default_probability":0,"covenant_breach_probability":0}

if __name__=="__main__":
    compare()
