"""Full ramp-end sim: marble leaves the ramp, hits stop wall / chute, cube, funnel. Convex polygons."""
import numpy as np, math, itertools
import final_layout as L
from sim2 import square
R=8.0; g=9810.0
def rect(x0,x1,z0,z1): return np.array([(x0,z0),(x1,z0),(x1,z1),(x0,z1)])
def closest(p,poly):
    best=None
    for i in range(len(poly)):
        a,b=poly[i],poly[(i+1)%len(poly)]
        t=np.clip(np.dot(p-a,b-a)/np.dot(b-a,b-a),0,1); q=a+t*(b-a); d=np.linalg.norm(p-q)
        if best is None or d<best[0]: best=(d,q)
    return best
def run(speed,e,mu,e_wall,left_bot,right_bot,cube_off=(0,0),dt=1e-4):
    xin_l, xin_r = L.X_D-9.5, L.X_D+9.5
    fz=L.Z_E-0.5-(R+0.5)
    a=math.radians(L.SLOPE)
    floor=np.array([(L.X_FE,fz-4),(L.X_FE+60,fz-4+60*math.tan(a)),(L.X_FE+60,fz+60*math.tan(a)),(L.X_FE,fz)])
    walls=[(rect(xin_l-4,xin_l,left_bot,L.Z_E+18),e_wall),(rect(xin_r,xin_r+4,right_bot,fz),e_wall),(floor,e)]
    cube=square(L.CUBE_C[0]+cube_off[0],L.CUBE_C[1]+cube_off[1],40,30)
    objs=walls+[(cube,e)]
    p=np.array([L.X_FE+2.0,L.Z_E-0.5]); v=np.array([-math.cos(a),-math.sin(a)])*speed*1000
    E=L.EXIT; hits=0
    for _ in range(int(1.5/dt)):
        v[1]-=g*dt; p=p+v*dt
        for poly,ee in objs:
            d,q=closest(p,poly)
            if d<R:
                n=(p-q)/max(d,1e-9)
                if v@n<0:
                    vn=(v@n)*n; vt=v-vn; v=vt*(1-mu)-ee*vn
                    if poly is cube: hits+=1
                p=q+n*R
        if p[1]<E["top"]:
            return ("funnel" if abs(p[0]-E["x"])<E["mouth_r"]-R else "miss"),hits
        if p[1]<L.ROW_Z0: return "miss",hits
    return "stuck",hits
def evaluate(left_bot,right_bot,cube_off=(0,0)):
    S=(0.8,1.0,1.2,1.4); EE=(0.3,0.55,0.8); EW=(0.3,0.6,0.85); M=(0.1,)
    res=[run(s,e,mu,ew,left_bot,right_bot,cube_off,dt=2e-4) for s,e,ew,mu in itertools.product(S,EE,EW,M)]
    return sum(r=="funnel" and h>0 for r,h in res), sum(r=="funnel" for r,h in res), len(res), [r for r in res if r[0]!="funnel"][:4]
if __name__=="__main__":
    for lb in (L.Z_E-12, L.Z_E-18):
        for rb in (L.Z_E-12, L.Z_CE, L.Z_CE-4):
            print("left wall bottom",round(lb,1),"right wall bottom",round(rb,1), evaluate(lb,rb)[:3])
