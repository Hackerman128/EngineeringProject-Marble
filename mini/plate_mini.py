import cadquery as cq, trimesh, numpy as np, json
I=json.load(open("mini_info.json")); S=I["S"]
def scaled(fn): return cq.Workplane("XY").add(cq.importers.importStep(fn).val().scale(S))
board=scaled("board_full.step"); lever=scaled("lever_full.step")
pu,pz=I["pivot"]
# feet: slot 3.3 wide (3.0 board + 0.3), 8 deep; block 14 x 55 x 12
def foot():
    f=cq.Workplane("XY").box(14,55,12).translate((0,0,6))
    f=f.cut(cq.Workplane("XY").box(20,3.3,8.01).translate((0,-5,12-4)))        # slot 5 mm behind centre -> longer front toe
    return f.edges("|Z").fillet(2)
cap=cq.Workplane("XY").circle(2.5).circle(1.3).extrude(1.0)                     # press-fit on the 2.7 mm peg
def to_mesh(w,tol=0.02):
    cq.exporters.export(w,__import__("os").path.join(__import__("tempfile").gettempdir(),"_x.stl"),tolerance=tol,angularTolerance=0.1); return trimesh.load(__import__("os").path.join(__import__("tempfile").gettempdir(),"_x.stl"))
rx=trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0])   # Y (out of board) -> print Z
mb=to_mesh(board); mb.apply_transform(rx); mb.apply_translation(-mb.bounds[0]); mb.apply_translation([3,3,0])
ml=to_mesh(lever,0.01); ml.apply_transform(rx); ml.apply_translation(-ml.bounds[0])
mf=[to_mesh(foot()) for _ in range(2)]; mc=to_mesh(cap,0.01)
x0=mb.bounds[1][0]+8
for k,m in enumerate(mf): m.apply_translation([x0+7-0,40+70*k,0])
ml.apply_translation([x0,170,0]); mc.apply_translation([x0+6,225,0])
objs=dict(mini_board=mb,mini_foot_1=mf[0],mini_foot_2=mf[1],mini_flag_lever=ml,mini_lever_cap=mc)
for k,m in objs.items():
    print(f"{k:16s} size {np.round(m.extents,1)} watertight {m.is_watertight} bounds {np.round(m.bounds,1).tolist()}")
    m.export(f"{k}.stl")
allm=trimesh.util.concatenate(list(objs.values())); print("plate extents",np.round(allm.bounds,1).tolist())
sc=trimesh.Scene(); [sc.add_geometry(m,node_name=k,geom_name=k) for k,m in objs.items()]
sc.export("mini_marble_run_plate.3mf")
