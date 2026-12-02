import cadquery as cq, json, glob, sys
sys.path.insert(0,"../ian_section")
from fasteners import HEAD_R, HEAD_H, LENGTH
W=558.8
board=cq.importers.importStep("../pegboard/out/pegboard_assembly.step")
a=cq.Assembly(name="marble_run_full_board")
a.add(board,name="pegboard",color=cq.Color(0.9,0.9,0.88))
for n,c in (("hopper",(0.88,0.54,0.24)),("slide_A",(0.88,0.54,0.24)),("slide_B",(0.88,0.54,0.24)),("lucky_cube",(0.95,0.79,0.30)),("exit_funnel",(0.88,0.54,0.24))):
    a.add(cq.importers.importStep(f"../ian_section/out/{n}.step"),name="IAN_"+n,color=cq.Color(*c))
for f in sorted(glob.glob("out/board_frame/*.step")):
    n=f.split("/")[-1][:-5]
    col=(0.23,0.6,0.29) if n.startswith("shae") else ((0.82,0.2,0.17) if "lever" in n else (0.29,0.47,0.78))
    a.add(cq.importers.importStep(f),name=n.upper() if False else ("SHAE_"+n[5:] if n.startswith("shae") else "ANTONIO_"+n[8:]),color=cq.Color(*col))
def screw_at(x,z):
    head=cq.Solid.makeCone(HEAD_R,3.1,HEAD_H,pnt=cq.Vector(x,5,z),dir=cq.Vector(0,-1,0))
    sh=cq.Solid.makeCylinder(3.1,LENGTH-HEAD_H,pnt=cq.Vector(x,5-HEAD_H,z),dir=cq.Vector(0,-1,0))
    return cq.Workplane("XY").add(head).union(cq.Workplane("XY").add(sh))
def nut_at(x,z): return cq.Workplane("XZ").center(x,z).circle(8).circle(3.1).extrude(6).translate((0,-6,0))
holes=json.load(open("../ian_section/out/holes.json"))
th=json.load(open("out/team_holes_board.json"))
pivot=[W-304.8,154.9]
k=0
for grp in (holes,th):
    for n,hs in grp.items():
        for x,z in hs:
            if abs(x-pivot[0])<0.1 and abs(z-pivot[1])<0.1: continue
            a.add(screw_at(x,z),name=f"screw_{k}",color=cq.Color(.25,.25,.25)); a.add(nut_at(x,z),name=f"thumb_nut_{k}",color=cq.Color(.25,.25,.25)); k+=1
pin=cq.Workplane("XZ").center(*pivot).circle(6).extrude(-2.5).translate((0,16.4,0)).union(cq.Workplane("XZ").center(*pivot).circle(3.1).extrude(-30.4).translate((0,16.4,0)).translate((0,-30.4,0)).translate((0,30.4,0)))
pin=cq.Workplane("XY").add(cq.Solid.makeCylinder(6,2.5,cq.Vector(pivot[0],16.4,pivot[1]),cq.Vector(0,1,0))).union(cq.Workplane("XY").add(cq.Solid.makeCylinder(3.1,30.4,cq.Vector(pivot[0],16.4,pivot[1]),cq.Vector(0,-1,0))))
a.add(pin,name="ANTONIO_pivot_pin",color=cq.Color(.25,.25,.25)); a.add(nut_at(*pivot),name="pivot_thumb_nut",color=cq.Color(.25,.25,.25))
a.export("out/marble_run_full_board.step"); print("screws",k,"+ pivot pin")
