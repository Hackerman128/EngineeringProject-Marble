import cadquery as cq, json
from fasteners import HEAD_R, HEAD_H, LENGTH
board=cq.importers.importStep("../pegboard/out/pegboard_assembly.step")
cols={"hopper":(0.48,0.65,0.88),"slide_A":(0.88,0.54,0.24),"slide_B":(0.88,0.54,0.24),
      "lucky_cube":(0.95,0.79,0.30),"exit_funnel":(0.48,0.65,0.88)}
H=json.load(open("out/holes.json"))
def screw_at(x,z):   # simplified for CAD: countersunk head flush at Y=5, shank to Y=5-LENGTH
    head=cq.Solid.makeCone(HEAD_R,3.1,HEAD_H,pnt=cq.Vector(x,5,z),dir=cq.Vector(0,-1,0))
    shank=cq.Solid.makeCylinder(3.1,LENGTH-HEAD_H,pnt=cq.Vector(x,5-HEAD_H,z),dir=cq.Vector(0,-1,0))
    return cq.Workplane("XY").add(head).union(cq.Workplane("XY").add(shank))
def nut_at(x,z):
    return (cq.Workplane("XZ").center(x,z).circle(8).circle(3.1).extrude(6).translate((0,-6,0)))
a=cq.Assembly(name="pegboard_with_marble_section")
a.add(board,name="pegboard_revA",color=cq.Color(0.9,0.9,0.88))
for n,c in cols.items():
    a.add(cq.importers.importStep(f"out/{n}.step"),name=n,color=cq.Color(*c))
k=0
for n,hs in H.items():
    for x,z in hs:
        a.add(screw_at(x,z),name=f"screw_{k}",color=cq.Color(0.25,0.25,0.25))
        a.add(nut_at(x,z),name=f"thumb_nut_{k}",color=cq.Color(0.25,0.25,0.25)); k+=1
a.export("out/pegboard_with_marble_section.step")
# section-only assembly (small, quick to open)
b=cq.Assembly(name="marble_section")
for n,c in cols.items(): b.add(cq.importers.importStep(f"out/{n}.step"),name=n,color=cq.Color(*c))
b.export("out/marble_section_only.step")
print("screws",k)
