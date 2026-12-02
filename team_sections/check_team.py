import cadquery as cq, glob, itertools, numpy as np, json, math
import build_team as B
W=558.8
vol=lambda w: w.val().Volume() if w.vals() else 0.0
P={}
for f in sorted(glob.glob("out/*_viewer.step")): P[f.split("/")[-1].replace("_viewer.step","")]=cq.importers.importStep(f)
for n in ["hopper","slide_A","slide_B","lucky_cube","exit_funnel"]:
    s=cq.importers.importStep(f"../ian_section/out/{n}.step")
    P["ian_"+n]=s.mirror("YZ",basePointVector=(W/2,0,0))      # back to viewer coords
board=cq.importers.importStep("../pegboard/out/pegboard_assembly.step")   # symmetric -> same in viewer coords
bad=0
for a,b in itertools.combinations(P,2):
    if a.startswith("ian_") and b.startswith("ian_"): continue
    v=vol(P[a].intersect(P[b]))
    if v>0.01: print("COLLISION",a,b,round(v,2)); bad+=1
for n in P:
    if n.startswith("ian_"): continue
    v=vol(P[n].intersect(board))
    if v>0.01: print("INTO BOARD",n,round(v,2)); bad+=1
H=json.load(open("out/team_holes_viewer.json"))
for n,hs in H.items():
    for u,z in hs:
        nut=cq.Workplane("XZ").center(u,z).circle(8).extrude(6).translate((0,-6.01,0))
        if vol(nut.intersect(board))>0.01: print("NUT HITS BOSS",n,u,z); bad+=1
        pin=cq.Workplane("XZ").center(u,z).circle(3.0).extrude(4).translate((0,-1,0))
        if vol(pin.intersect(board))>0.01: print("NOT A BOARD HOLE",n,u,z); bad+=1
# lever swing 0..68 deg vs everything else (rotation about the pin axis, Y)
lev=P["antonio_flap_lever"]; pu,pz=B.PIVOT
for ang in range(0,70,4):
    L=lev.rotate((pu,0,pz),(pu,1,pz),-ang)     # CCW as seen from the front
    for n in P:
        if n=="antonio_flap_lever": continue
        v=vol(L.intersect(P[n]))
        if v>0.05: print("LEVER HITS",n,"at",ang,"deg",round(v,2)); bad+=1; break
print("static checks:", "OK" if bad==0 else f"{bad} problems")
# marble sweeps along the design paths (sphere r 7.8 at Y=14)
def sweep(path,names,offset_dir=None,step=3):
    worst=(0,None,None)
    for u,z in path[::step]:
        s=cq.Workplane("XY").add(cq.Solid.makeSphere(7.8,cq.Vector(u,14,z)))
        for n in names:
            v=vol(s.intersect(P[n]))
            if v>worst[0]: worst=(round(v,2),n,(round(u,1),round(z,1)))
    return worst
sp=np.load("out/shae_path.npy"); ap=np.load("out/antonio_path.npy")
others=[n for n in P if n!="antonio_flap_lever"]
print("Shae path worst overlap:",sweep(sp,[n for n in others if n.startswith("shae")]+["ian_hopper"]))
print("Antonio path worst overlap (lever excluded - the marble is meant to hit it):",sweep(ap,[n for n in others if n.startswith("antonio")]+["ian_exit_funnel"],step=2))
