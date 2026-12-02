import build as b, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon
PW,PH=b.PW,b.PH; Z0=b.FOOT_BASE_T
fig,(a,s)=plt.subplots(1,2,figsize=(14,9),gridspec_kw={'width_ratios':[2.3,1]})
for c in range(3):
    for r in range(4):
        x,y=c*PW,Z0+r*PH
        a.add_patch(Rectangle((x,y),PW,PH,fc='#e9e9ec',ec='#333',lw=1.2))
        for hx,hy in b.hole_positions(): a.add_patch(Circle((x+hx,y+hy),b.HOLE_D/2,fc='white',ec='#777',lw=.5))
# keys (behind)
def bow(cx,cy,vert):
    w,e,d=b.K_WAIST/2,b.K_END/2,b.K_HALF
    pts=[(-d,-e),(0,-w),(d,-e),(d,e),(0,w),(-d,e)]
    if vert: pts=[(y,x) for x,y in pts]
    a.add_patch(Polygon([(cx+x,cy+y) for x,y in pts],fc='#f08a3c',ec='#a04a10',lw=.8,alpha=.9))
for c in range(3):
    for r in range(4):
        x,y=c*PW,Z0+r*PH
        for f in b.KEY_FRACS:
            if c<2: bow(x+PW,y+PH*f,False)
            if r<3: bow(x+PW*f,y+PH,True)
for c in range(3):
    a.add_patch(Rectangle((c*PW+PW/2-b.FOOT_W/2,0),b.FOOT_W,b.FOOT_TOP,fc='#4f7fd0',ec='#1d3f80',alpha=.85))
a.annotate('',(0,-25),(3*PW,-25),arrowprops=dict(arrowstyle='<->'));a.text(1.5*PW,-45,'22 in (558.8 mm)',ha='center')
a.annotate('',(-25,Z0),(-25,Z0+4*PH),arrowprops=dict(arrowstyle='<->'));a.text(-45,Z0+2*PH,'33 in (838.2 mm)',rotation=90,va='center',ha='center')
a.text(1.5*PW,Z0+4*PH+20,'FRONT  -  12 identical plates (186.3 x 209.6 mm), 34 bowtie keys (orange, on back), 3 feet (blue)',ha='center',fontsize=10)
a.set_aspect('equal');a.set_xlim(-80,3*PW+20);a.set_ylim(-70,Z0+4*PH+50);a.axis('off')
# side view
L=b.FOOT_LEN/2; sw=b.SLOT_W/2; cw=sw+b.CHEEK
prof=[(-L,0),(L,0),(L,Z0),(b.GUSSET_HALF,Z0),(cw,b.FOOT_TOP),(sw,b.FOOT_TOP),(sw,Z0),(-sw,Z0),(-sw,b.FOOT_TOP),(-cw,b.FOOT_TOP),(-b.GUSSET_HALF,Z0),(-L,Z0)]
s.add_patch(Polygon(prof,fc='#4f7fd0',ec='#1d3f80'))
s.add_patch(Rectangle((-b.FACE_T/2,Z0),b.FACE_T,330,fc='#e9e9ec',ec='#333'))
s.add_patch(Rectangle((-b.FACE_T/2-b.BOSS_T,Z0+PH-b.BOSS_IN),b.BOSS_T,2*b.BOSS_IN,fc='#d0d0d6',ec='#333'))
s.add_patch(Rectangle((-b.FACE_T/2-b.KEY_T,Z0+PH-b.K_HALF),b.KEY_T,2*b.K_HALF,fc='#f08a3c',ec='#a04a10'))
y0=(PH-7*b.PITCH)/2
for hy in (y0,y0+b.PITCH): s.plot([-cw-6,cw+6],[Z0+hy]*2,color='k',lw=2.5)
s.text(0,-25,'240 mm footprint',ha='center');s.text(cw+10,Z0+y0+12,'M6 / 1/4"-20 bolts\nthrough peg holes',fontsize=8)
s.text(-60,Z0+PH,'key in back pocket',fontsize=8,ha='right');
s.text(-60,300,'BACK',ha='center',fontsize=9);s.text(60,300,'FRONT',ha='center',fontsize=9)
s.set_aspect('equal');s.set_xlim(-130,130);s.set_ylim(-40,350);s.axis('off');s.set_title('SIDE (section through a foot)')
plt.tight_layout();plt.savefig('out/pegboard_drawing.png',dpi=110)
