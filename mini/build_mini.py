"""Miniature one-plate version of the whole marble run (Bambu P2S, 256 x 256 mm bed).
Everything is built at full scale in viewer coords (u from the left edge as you face the board, z up, Y out),
fused into ONE board, then scaled by S. Prints lying on its back (Y -> print Z), no supports.
Ball: 4.5 mm steel BB (scaled design ball = 16 * S)."""
import sys, json, math, numpy as np, cadquery as cq, trimesh
import os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "team_sections")); sys.path.insert(0, os.path.join(HERE, "..", "ian_section"))
S = float(os.environ.get("MINI_SCALE", 0.295))   # 0.295 = 256 mm bed, 0.257 = 220 mm bed
import build_team as B
W = B.W; BASE = B.BASE; TOP = BASE + 4 * B.PH
SLAB_T = 3.0 / S                    # 3 mm back slab
vol = lambda w: w.val().Volume() if w.vals() else 0.0

# ---------- Shae + Antonio (original design) ----------
sh, _, _, _ = B.build_shae()
an, _, _ = B.build_antonio()
lever = an.pop("antonio_flap_lever")
parts = {**sh, **an}
# ---------- Ian: slides + cube as designed, funnels rebuilt flat-sided (no supports when printed on its back) ----------
for n in ("slide_A", "slide_B", "lucky_cube"):
    parts["ian_" + n] = cq.importers.importStep(os.path.join(HERE, "..", "ian_section", "out", f"{n}.step")).mirror("YZ", basePointVector=(W / 2, 0, 0))
import final_layout as L
hx, zt, top = L.HOP_X, L.HOP_HZ + L.HOP["throat_dz"], L.HOP_HZ + L.HOP["throat_dz"] + L.HOP["mouth_r"] - L.HOP["throat_r"]
tb = L.HOP_HZ + L.HOP["tube_bot_dz"]
f, _ = B.v_funnel(hx, zt, top, 2 * L.HOP["mouth_r"])
tube = np.array([(hx, z) for z in np.linspace(zt + 0.5, tb, 6)])
f = f.union(B.ext(B.band_poly(tube, B.FLOOR, B.FLOOR + 4), 0, B.CH_Y)).union(B.ext(B.band_poly(tube, -(B.FLOOR + 4), -B.FLOOR), 0, B.CH_Y))
parts["ian_hopper"] = f.union(B.plate(hx - 40, hx + 40, tb - 1.4, zt + 5))
E = L.EXIT
f, _ = B.v_funnel(E["x"], E["throat"], E["top"], 2 * E["mouth_r"])
bb_u = E["x"] - E["mouth_r"] - 4.5 - 4
f = f.union(B.box(bb_u - 2, bb_u + 2, 0, B.CH_Y, E["top"] - 2, E["top"] + 34))          # backboard on the far side
parts["ian_exit_funnel"] = f.union(B.plate(58, E["x"] + 44, E["throat"], 483))

body = None
for n, p in parts.items():
    body = p if body is None else body.union(p)
print("parts fused")
# ---------- close the 1.2 mm plate-seam gaps (copy the 1.3 mm of channel just before each seam across it) ----------
big = 2000
for us in (B.PW, 2 * B.PW):
    sl = body.intersect(B.box(us - 0.6 - 1.4, us - 0.6, -1, 200, 0, 1000))
    if sl.vals(): body = body.union(sl.translate((1.4, 0, 0)))
for r in (1, 2, 3):
    zs = BASE + r * B.PH
    sl = body.intersect(B.box(-50, 650, -1, 200, zs + 0.6, zs + 0.6 + 1.4))
    if sl.vals(): body = body.union(sl.translate((0, 0, -1.4)))
print("seams closed")
# ---------- one-piece back slab with the hole grid (holes only where no part sits) ----------
slab = B.box(0, W, -SLAB_T, 0, BASE, TOP)
cq.exporters.export(body, os.path.join(__import__("tempfile").gettempdir(), "_body.stl"), tolerance=0.2, angularTolerance=0.3)
bm = trimesh.load(os.path.join(__import__("tempfile").gettempdir(), "_body.stl"))
holes = []
for c in range(3):
    for r in range(4):
        for i in range(7):
            for j in range(8):
                u, z = B.hu(c, i), B.hz(r, j)
                ring = [(u + 5.5 * math.cos(a), 0.6, z + 5.5 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)] + [(u, 0.6, z)]
                if not bm.contains(np.array(ring)).any(): holes.append((u, z))
for u, z in holes:
    slab = slab.cut(cq.Workplane("XZ").center(u, z).circle(B.HOLE_D / 2).extrude(SLAB_T + 2).translate((0, 1, 0)))
board = slab.union(body)
print("holes", len(holes))
# ---------- flag-lever axle peg (lever + cap printed separately on the same plate) ----------
pu, pz = B.PIVOT
peg_r = 1.35 / S; lever_top = B.LEV["y1"]; peg_top = lever_top + (0.25 + 1.0) / S
board = board.union(cq.Workplane("XY").add(cq.Solid.makeCylinder(peg_r, peg_top + 0.5, cq.Vector(pu, -0.5, pz), cq.Vector(0, 1, 0))))
lever = lever.union(cq.Workplane("XZ", origin=(0, B.LEV["y0"], 0)).center(pu, pz).circle(3.2 / S).extrude(-(B.LEV["y1"] - B.LEV["y0"])))
lever = lever.cut(cq.Workplane("XZ").center(pu, pz).circle(1.6 / S).extrude(-100, both=True))
json.dump(dict(S=S, pivot=[pu, pz], lever_y=[B.LEV["y0"], B.LEV["y1"]], peg_top=peg_top), open("mini_info.json", "w"))
cq.exporters.export(board, "board_full.step"); cq.exporters.export(lever, "lever_full.step")
print("done")
