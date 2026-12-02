import itertools, math, numpy as np
from sim2 import simulate, square
from layout2 import RAMP_END
from multiprocessing import Pool
S=(0.75,0.9,1.05,1.2,1.35); E=(0.3,0.6,0.85); M=(0.1,)
def ev(c):
    cx,cz,th,fx,fz=c; poly=square(cx,cz,40,th)
    if poly[:,1].min()<440: return (-1,0,c)
    # keep clear of the ramp underside (ramp floor bottom ~ 8.5+4 below the ball path)
    for px,pz in poly:
        if px>RAMP_END[0]-12 and pz>RAMP_END[1]-8.5-4-10-(px-RAMP_END[0])*0: return (-1,0,c)
    n=0; hit=0
    for s,e,mu in itertools.product(S,E,M):
        a=math.radians(15)
        r,_,h=simulate(RAMP_END,(-s*math.cos(a),-s*math.sin(a)),(cx,cz,40,th),(fx,fz,40),fx-42,e,mu,dt=4e-4)
        n+= r=="funnel"; hit+= (r=="funnel" and h>0)
    return (hit,n,c)
if __name__=="__main__":
    grid=list(itertools.product(range(300,352,6),range(462,494,6),(25,30),(214,230,246),(458,)))
    with Pool(2) as P: res=P.map(ev,grid,chunksize=10)
    print("of",len(S)*len(E)*len(M))
    for r in sorted(res,key=lambda x:(-x[0],-x[1]))[:10]: print(r)
