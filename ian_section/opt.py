import numpy as np, itertools, math
from sim2 import simulate, square
from layout2 import RAMP_END
from multiprocessing import Pool
SPEEDS=(0.85,1.05,1.25); ES=(0.4,0.7); MUS=(0.1,)
def vel(s):
    a=math.radians(15); return (-s*math.cos(a),-s*math.sin(a))
def score(args):
    cx,cz,th,fx,fz=args
    poly=square(cx,cz,40,th)
    if poly[:,1].min()<440 or poly[:,0].max()>345 or poly[:,0].min()<190: return (-1,args)
    # cube must stay clear of the ramp end
    if fz+5>poly[:,1].min() and abs(fx-cx)<70: return (-1,args)
    if np.min(np.hypot(poly[:,0]-RAMP_END[0],poly[:,1]-RAMP_END[1]))<20: return (-1,args)
    sc=0
    for s,e,mu in itertools.product(SPEEDS,ES,MUS):
        r,_,h=simulate(RAMP_END,vel(s),(cx,cz,40,th),(fx,fz,40),fx-42,e,mu,dt=4e-4)
        sc+= (r=="funnel")*(2 if h>0 else 1)
    return (sc,args)
grid=list(itertools.product(range(270,335,8),range(462,502,8),(10,20,30),range(140,235,15),(458,466)))
if __name__=="__main__":
    with Pool(2) as P: res=P.map(score,grid,chunksize=20)
    res.sort(key=lambda r:-r[0]); print("max",2*len(SPEEDS)*len(ES)*len(MUS))
    for r in res[:8]: print(r)
