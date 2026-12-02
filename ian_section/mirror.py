"""Mirror the section so it reads correctly from the FRONT of the board (viewer at +Y sees +X on their left)."""
import cadquery as cq, json, itertools
W=558.8; names=["hopper","slide_A","slide_B","lucky_cube","exit_funnel"]
for n in names:
    s=cq.importers.importStep(f"out/{n}.step")
    m=s.mirror("YZ",basePointVector=(W/2,0,0))
    cq.exporters.export(m,f"out/{n}.step")
H=json.load(open("out/holes.json"))
json.dump({k:[(W-x,z) for x,z in v] for k,v in H.items()},open("out/holes.json","w"),indent=1)
# re-check collisions and nuts against the (symmetric) board
board=cq.importers.importStep("../pegboard/out/pegboard_assembly.step")
P={n:cq.importers.importStep(f"out/{n}.step") for n in names}
vol=lambda w: w.val().Volume() if w.vals() else 0
bad=0
for a,b in itertools.combinations(names,2):
    if vol(P[a].intersect(P[b]))>1e-3: bad+=1; print("collision",a,b)
for n in names:
    if vol(P[n].intersect(board))>1e-3: bad+=1; print("into board",n)
for n,hs in json.load(open("out/holes.json")).items():
    for x,z in hs:
        if vol(cq.Workplane("XZ").center(x,z).circle(8).extrude(6).translate((0,-6.01,0)).intersect(board))>1e-3: bad+=1; print("nut",n,x,z)
        if vol(cq.Workplane("XZ").center(x,z).circle(3.0).extrude(-1).translate((0,-3,0)).intersect(board))<0.1: pass
print("checks after mirror:", "OK" if bad==0 else bad)
# confirm every hole is a real board hole: a 3 mm pin through the face must hit nothing
pins=0
for n,hs in json.load(open("out/holes.json")).items():
    for x,z in hs:
        pin=cq.Workplane("XZ").center(x,z).circle(3.0).extrude(4).translate((0,-1,0))
        pins+= vol(pin.intersect(board))>1e-3
print("screws that would miss a board hole:",pins)
