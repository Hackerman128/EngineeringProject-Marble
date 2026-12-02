import itertools, math, numpy as np
from sim2 import simulate, square
# geometry (board mm)
X_FE=245.0; Z_E=527.7          # ramp floor end (ball-centre height at the end)
X_D=X_FE-9.0; Z_CE=Z_E-25.0    # drop line and chute exit
def cube_for(zf, off=0.0, th=30, s=40):
    a=math.radians(th); n=np.array([-math.sin(a),math.cos(a)])
    c=np.array([X_D+off,zf])-n*s/2; return (c[0],c[1],s,th)
def trial(cube,fun,vx,e,mu,dz0=0.0):
    vz=-math.sqrt(2*9.81*(Z_E-Z_CE+dz0)/1000)
    return simulate((X_D,Z_CE),(vx,vz),cube,fun,fun[0]-fun[2]-2,e,mu,dt=2e-4)
VX=(-0.25,-0.1,0.0,0.1); E=(0.3,0.5,0.7,0.85); M=(0.05,0.2); DZ=(0,15)
def evaluate(zf,off,fx,fz=470,r=45):
    cube=cube_for(zf,off); n=h=0
    for vx,e,mu,dz in itertools.product(VX,E,M,DZ):
        res,_,k=trial(cube,(fx,fz,r),vx,e,mu,dz); n+=res=="funnel"; h+=(res=="funnel" and k>0)
    return n,h,len(VX)*len(E)*len(M)*len(DZ)
if __name__=="__main__":
    best=[]
    for zf in (478,482,486):
        for off in (-6,0,6):
            for fx in (150,160,170):
                c=square(*cube_for(zf,off))
                if c[:,1].min()<433 or c[:,0].min()<fx+45+3+3: continue
                n,h,t=evaluate(zf,off,fx); best.append((h,n,zf,off,fx))
    best.sort(reverse=True); print("of",t); [print(b) for b in best[:8]]
