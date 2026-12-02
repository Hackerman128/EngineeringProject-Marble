import cadquery as cq, itertools, json, numpy as np, math
import final_layout as L, sim3
from build_parts import path_A, path_B, hood_pts
names=["hopper","slide_A","slide_B","lucky_cube","exit_funnel"]
P={n:cq.importers.importStep(f"out/{n}.step") for n in names}
board=cq.importers.importStep("../pegboard/out/pegboard_assembly.step")
def vol(w): return w.val().Volume() if w.vals() else 0.0
bad=0
for a,b in itertools.combinations(names,2):
    v=vol(P[a].intersect(P[b]))
    if v>1e-3: print("PART COLLISION",a,b,round(v,2)); bad+=1
for n in names:
    v=vol(P[n].intersect(board))
    if v>1e-3: print("INTO BOARD",n,round(v,2)); bad+=1
    bb=P[n].val().BoundingBox()
    if bb.zmin<L.ROW_Z0-0.01 or bb.zmax>L.ROW_Z1: print("OUT OF ROW",n,bb.zmin,bb.zmax); bad+=1
# thumb nuts behind the board
holes=json.load(open("out/holes.json"))
for n,hs in holes.items():
    for x,z in hs:
        nut=cq.Workplane("XZ").center(x,z).circle(8).extrude(6).translate((0,-6.01,0))   # Y -6..-12
        v=vol(nut.intersect(board))
        if v>1e-3: print("NUT HITS BOARD BACK",n,(round(x,1),round(z,1)),round(v,2)); bad+=1
print("collision checks:", "OK" if bad==0 else f"{bad} problems")
# marble sweep: 7.8 mm sphere along the rolling path and the simulated flights, at the channel's Y
def spheres(pts):
    w=cq.Workplane("XY")
    for x,z in pts: w=w.add(cq.Solid.makeSphere(7.8,cq.Vector(x,L.BALL_R+6,z)))
    return w
from build_parts import FLOOR
roll=[]
for p,sg in ((path_A(60),1),(path_B(),1),(hood_pts(),-1)):
    off=[]
    for i in range(len(p)):
        p0=p[max(i-1,0)];p1=p[min(i+1,len(p)-1)];t=(p1-p0)/np.linalg.norm(p1-p0);nn=np.array([-t[1],t[0]])
        off.append(p[i]+sg*0.5*nn)
    roll+=off[::2]
worst=0
for n in names:
    for x,z in roll:
        s=cq.Workplane("XY").add(cq.Solid.makeSphere(7.8,cq.Vector(x,14,z)))
        worst=max(worst,vol(s.intersect(P[n])))
print("rolling path sphere overlap (mm3):",round(worst,3))
import sim6
worst=0
for sp,e in ((0.8,0.3),(1.1,0.55),(1.4,0.8)):
    r,h,hh,path=sim6.run(sp,e,0.1,record=True)
    for x,z in path[::40]:
        s_=cq.Workplane("XY").add(cq.Solid.makeSphere(7.6,cq.Vector(x,14,z)))
        for n in names: worst=max(worst,vol(s_.intersect(P[n])))
    print("sim6",sp,e,r,"cube hits",h)
print("flight path sphere overlap (mm3):",round(worst,3))
