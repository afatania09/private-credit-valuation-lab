"""Synthetic maturity refinancing screen; all amounts in GBP millions."""
import math

def refinancing_gap(balloon, cash, cfads, ebitda, rate, tenor, dscr=1.3, leverage=4):
    values=(balloon,cash,cfads,ebitda,rate,dscr,leverage)
    if not all(math.isfinite(x) for x in values) or min(balloon,cash,rate,leverage)<0 or dscr<1 or not isinstance(tenor,int) or tenor<1:
        raise ValueError("Invalid refinancing assumptions")
    annuity=sum((1+rate)**-t for t in range(1,tenor+1))
    capacity=min(max(0,cfads)*annuity/dscr,max(0,ebitda)*leverage)
    required=max(0,balloon-cash)
    return dict(required=required,capacity=capacity,gap=max(0,required-capacity),
                headroom=capacity-required)

if __name__=="__main__":
    assert refinancing_gap(50,10,10,20,0,5,1,4)["gap"]==0
    assert refinancing_gap(50,10,0,20,.1,5)["gap"]==40
    for rate in (.06,.09,.12):
        for cfads in (12,9,6):
            print(rate,cfads,refinancing_gap(50,5,cfads,20,rate,5))
