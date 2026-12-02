import itertools, math, numpy as np
from sim2 import simulate, square
from layout2 import RAMP_END
from multiprocessing import Pool
S=(0.75,0.9,1.05,1.2,1.35); E=(0.3,0.5,0.7,0.85); M=(0.05,0.2)
def ev(c):
    cx,cz,th,fx,fz=c; poly=square(cx,cz,40,th)
    if poly[:,1].min()<440 or poly[:,0].max()>345: return (-1,0,c)
    if fz+5>poly[:,1].min() and abs(fx-cx)<70: return (-1,0,c)
    n=0; hit=0
    for s,e,mu in itertools.product(S,E,M):
        a=math.radians(15)
        r,_,h=simulate(RAMP_END,(-s*math.cos(a),-s*math.sin(a)),(cx,cz,40,th),(fx,fz,40),fx-42,e,mu,dt=4e-4)
        n+= r=="funnel"; hit+= (r=="funnel" and h>0)
    return (n,hit,c)
if __name__=="__main__":
    grid=list(itertools.product(range(276,326,6),range(462,500,6),(20,25,30),range(150,231,16),(458,)))
    with Pool(2) as P: res=P.map(ev,grid,chunksize=10)
    tot=len(S)*len(E)*len(M); print("of",tot)
    for th in (20,25,30):
        r=sorted([x for x in res if x[2][2]==th],key=lambda x:(-x[0],-x[1]))[:3]; print(th,r)
