"""Batch tests for the marble section: ramp end -> hood -> tilted cube -> exit funnel (2D rigid-ball physics)."""
import numpy as np, math, itertools, csv, time
from multiprocessing import Pool
import final_layout as L, sim5
from sim2 import square
R=8.0; g=9810.0; FLOOR=8.5
FUN=dict(x=178.0, top=466.0, r=44.0)
CUBE_C=np.array(L.CUBE_C)

def hood_polys():
    (sx,sz),(cx,cz),_=sim5.START,sim5.CEN,sim5.END
    r0,r1=sim5.RC+FLOOR, sim5.RC+FLOOR+4
    a0=math.atan2(sz-cz,sx-cx); angs=np.linspace(a0,math.pi,25); P=[]
    for A,B in zip(angs[:-1],angs[1:]):
        P.append([(cx+r0*math.cos(A),cz+r0*math.sin(A)),(cx+r1*math.cos(A),cz+r1*math.sin(A)),
                  (cx+r1*math.cos(B),cz+r1*math.sin(B)),(cx+r0*math.cos(B),cz+r0*math.sin(B))])
    t=np.array([math.cos(math.radians(180+L.SLOPE)),math.sin(math.radians(180+L.SLOPE))]); n=np.array([-t[1],t[0]])
    p0=np.array([sx,sz]); p1=p0-t*25
    P.append([p1-n*r0,p1-n*r1,p0-n*r1,p0-n*r0])
    floor=[p0+n*FLOOR,p1+n*FLOOR-t*40,p1+n*(FLOOR+4)-t*40,p0+n*(FLOOR+4)]
    return [np.array(p) for p in P], np.array(floor)
HOOD,FLOORQ=hood_polys()

def segs(polys):
    A=[];B=[]
    for p in polys:
        for i in range(len(p)): A.append(p[i]); B.append(p[(i+1)%len(p)])
    return np.array(A),np.array(B)

def run(speed, tilt=30.0, entry_dev=0.0, e=0.55, mu=0.2, cube_dx=0.0, cube_dz=0.0, e_c=0.2, dt=1.5e-4):
    cube=square(CUBE_C[0]+cube_dx, CUBE_C[1]+cube_dz, 40, tilt)
    groups=[(segs(HOOD),e_c,0.0,False),(segs([FLOORQ]),e_c,0.0,False),(segs([cube]),e,mu,True)]
    (sx,sz)=sim5.START
    ang=math.radians(180+L.SLOPE+entry_dev)          # positive dev = heading more steeply down
    t0=np.array([math.cos(math.radians(180+L.SLOPE)),math.sin(math.radians(180+L.SLOPE))])
    p=np.array([sx,sz])-t0*30; v=np.array([math.cos(ang),math.sin(ang)])*speed*1000
    hits=0; T=0.0; bb_x=FUN["x"]-FUN["r"]-2
    while T<1.2:
        v[1]-=g*dt; p=p+v*dt; T+=dt
        for (A,B),ee,mm,is_cube in groups:
            AB=B-A; tt=np.clip(((p-A)*AB).sum(1)/(AB*AB).sum(1),0,1); Q=A+AB*tt[:,None]
            d=np.hypot(*(p-Q).T); k=d.argmin()
            if d[k]<R:
                n=(p-Q[k])/max(d[k],1e-9)
                if v@n<0:
                    vn=(v@n)*n; vt=v-vn; v=vt*(1-mm)-ee*vn
                    if is_cube: hits+=1
                p=Q[k]+n*R
        if p[0]-R<bb_x and p[1]>FUN["top"]:            # backboard
            v[0]=-v[0]*0.5; p[0]=bb_x+R
        if p[1]<FUN["top"]:
            off=p[0]-FUN["x"]; inside=abs(off)<FUN["r"]-R
            res="Success" if (inside and hits>0) else ("Funnel - missed cube" if inside else "Miss")
            return res,hits,round(off,1),round(T*1000)
        if p[1]<L.ROW_Z0: break
    return "Miss",hits,None,None

def job(a): return a, run(**a)
if __name__=="__main__":
    tests=[]
    for s,th,dv,e,mu in itertools.product((0.6,0.8,1.0,1.2,1.4,1.6,1.8),(20,25,30,35,40),(-6,0,6),(0.3,0.55,0.8),(0.1,0.3)):
        tests.append(dict(speed=s,tilt=th,entry_dev=dv,e=e,mu=mu,cube_dx=0.0,cube_dz=0.0,_set="A: speed x angle"))
    for dx,dz,s,e in itertools.product((-4,-2,0,2,4),(-4,-2,0,2,4),(0.8,1.1,1.4),(0.3,0.55,0.8)):
        tests.append(dict(speed=s,tilt=30,entry_dev=0,e=e,mu=0.2,cube_dx=dx,cube_dz=dz,_set="B: cube mounting error"))
    args=[{k:v for k,v in t.items() if k!="_set"} for t in tests]
    t=time.time()
    with Pool(2) as P: out=P.map(job,args,chunksize=8)
    with open("results/tests.csv","w",newline="") as f:
        w=csv.writer(f); w.writerow(["set","speed","tilt","entry_dev","e","mu","cube_dx","cube_dz","result","cube_hits","land_offset_mm","time_ms"])
        for tdef,(a,(r,h,o,tm)) in zip(tests,out):
            w.writerow([tdef["_set"],a["speed"],a["tilt"],a["entry_dev"],a["e"],a["mu"],a["cube_dx"],a["cube_dz"],r,h,o,tm])
    print(len(tests),"tests in",round(time.time()-t),"s")
