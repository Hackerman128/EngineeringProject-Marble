import numpy as np, math, itertools
import final_layout as L
from sim2 import square
from sim4 import closest
import sim5
R=8.0; g=9810.0; FLOOR=8.5
CUBE=L.CUBE_C
FUN=dict(x=178.0, top=466.0, r=44.0)
def hood_quads(lid_len=25.0, n=24):
    (sx,sz),(cx,cz),(exx,exz)=sim5.START,sim5.CEN,sim5.END
    quads=[]
    r0,r1=sim5.RC+FLOOR, sim5.RC+FLOOR+4
    a0=math.atan2(sz-cz,sx-cx); a1=math.pi   # from start angle to pointing left (exit)
    angs=np.linspace(a0,a1,n+1)
    for i in range(n):
        A,B=angs[i],angs[i+1]
        quads.append(np.array([(cx+r0*math.cos(A),cz+r0*math.sin(A)),(cx+r1*math.cos(A),cz+r1*math.sin(A)),
                               (cx+r1*math.cos(B),cz+r1*math.sin(B)),(cx+r0*math.cos(B),cz+r0*math.sin(B))]))
    # straight lid over the last lid_len of the ramp
    t=np.array([math.cos(math.radians(180+L.SLOPE)),math.sin(math.radians(180+L.SLOPE))]); nrm=np.array([-t[1],t[0]])
    p0=np.array([sx,sz]); p1=p0-t*lid_len
    o0,o1=-nrm*r0,-nrm*r1
    quads.append(np.array([p1+o0,p1+o1,p0+o1,p0+o0]))
    floor=np.array([p0+nrm*FLOOR, p1+nrm*FLOOR+ (p1-p0)*0, p1+nrm*(FLOOR+4), p0+nrm*(FLOOR+4)])
    return quads, floor
QUADS,FLOORQ=hood_quads()
def run(speed,e,mu,e_c=0.2,cube_off=(0,0),dt=1e-4,record=False):
    (sx,sz)=sim5.START
    t=np.array([math.cos(math.radians(180+L.SLOPE)),math.sin(math.radians(180+L.SLOPE))])
    p=np.array([sx,sz])-t*30; v=t*speed*1000
    cube=square(CUBE[0]+cube_off[0],CUBE[1]+cube_off[1],40,30)
    objs=[(q,e_c,"hood") for q in QUADS]+[(FLOORQ,e_c,"floor"),(cube,e,"cube")]
    hits=0; hood_after_cube=False; path=[]
    for _ in range(int(1.0/dt)):
        v[1]-=g*dt; p=p+v*dt
        if record: path.append(p.copy())
        # ramp floor before the hood: keep the ball on the line until it reaches the arc start
        for poly,ee,name in objs:
            d,q=closest(p,poly)
            if d<R:
                n=(p-q)/max(d,1e-9)
                if v@n<0:
                    vn=(v@n)*n; vt=v-vn; v=vt*(1-mu*(name=="cube"))-ee*vn
                    if name=="cube": hits+=1
                    if name=="hood" and hits>0: hood_after_cube=True
                p=q+n*R
        if p[0]<FUN["x"]-FUN["r"]-2+R and p[1]>FUN["top"]: v[0]=-v[0]*0.5; p[0]=FUN["x"]-FUN["r"]-2+R
        if p[1]<FUN["top"]:
            ok=abs(p[0]-FUN["x"])<FUN["r"]-R
            return ("funnel" if ok else "miss"),hits,hood_after_cube,np.array(path)
    return "stuck",hits,hood_after_cube,np.array(path)
if __name__=="__main__":
    S=(0.8,1.0,1.2,1.4); E=(0.3,0.55,0.8); M=(0.05,0.2)
    for off in ((0,0),(4,0),(-4,0),(0,4),(0,-4)):
        res=[run(s,e,mu,cube_off=off,dt=1e-4) for s,e,mu in itertools.product(S,E,M)]
        print("cube offset",off,"funnel via cube",sum(r=="funnel" and h>0 for r,h,_,_ in res),"/",len(res),
              " marble touched hood after bounce:",sum(hh for _,_,hh,_ in res))
