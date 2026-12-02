"""Marble section v2 - mounts on the Rev A pegboard (pegboard_files), plate row 2.
Board frame (mm): X right, Z up, Y out of the board's front face (face at Y=0).
Parts: hopper, slide_A (catch curve + upper ramp, right plate column),
slide_B (lower ramp + stop wall + drop chute, middle column), lucky_cube, exit_funnel.
All screw holes are countersunk for the printed flat-head screws (heads sit flush)."""
import cadquery as cq, numpy as np, math, os, json
from shapely.geometry import Polygon, Point, box as sbox
from shapely.ops import unary_union
import final_layout as L

OUT = "out"; os.makedirs(OUT, exist_ok=True)
PLATE_T = 5.0
CH_Y = 29.0
AXIS_Y = 14.0
FLOOR = L.BALL_R + 0.5
HOLE_D = 6.6
CSK_R = 6.3          # countersink radius at the plate face (90 deg)

# inner holes only (keeps the thumb nuts clear of the key bosses on the back of the board)
def inner_holes():
    pts = [(L.hx(c, i), L.hz(j)) for c in range(3) for i in range(1, 6) for j in range(1, 7)]
    # bottom-row holes that sit between the bottom-edge bosses
    pts += [(L.hx(c, 3), L.hz(0)) for c in range(3)]
    return pts


def countersunk(body, holes):
    for x, z in holes:
        body = body.cut(cq.Workplane("XZ").center(x, z).circle(HOLE_D / 2).extrude(-30, both=True))
        cone = cq.Solid.makeCone(3.3, CSK_R, CSK_R - 3.3, pnt=cq.Vector(x, PLATE_T - (CSK_R - 3.3), z),
                                 dir=cq.Vector(0, 1, 0))
        body = body.cut(cq.Workplane("XY").add(cone)).cut(
            cq.Workplane("XZ").center(x, z).circle(CSK_R).extrude(-40).translate((0, PLATE_T, 0)))
    return body


def plate(x0, x1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, PLATE_T, z1 - z0).translate(((x0 + x1) / 2, PLATE_T / 2, (z0 + z1) / 2))


def pick_holes(rect, keepout, k, extra_ok=lambda p: True):
    x0, x1, z0, z1 = rect
    cand = [p for p in inner_holes() if x0 + 8 < p[0] < x1 - 8 and z0 + 8 < p[1] < z1 - 8
            and keepout.distance(Point(p)) > CSK_R + 1.0 and extra_ok(p)]
    if len(cand) <= k: return cand
    pick = [max(cand, key=lambda h: h[0])]
    while len(pick) < k:
        pick.append(max(cand, key=lambda h: min((h[0] - q[0]) ** 2 + (h[1] - q[1]) ** 2 for q in pick)))
    return pick


def halfspace_y(y0, big=3000):
    return cq.Workplane("XY").box(big, big, big).translate((0, y0 + big / 2, 0))


# ---------------- funnels ----------------
def d_funnel(x0, z_throat, r_mouth, r_throat, tube_bot=None, wall=2.5):
    h = r_mouth - r_throat
    outer = cq.Workplane("XY").add(cq.Solid.makeCone(r_throat + wall, r_mouth + wall, h, pnt=cq.Vector(x0, AXIS_Y, z_throat),
                                                     dir=cq.Vector(0, 0, 1)))
    inner = cq.Workplane("XY").add(cq.Solid.makeCone(r_throat, r_mouth, h + 0.01, pnt=cq.Vector(x0, AXIS_Y, z_throat),
                                                     dir=cq.Vector(0, 0, 1)))
    inner = inner.union(cq.Workplane("XY").add(cq.Solid.makeCylinder(r_mouth, 60, cq.Vector(x0, AXIS_Y, z_throat + h))))
    inner = inner.union(cq.Workplane("XY").add(cq.Solid.makeCylinder(r_throat, 60, cq.Vector(x0, AXIS_Y, z_throat - 60 + 0.01))))
    if tube_bot is not None:
        outer = outer.union(cq.Workplane("XY").add(cq.Solid.makeCylinder(r_throat + wall, z_throat - tube_bot,
                                                                         cq.Vector(x0, AXIS_Y, tube_bot))))
    outer = outer.intersect(halfspace_y(0))
    inner = inner.intersect(halfspace_y(PLATE_T))
    return outer, inner


def make_hopper():
    x, hz = L.HOP_X, L.HOP_HZ
    zt = hz + L.HOP["throat_dz"]; tb = hz + L.HOP["tube_bot_dz"]
    outer, inner = d_funnel(x, zt, L.HOP["mouth_r"], L.HOP["throat_r"], tube_bot=tb)
    body = outer.union(plate(x - 40, x + 40, tb - 1.4, zt + 5))
    body = body.cut(inner)
    holes = [(L.hx(2, 3), hz), (L.hx(2, 5), hz)]
    return countersunk(body, holes), holes


def make_exit_funnel():
    E = L.EXIT
    outer, inner = d_funnel(E["x"], E["throat"], E["mouth_r"], E["throat_r"])
    body = outer.union(plate(58, E["x"] + 44, E["throat"], 483))
    bb_x = E["x"] - E["mouth_r"] - 4.5          # small backboard on the far side
    body = body.union(cq.Workplane("XY").box(4, AXIS_Y + E["mouth_r"], 36)
                      .translate((bb_x, (AXIS_Y + E["mouth_r"]) / 2, E["top"] + 16)))
    body = body.cut(inner)
    holes = [(L.hx(0, 2), L.hz(1)), (L.hx(0, 3), L.hz(0)), (L.hx(0, 4), L.hz(1))]
    return countersunk(body, holes), holes


# ---------------- slide (ball-centre path, then offset bands) ----------------
def path_A(n=160):
    pts = [(L.HOP_X, z) for z in np.linspace(L.SL_TOP, L.SL_ZC, 6)][:-1]
    cx = L.HOP_X - L.SL_R; end = -(90 - L.SLOPE)
    for a in np.linspace(0, math.radians(end), n):
        pts.append((cx + L.SL_R * math.cos(a), L.SL_ZC + L.SL_R * math.sin(a)))
    ex, ez = pts[-1]; t = math.tan(math.radians(L.SLOPE))
    for x in np.linspace(ex, L.SPLIT_X, 12)[1:]:
        pts.append((x, ez - (ex - x) * t))
    return np.array(pts)


def hood_pts(drop=0.5, n=40):
    import sim5
    (sx, sz), (cx, cz), _ = sim5.START, sim5.CEN, sim5.END
    sz -= 0.0
    a0 = math.atan2(sz - cz, sx - cx)
    return np.array([(cx + L.HOOD_RC * math.cos(a), cz + L.HOOD_RC * math.sin(a)) for a in np.linspace(a0, math.pi, n)])


def path_B(drop=0.5):
    """straight ramp from the seam to the start of the hood arc"""
    import sim5
    t = math.tan(math.radians(L.SLOPE)); ex, ez = L.CURVE_END
    xs = np.linspace(L.SPLIT_X, sim5.START[0], 12)
    return np.array([(x, ez - (ex - x) * t - drop) for x in xs])


def offset(pts, d):
    out = []
    for i in range(len(pts)):
        p0 = pts[max(i - 1, 0)]; p1 = pts[min(i + 1, len(pts) - 1)]
        tt = (p1 - p0) / np.linalg.norm(p1 - p0); nrm = np.array([-tt[1], tt[0]])
        out.append(pts[i] + d * nrm)
    return np.array(out)


def band_poly(pts, d0, d1):
    return [tuple(p) for p in np.vstack([offset(pts, d0), offset(pts, d1)[::-1]])]


def ext(poly, y0, y1):
    return cq.Workplane("XZ", origin=(0, y0, 0)).polyline(poly).close().extrude(-(y1 - y0))


def channel(pts):
    s = ext(band_poly(pts, FLOOR, FLOOR + 4), 0, CH_Y)
    for k, (ya, yb) in enumerate([(21, 23), (23, 25), (25, 27), (27, CH_Y)]):   # 45-deg stepped front rim
        s = s.union(ext(band_poly(pts, FLOOR - 2 * (k + 1), FLOOR + 4), ya, yb))
    return s, Polygon(band_poly(pts, FLOOR - 8, FLOOR + 4)).buffer(0)


def make_slide_A():
    p = path_A()
    s, keep = channel(p)
    vert = p[(p[:, 0] > L.HOP_X - 1e-6) & (p[:, 1] >= L.SL_ZC - 1e-6)]
    s = s.union(ext(band_poly(vert, -(FLOOR + 4), -FLOOR), 0, CH_Y))       # inner wall on the drop
    keep = keep.union(Polygon(band_poly(vert, -(FLOOR + 4), -FLOOR)).buffer(0))
    for sg in (-1, 1):                                                       # flared mouth
        fl = [(L.HOP_X + sg * (FLOOR + 4), L.SL_TOP - 6), (L.HOP_X + sg * (FLOOR + 10), L.SL_TOP),
              (L.HOP_X + sg * (FLOOR + 6), L.SL_TOP), (L.HOP_X + sg * FLOOR, L.SL_TOP - 6)]
        s = s.union(ext(fl, 0, CH_Y))
    rect = (L.SPLIT_X, L.HOP_X + FLOOR + 6, 528.0, 587.0)
    s = s.union(plate(*rect[:2], *rect[2:]))
    s = s.intersect(cq.Workplane("XY").box(400, 200, 400).translate((L.SPLIT_X + 200, 50, 560)))  # trim at the seam
    holes = pick_holes(rect, keep, 3)
    return countersunk(s, holes), holes


def make_slide_B():
    p = path_B()
    s, keep = channel(p)
    # hood: ceiling over the last 25 mm of ramp, then a curved ceiling that turns the marble straight down
    lid = p[p[:, 0] <= p[-1][0] + 25 * math.cos(math.radians(L.SLOPE)) + 1e-6]
    hp = np.vstack([lid, hood_pts()[1:]])
    hood = band_poly(hp, -(FLOOR + 4), -FLOOR)
    s = s.union(ext(hood, 0, CH_Y)); keep = keep.union(Polygon(hood).buffer(0))
    import sim5
    rect = (sim5.CEN[0] - L.HOOD_RC - FLOOR - 4, L.SPLIT_X, sim5.END[1], 562.0)
    s = s.union(plate(*rect[:2], *rect[2:]))
    s = s.intersect(cq.Workplane("XY").box(400, 200, 400).translate((L.SPLIT_X - 200, 50, 520)))
    holes = pick_holes(rect, keep, 3)
    return countersunk(s, holes), holes


def make_cube():
    cx, cz = L.CUBE_C; a = L.CUBE_TH
    cube = (cq.Workplane("XZ").rect(L.CUBE_S, L.CUBE_S).extrude(-L.CUBE_S)
            .edges("|Y").fillet(1.5)
            .rotate((0, 0, 0), (0, 1, 0), -a).translate((cx, 0, cz)))
    q = (cq.Workplane("XZ", origin=(0, L.CUBE_S, 0))
         .text("?", 30, -1.6, combine=False, halign="center", valign="center", kind="bold")
         .rotate((0, 0, 0), (0, 1, 0), -a).translate((cx, 0, cz)))
    body = cube.union(q)
    holes = [(L.hx(1, 3), L.hz(0)), (L.hx(1, 3), L.hz(1))]
    body = body.union(plate(cx - 8, holes[0][0] + 11, cz - 26, holes[1][1] + 10))
    return countersunk(body, holes), holes


if __name__ == "__main__":
    parts = {}
    parts["hopper"], h1 = make_hopper()
    parts["slide_A"], h2 = make_slide_A()
    parts["slide_B"], h3 = make_slide_B()
    parts["lucky_cube"], h4 = make_cube()
    parts["exit_funnel"], h5 = make_exit_funnel()
    holes = dict(hopper=h1, slide_A=h2, slide_B=h3, lucky_cube=h4, exit_funnel=h5)
    json.dump(holes, open(f"{OUT}/holes.json", "w"), indent=1)
    for k, v in parts.items():
        bb = v.val().BoundingBox()
        print(f"{k:12s} {bb.xlen:6.1f} x {bb.ylen:5.1f} x {bb.zlen:6.1f}  z {bb.zmin:6.1f}-{bb.zmax:6.1f}  holes {len(holes[k])}",
              [(round(x, 1), round(z, 1)) for x, z in holes[k]])
        cq.exporters.export(v, f"{OUT}/{k}.step")
