import itertools, math, numpy as np
import final_layout as L
from sim2 import simulate, square
RC=20.0
# hood arc: ball-centre path turns from the 9-deg ramp heading to straight down, ending on x = X_D
th0=math.radians(180+L.SLOPE)
t0=np.array([math.cos(th0),math.sin(th0)]); n0=np.array([-t0[1],t0[0]])   # left normal (points down here)
# end point on drop line: centre c, end offset from c = RC*(-1,0)... end heading (0,-1) -> left normal (1,0): end = c - RC*(1,0)
# start = c - RC*n0 ; we need end.x = X_D  ->  c.x = X_D + RC
def hood_geometry():
    t=math.tan(math.radians(L.SLOPE)); ex,ez=L.CURVE_END
    cx=L.X_D+RC
    sx=cx-RC*n0[0]; sz=ez-(ex-sx)*t-0.5          # start on the (B) ramp line
    cz=sz+RC*n0[1]
    return (sx,sz),(cx,cz),(L.X_D,cz)
START,CEN,END=hood_geometry()
def trial(zf,off,fx,vh,vx,e,mu,fz=None):
    a=math.radians(30); n=np.array([-math.sin(a),math.cos(a)])
    c=np.array([L.X_D+off,zf])-n*20
    fz=fz if fz is not None else L.EXIT["top"]
    return simulate(END,(vx,-vh),(c[0],c[1],40,30),(fx,fz,L.EXIT["mouth_r"]),fx-L.EXIT["mouth_r"]-2,e,mu,dt=2e-4),c
VH=(0.8,1.05,1.3,1.55); VX=(-0.1,0.05); E=(0.3,0.55,0.8); M=(0.05,0.2)
def evaluate(zf,off,fx):
    n=h=0
    for vh,vx,e,mu in itertools.product(VH,VX,E,M):
        (r,_,k),c=trial(zf,off,fx,vh,vx,e,mu); n+=r=="funnel"; h+=(r=="funnel" and k>0)
    return h,n,len(VH)*len(VX)*len(E)*len(M)
if __name__=="__main__":
    print("hood start",np.round(START,1),"centre",np.round(CEN,1),"exit",np.round(END,1))
    res=[]
    for zf in range(int(END[1])-40,int(END[1])-8,4):
        for off in (-4,0,4,8):
            a=math.radians(30); n=np.array([-math.sin(a),math.cos(a)]); c=np.array([L.X_D+off,zf])-n*20
            sq=square(c[0],c[1],40,30)
            if sq[:,1].min()<433 or sq[:,1].max()>END[1]-12: continue
            for fx in (150,160,170,180):
                if fx+L.EXIT["mouth_r"]+3>sq[:,0].min()-2: continue
                res.append((*evaluate(zf,off,fx),zf,off,fx))
    res.sort(key=lambda r:(-r[0],-r[1])); [print(r) for r in res[:8]]
