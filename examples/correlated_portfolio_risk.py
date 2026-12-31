"""Synthetic Gaussian one-factor credit portfolio simulation; losses as fractions of EAD."""
import math
from statistics import NormalDist
N=NormalDist()

def portfolio_risk(pd=.05, correlation=.2, names=100, lgd=.6, paths=20000, seed=42):
    import random
    if not 0<pd<1 or not 0<=correlation<1 or not 0<=lgd<=1 or not isinstance(names,int) or names<1 or not isinstance(paths,int) or paths<2:
        raise ValueError("Invalid assumptions")
    rng=random.Random(seed)
    threshold=N.inv_cdf(pd)
    losses=[]
    for _ in range(paths):
        factor=rng.gauss(0,1)
        conditional=N.cdf((threshold-math.sqrt(correlation)*factor)/math.sqrt(1-correlation))
        losses.append(lgd*sum(rng.random()<conditional for _ in range(names))/names)
    losses.sort()
    var=losses[math.ceil(.99*paths)-1]
    tail=losses[-math.ceil(.01*paths):]
    avg=sum(losses)/paths
    return dict(expected_loss=avg, analytical_el=pd*lgd,
                var99=var, es99=sum(tail)/len(tail),
                mc_se=math.sqrt(sum((x-avg)**2 for x in losses)/(paths-1)/paths))

if __name__=="__main__":
    for rho in (0,.2,.5):
        result=portfolio_risk(correlation=rho)
        assert abs(result["expected_loss"]-result["analytical_el"])<.005
        assert result["es99"]>=result["var99"]-1e-12
        print(rho,result)
