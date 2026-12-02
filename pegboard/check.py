import build as b, cadquery as cq
plate=b.make_plate(); key=b.make_key(); foot=b.make_foot()
PW,PH,FT=b.PW,b.PH,b.FACE_T
def P(c,r): return plate.rotate((0,0,0),(1,0,0),90).translate((c*PW,0,b.FOOT_BASE_T+r*PH))
# key across vertical seam between (0,0) and (1,0)
k=key.rotate((0,0,0),(1,0,0),90).translate((PW,-FT,b.FOOT_BASE_T+PH*0.25))
for c in (0,1):
    print("key∩plate",c, round(k.intersect(P(c,0)).val().Volume(),3) if k.intersect(P(c,0)).vals() else 0)
print("key volume", round(k.val().Volume(),1))
# horizontal seam key
k2=key.rotate((0,0,0),(0,0,1),90).rotate((0,0,0),(1,0,0),90).translate((PW*0.25,-FT,b.FOOT_BASE_T+PH))
for r in (0,1):
    i=k2.intersect(P(0,r)); print("hkey∩plate",r, round(i.val().Volume(),3) if i.vals() else 0)
f=foot.rotate((0,0,0),(1,0,0),90).rotate((0,0,0),(0,0,1),90).translate((PW/2-b.FOOT_W/2,-FT/2,0))
i=f.intersect(P(0,0)); print("foot∩plate", round(i.val().Volume(),3) if i.vals() else 0)
bb=f.val().BoundingBox(); print("foot bbox",bb.xmin,bb.xmax,bb.ymin,bb.ymax,bb.zmin,bb.zmax)
# do the foot bolt holes line up with plate holes? probe a thin rod along Y at hole positions
y0=(PH-(b.NROW_H-1)*b.PITCH)/2
for hz in (y0,y0+b.PITCH):
    rod=cq.Workplane("XZ").center(PW/2,b.FOOT_BASE_T+hz).circle(2.5).extrude(-200,both=True)
    a=rod.intersect(f); c2=rod.intersect(P(0,0))
    print("rod through foot/plate at z",round(hz,1), a.vals()!=[] and round(a.val().Volume(),2), c2.vals()!=[] and round(c2.val().Volume(),2))
print("key bbox", [round(v,2) for v in (k.val().BoundingBox().ymin,k.val().BoundingBox().ymax)])
solid=cq.Workplane("XY").box(PW*2,FT+b.BOSS_T,PH,centered=False).translate((0,-(FT+b.BOSS_T),b.FOOT_BASE_T))
print("key inside plate envelope", round(k.intersect(solid).val().Volume(),1))
rod=cq.Workplane("XZ").center(PW/2+12,b.FOOT_BASE_T+y0).circle(2.5).extrude(-200,both=True)
print("control rod (off-hole) foot/plate", round(rod.intersect(f).val().Volume(),1), round(rod.intersect(P(0,0)).val().Volume(),1))
