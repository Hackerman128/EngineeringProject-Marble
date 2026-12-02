"""Batch tests for the FIRST design (marble run v1, 22x33 single board):
U-curve slide launches the marble up-left at 40 deg -> flies onto the lucky block (top face sloped 10 deg)
-> bounces into the exit funnel; bottom catch ramps collect anything that falls short."""
import numpy as np, math, itertools, csv, time
from multiprocessing import Pool
R=8.0; g=9810.0
LAUNCH=(371.9,374.3); LAUNCH_ANG=40.0          # kicker lip (from v1 build)
BLOCK=dict(cx=205.0, cz=350.0, w=46.0, bottom=310.0, slope=10.0)
FUN=dict(x=63.5, top=254.9, r=45.0)            # exit funnel
BACKBOARD=dict(x0=14.5, x1=18.5, top=354.9)    # left of the funnel
RAMP=dict(x0=95.0, z0=260.6, x1=505.0, z1=282.6)
def ramp_z(x): return RAMP["z0"]+(x-RAMP["x0"])*(RAMP["z1"]-RAMP["z0"])/(RAMP["x1"]-RAMP["x0"])

def block_poly(slope, dx, dz):
    a=math.radians(slope); c=np.array([BLOCK["cx"]+dx,BLOCK["cz"]+dz]); t=np.array([-math.cos(a),-math.sin(a)])
    Lp=c+t*BLOCK["w"]/2; Rp=c-t*BLOCK["w"]/2; b=BLOCK["bottom"]+dz
    return np.array([Lp,(Lp[0],b),(Rp[0],b),Rp])
def segs(p): return p, np.roll(p,-1,axis=0)
BB=np.array([(BACKBOARD["x0"],FUN["top"]),(BACKBOARD["x1"],FUN["top"]),(BACKBOARD["x1"],BACKBOARD["top"]),(BACKBOARD["x0"],BACKBOARD["top"])])

def run(speed, slope=10.0, launch_dev=0.0, e=0.55, mu=0.2, block_dx=0.0, block_dz=0.0, dt=1.5e-4):
    groups=[(segs(block_poly(slope,block_dx,block_dz)),e,mu,True),(segs(BB),0.5,0.0,False)]
    th=math.radians(LAUNCH_ANG+launch_dev)
    p=np.array(LAUNCH,float); v=np.array([-math.cos(th),math.sin(th)])*speed*1000
    hits=0; T=0.0
    while T<1.5:
        v[1]-=g*dt; p=p+v*dt; T+=dt
        for (A,B),ee,mm,is_block in groups:
            AB=B-A; tt=np.clip(((p-A)*AB).sum(1)/(AB*AB).sum(1),0,1); Q=A+AB*tt[:,None]
            d=np.hypot(*(p-Q).T); k=d.argmin()
            if d[k]<R:
                n=(p-Q[k])/max(d[k],1e-9)
                if v@n<0:
                    vn=(v@n)*n; vt=v-vn; v=vt*(1-mm)-ee*vn
                    if is_block: hits+=1
                p=Q[k]+n*R
        # catch ramp (trough floor) - marble lands on it and rolls into the funnel
        if RAMP["x0"]<p[0]<RAMP["x1"]+10 and v[1]<0 and p[1]-R<=ramp_z(min(p[0],RAMP["x1"])):
            return "Saved by catch ramp",hits,None,round(T*1000)
        if p[1]<FUN["top"]:
            off=p[0]-FUN["x"]; inside=abs(off)<FUN["r"]-R
            res="Success" if (inside and hits>0) else ("Funnel - missed block" if inside else "Miss")
            return res,hits,round(off,1),round(T*1000)
        if p[0]<-20 or p[0]>600: break
    return "Miss",hits,None,None

def job(a): return a, run(**a)
if __name__=="__main__":
    tests=[]
    for s,sl,dv,e,mu in itertools.product((0.6,0.8,1.0,1.2,1.4,1.6,1.8),(0,5,10,15,20),(-6,0,6),(0.3,0.55,0.8),(0.1,0.3)):
        tests.append(dict(speed=s,slope=sl,launch_dev=dv,e=e,mu=mu,block_dx=0.0,block_dz=0.0,_set="A"))
    for dx,dz,s,e in itertools.product((-4,-2,0,2,4),(-4,-2,0,2,4),(1.1,1.2,1.3),(0.3,0.55,0.8)):
        tests.append(dict(speed=s,slope=10,launch_dev=0,e=e,mu=0.2,block_dx=dx,block_dz=dz,_set="B"))
    args=[{k:v for k,v in t.items() if k!="_set"} for t in tests]
    t=time.time()
    with Pool(2) as P: out=P.map(job,args,chunksize=8)
    with open("results/tests_v1.csv","w",newline="") as f:
        w=csv.writer(f); w.writerow(["set","speed","tilt","entry_dev","e","mu","cube_dx","cube_dz","result","cube_hits","land_offset_mm","time_ms"])
        for tdef,(a,(r,h,o,tm)) in zip(tests,out):
            w.writerow([tdef["_set"],a["speed"],a["slope"],a["launch_dev"],a["e"],a["mu"],a["block_dx"],a["block_dz"],r,h,o,tm])
    print(len(tests),"tests in",round(time.time()-t),"s")
