import os, tempfile
import cadquery as cq, trimesh, numpy as np, matplotlib, glob, os, json
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
W=558.8; PW=W/3; PH=838.2/4; BASE=12.0; IN=25.4
def mesh(shape):
    cq.exporters.export(shape,os.path.join(tempfile.gettempdir(),"_m.stl"),tolerance=0.2,angularTolerance=0.3); return trimesh.load(os.path.join(tempfile.gettempdir(),"_m.stl"))
fig,ax=plt.subplots(figsize=(9,13))
for c in range(3):
    for r in range(4):
        x0,z0=c*PW,BASE+r*PH; ax.add_patch(plt.Rectangle((x0,z0),PW,PH,fc="#f3f3f0",ec="#555",lw=1))
        for i in range(7):
            for j in range(8): ax.add_patch(plt.Circle((x0+(PW-6*IN)/2+IN*i,z0+(PH-7*IN)/2+IN*j),3.3,fc="none",ec="#c8c8c8",lw=.4))
ian=["hopper","slide_A","slide_B","lucky_cube","exit_funnel"]
cols={"ian":"#e08a3c","shae":"#3a9a4a","ant":"#4a78c8","lever":"#d0342c"}
for n in ian:
    m=mesh(cq.importers.importStep(f"../ian_section/out/{n}.step"))
    v=m.vertices[m.faces][:,:,[0,2]].copy(); v[:,:,0]=W-v[:,:,0]
    ax.add_collection(PolyCollection(v,fc="#f2c94c" if n=="lucky_cube" else cols["ian"],ec="none",alpha=.75))
for f in sorted(glob.glob("out/*_viewer.step")):
    m=mesh(cq.importers.importStep(f)); v=m.vertices[m.faces][:,:,[0,2]]
    k="lever" if "lever" in f else ("shae" if "shae" in f else "ant")
    ax.add_collection(PolyCollection(v,fc=cols[k],ec="none",alpha=.75))
for p,c in (("out/shae_path.npy","#145a20"),("out/antonio_path.npy","#1d3a80")):
    a=np.load(p); ax.plot(a[:,0],a[:,1],c=c,lw=.8,ls="--")
rm=trimesh.load("out/paper_ramp_viewer.stl"); v=rm.vertices[rm.faces][:,:,[0,2]]
ax.add_collection(PolyCollection(v,fc="#cfc9b8",ec="none",alpha=.9)); ax.text(300,192,"paper ramp (on shelf)",ha="center",fontsize=8,color="#6b6450")
H=json.load(open("out/team_holes_viewer.json"))
for hs in H.values():
    for u,z in hs: ax.plot(u,z,"k+",ms=6)
ax.set_aspect("equal"); ax.set_xlim(-10,600); ax.set_ylim(0,870)
ax.text(5,858,"SHAE (top row)",color=cols["shae"],weight="bold"); ax.text(5,628,"IAN (row 2)",color=cols["ian"],weight="bold")
ax.text(5,418,"ANTONIO (drop + ramp shelf + flag)",color=cols["ant"],weight="bold")
ax.set_title("Whole board as you face it (dashed = marble path, + = screws)")
plt.tight_layout(); plt.savefig("out/whole_board.png",dpi=95)
