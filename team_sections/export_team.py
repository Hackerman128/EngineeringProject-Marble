import os, tempfile
import cadquery as cq, glob, json, os, trimesh, numpy as np
W=558.8
os.makedirs("out/board_frame",exist_ok=True); os.makedirs("out/print",exist_ok=True); os.makedirs("out/sim",exist_ok=True)
H=json.load(open("out/team_holes_viewer.json"))
for f in sorted(glob.glob("out/*_viewer.step")):
    n=f.split("/")[-1].replace("_viewer.step","")
    s=cq.importers.importStep(f).mirror("YZ",basePointVector=(W/2,0,0))
    cq.exporters.export(s,f"out/board_frame/{n}.step")
    cq.exporters.export(s,f"out/sim/{n}.stl",tolerance=0.08,angularTolerance=0.15)
    cq.exporters.export(s,os.path.join(tempfile.gettempdir(),f"{n}.stl"),tolerance=0.03,angularTolerance=0.08)
    m=trimesh.load(os.path.join(tempfile.gettempdir(),f"{n}.stl"))
    m.merge_vertices(digits_vertex=3); m.update_faces(m.nondegenerate_faces(height=1e-6)); m.remove_unreferenced_vertices()
    if "lever" in n or "shae" in n or "shelf" in n:
        m.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0]))   # back plate / flat face on the bed
    # antonio_1 / antonio_2 drop ducts print upright as modelled (duct vertical, no supports)
    m.apply_translation(-m.bounds[0]); m.export(f"out/print/{n}.stl")
    fits=all(e<=256 for e in m.extents)
    print(f"{n:28s} print size {np.round(m.extents,1)}  fits P2S {fits}  watertight {m.is_watertight}")
json.dump({k:[[W-u,z] for u,z in v] for k,v in H.items()},open("out/team_holes_board.json","w"),indent=1)
