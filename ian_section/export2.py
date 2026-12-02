import os, tempfile
import cadquery as cq, trimesh, numpy as np, json, os, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
import final_layout as L, sim6
names=["hopper","slide_A","slide_B","lucky_cube","exit_funnel"]
os.makedirs("out/print",exist_ok=True); meshes={}
for n in names:
    s=cq.importers.importStep(f"out/{n}.step"); cq.exporters.export(s,os.path.join(tempfile.gettempdir(),f"{n}.stl"),tolerance=0.03,angularTolerance=0.08)
    m=trimesh.load(os.path.join(tempfile.gettempdir(),f"{n}.stl")); meshes[n]=m.copy()
    if "funnel" not in n and n!="hopper":
        m.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0]))   # board side (Y=0) -> bed
    m.apply_translation(-m.bounds[0]); m.export(f"out/print/{n}.stl")
    # bed contact area sanity
    tri=m.triangles; on_bed=np.all(np.abs(tri[:,:,2])<1e-3,axis=1); area=m.area_faces[on_bed].sum()
    print(f"{n:12s} {np.round(m.extents,1)}  watertight {m.is_watertight}  bed contact {area:7.0f} mm2")
fig,ax=plt.subplots(figsize=(15,7.2))
IN=25.4
for c in range(3):
    for r in (1,2,3):
        x0,z0=c*L.PW,L.BASE+r*L.PH
        ax.add_patch(plt.Rectangle((x0,z0),L.PW,L.PH,fc="#f4f4f2" if r==2 else "#fbfbfb",ec="#444",lw=1.2))
        for i in range(7):
            for j in range(8):
                ax.add_patch(plt.Circle((x0+(L.PW-6*IN)/2+IN*i,z0+(L.PH-7*IN)/2+IN*j),3.3,fc="none",ec="#bbb",lw=.5))
cols={"hopper":"#7aa6e0","exit_funnel":"#7aa6e0","slide_A":"#e08a3c","slide_B":"#e08a3c","lucky_cube":"#f2c94c"}
for n,m in meshes.items():
    v=m.vertices[m.faces][:,:,[0,2]].copy(); v[:,:,0]=558.8-v[:,:,0]
    ax.add_collection(PolyCollection(v,fc=cols[n],ec="none",alpha=.6))
for sp,col in ((0.8,"#555"),(1.1,"#c00"),(1.4,"#a0f")):
    r,h,_,p=sim6.run(sp,0.55,0.1,record=True); ax.plot(p[:,0],p[:,1],c=col,lw=1.3,label=f"ramp speed {sp} m/s -> {r}")
H=json.load(open("out/holes.json"))
for hs in H.values():
    for x,z in hs: ax.plot(558.8-x,z,"k+",ms=7)
ax.text(10,L.ROW_Z1-14,"plate row 2 (your section)",fontsize=10)
ax.set_aspect("equal"); ax.set_xlim(-5,565); ax.set_ylim(400,680); ax.legend(loc="upper left",fontsize=8,bbox_to_anchor=(0.0,0.9))
ax.set_title("Marble section on the Rev A board - as you face the board (+ = printed screws)")
plt.tight_layout(); plt.savefig("out/front_view.png",dpi=105)
