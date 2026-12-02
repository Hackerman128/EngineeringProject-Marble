import numpy as np, math
g=9.81; R=8.0
def square(cx,cz,s,th):
    a=math.radians(th); c,sn=math.cos(a),math.sin(a)
    pts=[(-s/2,-s/2),(s/2,-s/2),(s/2,s/2),(-s/2,s/2)]
    return np.array([(cx+x*c-z*sn, cz+x*sn+z*c) for x,z in pts])
def closest_on_poly(p,poly):
    best=None
    for i in range(len(poly)):
        a,b=poly[i],poly[(i+1)%len(poly)]
        t=np.clip(np.dot(p-a,b-a)/np.dot(b-a,b-a),0,1); q=a+t*(b-a); d=np.linalg.norm(p-q)
        if best is None or d<best[0]: best=(d,q)
    return best
def simulate(p0,v0,cube,funnel,backboard_x,e=0.55,mu=0.1,dt=1e-4,bounces=3):
    """p,v in mm and m/s. funnel=(x,ztop,r). returns outcome, path, n_cube_hits"""
    p=np.array(p0,float); v=np.array(v0,float)*1000; path=[p.copy()]; hits=0
    poly=square(*cube)
    for _ in range(40000):
        v[1]-=g*1000*dt; p=p+v*dt; path.append(p.copy())
        d,q=closest_on_poly(p,poly)
        inside = all(((poly[(i+1)%4]-poly[i])[0]*(p-poly[i])[1]-(poly[(i+1)%4]-poly[i])[1]*(p-poly[i])[0])>0 for i in range(4))
        if d<R and not inside:
            n=(p-q)/d
            if v@n<0:
                vn=(v@n)*n; vt=v-vn; v=vt*(1-mu)-e*vn; hits+=1; p=q+n*R
        if p[0]-R<backboard_x and p[1]>funnel[1]:
            v[0]=-v[0]*e; p[0]=backboard_x+R
        if p[1]<funnel[1]:
            ok=abs(p[0]-funnel[0])<funnel[2]-R
            return ("funnel" if ok else "miss"), np.array(path), hits
    return "timeout",np.array(path),hits
