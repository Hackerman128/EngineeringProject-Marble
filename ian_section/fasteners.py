"""Printed countersunk screw + knurled thumb nut (custom coarse thread for FDM).
Thread: 6.2 mm major, 4.7 mm minor, 1.5 mm pitch, single start, right-hand."""
import manifold3d as m3, numpy as np, trimesh, math
P=1.5; R_MAJ=3.1; DEPTH=0.75; R_MIN=R_MAJ-DEPTH; N=96
def prof(t):  # 0..1 around one turn -> 0..1 radial
    t%=1.0
    if t<0.20: return 0.0
    if t<0.55: return (t-0.20)/0.35
    if t<0.65: return 1.0
    return 1.0-(t-0.65)/0.35
def thread_cs(rmin,depth):
    pts=[]
    for k in range(N):
        a=2*math.pi*k/N; r=rmin+depth*prof(k/N); pts.append((r*math.cos(a),r*math.sin(a)))
    return m3.CrossSection([pts])
def threaded_rod(rmin,depth,L):
    return thread_cs(rmin,depth).extrude(L,n_divisions=int(L/P*32),twist_degrees=-360*L/P)
def to_tm(m):
    mesh=m.to_mesh(); return trimesh.Trimesh(np.array(mesh.vert_properties)[:,:3],np.array(mesh.tri_verts))
HEAD_R=6.0; HEAD_H=HEAD_R-R_MAJ    # 90-degree countersunk head
LENGTH=19.0                         # overall, head top to tip (5 plate + 6 board + 6 nut + 2)
def screw():
    head=m3.Manifold.cylinder(HEAD_H,HEAD_R,R_MAJ,128)             # wide end on the bed
    rod=threaded_rod(R_MIN,DEPTH,LENGTH-HEAD_H+0.2).translate((0,0,HEAD_H-0.2))
    tip=m3.Manifold.cylinder(LENGTH,10,0.5,64).translate((0,0,0))  # cone for 45-deg tip chamfer
    s=head+rod
    s=s^ (m3.Manifold.cylinder(LENGTH-1.2,10,10,64)+m3.Manifold.cylinder(1.2,R_MAJ,R_MAJ-1.2,64).translate((0,0,LENGTH-1.2)))
    slot=m3.Manifold.cube((14,1.6,1.8),center=True).translate((0,0,0.9-0.001))
    return s-slot
def nut(clear=0.25,H=6.0,R=8.0):
    body=m3.Manifold.cylinder(H,R,R,96)
    for k in range(12):
        a=2*math.pi*k/12; body=body-m3.Manifold.cylinder(H+2,1.3,1.3,24).translate((R*1.05*math.cos(a),R*1.05*math.sin(a),-1))
    hole=threaded_rod(R_MIN+clear,DEPTH,H+2).translate((0,0,-1))
    ch=m3.Manifold.cylinder(1.0,R_MAJ+clear+1.0,R_MAJ+clear,64)
    body=body-hole-ch.translate((0,0,-0.001))-m3.Manifold.cylinder(1.0,R_MAJ+clear,R_MAJ+clear+1.0,64).translate((0,0,H-0.999))
    return body
if __name__=="__main__":
    import os; os.makedirs("out/print",exist_ok=True)
    s=to_tm(screw()); n=to_tm(nut())
    s.export("out/print/screw_M6ish_x19.stl"); n.export("out/print/thumb_nut.stl")
    print("screw",np.round(s.extents,2),"watertight",s.is_watertight,"vol",round(s.volume,1))
    print("nut",np.round(n.extents,2),"watertight",n.is_watertight)
    # fit check: screw thread vs nut thread interference at several rotations/heights
    sc=screw(); nu=nut()
    worst=0
    for dz in np.linspace(8,10,5):
        v=(sc ^ nu.translate((0,0,dz))).volume(); worst=max(worst,v)
    print("max screw/nut overlap volume mm3 (should be ~0):",round(worst,4))

def pivot_pin(smooth=16.4, thread=14.0, head_r=6.0, head_h=2.5):
    """flag-lever axle: pan head, smooth bearing section for the lever + plate, threaded through board + thumb nut"""
    head=m3.Manifold.cylinder(head_h,head_r,head_r,96)
    sm=m3.Manifold.cylinder(smooth+0.2,R_MAJ-0.05,R_MAJ-0.05,64).translate((0,0,head_h-0.1))
    rod=threaded_rod(R_MIN,DEPTH,thread).translate((0,0,head_h+smooth))
    tip=m3.Manifold.cylinder(head_h+smooth+thread,20,20,32)-(m3.Manifold.cylinder(1.2,R_MAJ+3,R_MAJ+3,32).translate((0,0,head_h+smooth+thread-1.2))-m3.Manifold.cylinder(1.2,R_MAJ,R_MAJ-1.2,64).translate((0,0,head_h+smooth+thread-1.2)))
    return (head+sm+rod)^tip
