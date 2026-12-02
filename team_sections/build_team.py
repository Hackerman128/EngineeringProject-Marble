"""Team sections for the Rev A pegboard (built in VIEWER coords: u = mm from the board's left edge as you face it,
z = board-frame height (board bottom edge at z=12), Y = out of the board face). Mirrored to board X = 558.8 - u at export.
  Shae    : plate row 3 (top)      - start funnel + green switchback 'pipe slide' -> drops into Ian's hopper
  Antonio : plate rows 0-1 (bottom)- catch under Ian's exit -> long drop -> momentum curve -> button flap + flag -> exit hood -> Group 2
"""
import cadquery as cq, numpy as np, math, json, os
from shapely.geometry import Polygon, Point

OUT = "out"; os.makedirs(OUT, exist_ok=True)
IN = 25.4; W = 558.8; PW = W / 3; PH = 838.2 / 4; BASE = 12.0
BALL_R = 8.0; FLOOR = BALL_R + 0.5; PLATE_T = 5.0; CH_Y = 29.0; AXIS_Y = 14.0
HOLE_D = 6.6; CSK_R = 6.3

def hu(c, i): return c * PW + (PW - 6 * IN) / 2 + IN * i
def hz(r, j): return BASE + r * PH + (PH - 7 * IN) / 2 + IN * j
def row_z(r): return BASE + r * PH, BASE + (r + 1) * PH
def inner_holes(rows, cols):
    return [(hu(c, i), hz(r, j)) for r in rows for c in cols for i in range(1, 6) for j in range(1, 7)]

# ---------------- geometry helpers ----------------
def dedup(pts, tol=1e-6):
    pts = np.asarray(pts, float); keep = [0]
    for i in range(1, len(pts)):
        if np.linalg.norm(pts[i] - pts[keep[-1]]) > tol: keep.append(i)
    return pts[keep]
def offset(pts, d):
    pts = dedup(pts)
    out = []
    for i in range(len(pts)):
        p0 = pts[max(i - 1, 0)]; p1 = pts[min(i + 1, len(pts) - 1)]
        t = (p1 - p0) / np.linalg.norm(p1 - p0); n = np.array([-t[1], t[0]])
        out.append(pts[i] + d * n)
    return np.array(out)
def band_poly(pts, d0, d1):
    pts = dedup(pts)
    return [tuple(p) for p in np.vstack([offset(pts, d0), offset(pts, d1)[::-1]])]
def ext(poly, y0, y1): return cq.Workplane("XZ", origin=(0, y0, 0)).polyline(poly).close().extrude(-(y1 - y0))
def plate(u0, u1, z0, z1): return cq.Workplane("XY").box(u1 - u0, PLATE_T, z1 - z0).translate(((u0 + u1) / 2, PLATE_T / 2, (z0 + z1) / 2))
def box(u0, u1, y0, y1, z0, z1): return cq.Workplane("XY").box(u1 - u0, y1 - y0, z1 - z0).translate(((u0 + u1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))

def channel(pts, side, rim=True):
    """floor/outer wall on `side` (+1 = left normal, -1 = right normal) of the ball-centre path"""
    s = side
    solid = ext(band_poly(pts, s * FLOOR, s * (FLOOR + 4)), 0, CH_Y)
    keep = Polygon(band_poly(pts, s * (FLOOR - 8), s * (FLOOR + 4))).buffer(0)
    if rim:
        for k, (ya, yb) in enumerate([(21, 23), (23, 25), (25, 27), (27, CH_Y)]):
            solid = solid.union(ext(band_poly(pts, s * (FLOOR - 2 * (k + 1)), s * (FLOOR + 4)), ya, yb))
    return solid, keep

def arc(c, R, a0, a1, n=60):
    return np.array([(c[0] + R * math.cos(a), c[1] + R * math.sin(a)) for a in np.linspace(a0, a1, n)])
def line(p, heading_deg, L, n=20):
    t = np.array([math.cos(math.radians(heading_deg)), math.sin(math.radians(heading_deg))])
    return np.array([p + t * s for s in np.linspace(0, L, n)])
def rn(h): h = math.radians(h); return np.array([math.sin(h), -math.cos(h)])   # right normal of heading
def ln(h): h = math.radians(h); return np.array([-math.sin(h), math.cos(h)])   # left normal

def halfspace_y(y0, big=3000): return cq.Workplane("XY").box(big, big, big).translate((0, y0 + big / 2, 0))
def d_funnel(u0, z_throat, r_mouth, r_throat, tube_bot=None, wall=2.5):
    h = r_mouth - r_throat
    outer = cq.Workplane("XY").add(cq.Solid.makeCone(r_throat + wall, r_mouth + wall, h, pnt=cq.Vector(u0, AXIS_Y, z_throat), dir=cq.Vector(0, 0, 1)))
    inner = cq.Workplane("XY").add(cq.Solid.makeCone(r_throat, r_mouth, h + 0.01, pnt=cq.Vector(u0, AXIS_Y, z_throat), dir=cq.Vector(0, 0, 1)))
    inner = inner.union(cq.Workplane("XY").add(cq.Solid.makeCylinder(r_mouth, 60, cq.Vector(u0, AXIS_Y, z_throat + h))))
    inner = inner.union(cq.Workplane("XY").add(cq.Solid.makeCylinder(r_throat, 80, cq.Vector(u0, AXIS_Y, z_throat - 80 + 0.01))))
    if tube_bot is not None:
        outer = outer.union(cq.Workplane("XY").add(cq.Solid.makeCylinder(r_throat + wall, z_throat - tube_bot, cq.Vector(u0, AXIS_Y, tube_bot))))
    return outer.intersect(halfspace_y(0)), inner.intersect(halfspace_y(PLATE_T))

def v_funnel(u0, z_throat, z_top, mouth_w, wall=4.0, front_t=2.0):
    """2D V-funnel (walls slant in the board plane) with a flat front wall - prints flat, back plate down, no supports"""
    t = FLOOR
    L = [(u0 - t, z_throat), (u0 - mouth_w / 2, z_top), (u0 - mouth_w / 2 - wall, z_top), (u0 - t - wall, z_throat)]
    R = [(2 * u0 - x, z) for x, z in L][::-1]
    walls = ext(L, 0, CH_Y + front_t).union(ext(R, 0, CH_Y + front_t))
    front = ext([(u0 - t - wall, z_throat), (u0 + t + wall, z_throat), (u0 + mouth_w / 2 + wall, z_top), (u0 - mouth_w / 2 - wall, z_top)], CH_Y - 0.5, CH_Y + front_t)
    keep = Polygon([(u0 - t - wall - 2, z_throat - 2), (u0 + t + wall + 2, z_throat - 2), (u0 + mouth_w / 2 + wall + 2, z_top + 2), (u0 - mouth_w / 2 - wall - 2, z_top + 2)])
    return walls.union(front), keep

def slotted_cover(pts, win_len=16.0, win_w=10.0, pitch=26.0, t=2.0):
    """front cover over a vertical drop (Y 28.5..31) with see-through windows narrower than the marble"""
    pts = dedup(pts)
    cov = ext(band_poly(pts, -(FLOOR + 4), FLOOR + 4), CH_Y - 0.5, CH_Y + t)
    z0, z1 = pts[:, 1].min(), pts[:, 1].max(); u = pts[0, 0]
    z = z1 - 12
    while z - win_len > z0 + 6:
        cov = cov.cut(box(u - win_w / 2, u + win_w / 2, CH_Y - 2, CH_Y + t + 2, z - win_len, z))
        z -= pitch
    return cov

def countersunk(body, holes):
    for x, z in holes:
        body = body.cut(cq.Workplane("XZ").center(x, z).circle(HOLE_D / 2).extrude(-40, both=True))
        cone = cq.Solid.makeCone(3.3, CSK_R, CSK_R - 3.3, pnt=cq.Vector(x, PLATE_T - (CSK_R - 3.3), z), dir=cq.Vector(0, 1, 0))
        body = body.cut(cq.Workplane("XY").add(cone)).cut(cq.Workplane("XZ").center(x, z).circle(CSK_R).extrude(-40).translate((0, PLATE_T, 0)))
    return body

def pick_holes(cands, keep, k, extra=lambda p: True):
    c = [p for p in cands if keep.distance(Point(p)) > CSK_R + 1.5 and extra(p)]
    if len(c) <= k: return c
    pick = [max(c, key=lambda h: h[0] + 0.3 * h[1])]
    while len(pick) < k:
        pick.append(max(c, key=lambda h: min((h[0] - q[0]) ** 2 + (h[1] - q[1]) ** 2 for q in pick)))
    return pick

# =====================================================================================
# SHAE - top row: start funnel -> switchback pipe slide -> hood -> Ian's hopper (u = 491.07)
# =====================================================================================
IAN_HOPPER_U, IAN_HOPPER_TOP = 558.8 - 67.73, 633.4
S = dict(start_u=45.0, mouth_r=24.0, throat_r=10.0, top=847.0, R0=20.0, slope=3.0, Rt=16.0, turn_u=512.0, RC=12.0)

def shae_path():
    sl = S["slope"]; z_throat = S["top"] - (S["mouth_r"] - S["throat_r"])
    vtop = z_throat - 6
    zc0 = vtop - 8
    segs = []
    v = np.array([(S["start_u"], z) for z in np.linspace(vtop, zc0, 6)])
    segs.append(("start_drop", v, -1))
    c0 = np.array([S["start_u"] + S["R0"], zc0])
    a = arc(c0, S["R0"], math.pi, math.radians(270 - sl))
    segs.append(("start_curve", a, -1))
    p = a[-1]; L1 = (S["turn_u"] - p[0]) / math.cos(math.radians(sl))
    r1 = line(p, -sl, L1); segs.append(("run1", r1, -1))
    # turn 1: clockwise 174 deg (outer wall = left normal side)
    p = r1[-1]; c1 = p + S["Rt"] * rn(-sl); a0 = math.atan2(*(p - c1)[::-1])
    t1 = arc(c1, S["Rt"], a0, a0 - math.radians(180 - 2 * sl)); segs.append(("turn1", t1, +1))
    p = t1[-1]; L2 = (p[0] - S["start_u"]) / math.cos(math.radians(sl))
    r2 = line(p, 180 + sl, L2); segs.append(("run2", r2, +1))
    # turn 2: counter-clockwise 174 deg (outer wall = right normal side)
    p = r2[-1]; c2 = p + S["Rt"] * ln(180 + sl); a0 = math.atan2(*(p - c2)[::-1])
    t2 = arc(c2, S["Rt"], a0, a0 + math.radians(180 - 2 * sl)); segs.append(("turn2", t2, -1))
    # run 3 -> hood (clockwise to straight down, exit exactly over Ian's hopper)
    p = t2[-1]
    cen_u = IAN_HOPPER_U - S["RC"]; start_u = cen_u - S["RC"] * rn(-sl)[0]
    L3 = (start_u - p[0]) / math.cos(math.radians(sl))
    r3 = line(p, -sl, L3); segs.append(("run3", r3, -1))
    p = r3[-1]; ch = p + S["RC"] * rn(-sl); a0 = math.atan2(*(p - ch)[::-1])
    hd = arc(ch, S["RC"], a0, 0.0, 30); segs.append(("hood", hd, +1))
    return segs, z_throat, vtop

def split_by_seams(pts, seams):
    """split a polyline wherever it crosses a vertical seam line u = s"""
    chunks = [[pts[0]]]
    for a, b in zip(pts[:-1], pts[1:]):
        for s in seams:
            if (a[0] - s) * (b[0] - s) < 0:
                t = (s - a[0]) / (b[0] - a[0]); m = a + t * (b - a)
                chunks[-1].append(m); chunks.append([m])
        chunks[-1].append(b)
    return [np.array(c) for c in chunks if len(c) >= 2]

def build_shae():
    segs, z_throat, vtop = shae_path()
    seams = [PW, 2 * PW]
    r0, r1 = row_z(3)
    pieces = {c: dict(solid=None, keep=Polygon()) for c in range(3)}
    drop = 0.0; last_piece = None; info = []
    for name, pts, side in segs:
        lid_pts = None
        if name in ("turn1", "turn2", "hood"):   # ceiling lid over the last 15 mm of the run before each turn
            prev = dedup(prev_pts); tdir = (prev[-1] - prev[-2]) / np.linalg.norm(prev[-1] - prev[-2])
            lid_pts = np.array([prev[-1] - tdir * 15, prev[-1] - tdir * 7.5, prev[-1]])
        for chunk in split_by_seams(pts, seams):
            c = int(np.clip(np.mean(chunk[:, 0]) // PW, 0, 2))
            if last_piece is not None and c != last_piece: drop += 0.4      # 0.4 mm step DOWN at every seam crossing
            last_piece = c
            ch = chunk + np.array([0, -drop])
            sol, kp = channel(ch, side)
            if lid_pts is not None and lid_pts[:, 0].mean() // PW == c:
                lp = lid_pts + np.array([0, -drop])
                ls, lk = channel(lp, side, rim=False); sol = sol.union(ls); kp = kp.union(lk); lid_pts = None
            P = pieces[c]; P["solid"] = sol if P["solid"] is None else P["solid"].union(sol); P["keep"] = P["keep"].union(kp)
        prev_pts = pts
        info.append((name, np.round(pts[0], 1).tolist(), np.round(pts[-1], 1).tolist()))
    # vertical drop inner wall + start funnel (piece 0)
    sd = np.vstack([[(S["start_u"], vtop + 0.5)], segs[0][1]])
    P = pieces[0]
    P["solid"] = P["solid"].union(ext(band_poly(sd, FLOOR, FLOOR + 4), 0, CH_Y))
    P["keep"] = P["keep"].union(Polygon(band_poly(sd, FLOOR, FLOOR + 4)))
    vf, vk = v_funnel(S["start_u"], vtop, S["top"], 2 * S["mouth_r"])
    P["solid"] = P["solid"].union(vf); P["keep"] = P["keep"].union(vk)
    # hood: vertical exit walls (short), piece 2
    hd = segs[-1][1]; ex = hd[-1]
    vex = np.array([(ex[0], z) for z in np.linspace(ex[1] - 0.8, ex[1] - 10, 4)])
    P2 = pieces[2]
    P2["solid"] = P2["solid"].union(ext(band_poly(vex - [0, 0.8], FLOOR, FLOOR + 4), 0, CH_Y))
    out = {}; holes_all = {}
    for c in range(3):
        u0, u1 = c * PW + 0.6, (c + 1) * PW - 0.6
        P = pieces[c]
        body = P["solid"].union(plate(u0, u1, r0 + 0.6, r1 - 0.6))
        body = body.intersect(box(u0, u1, -1, 80, r0 + 0.6, r1 + 60))
        if "funnel_inner" in P: body = body.cut(P["funnel_inner"])
        cands = inner_holes([3], [c])
        holes = pick_holes(cands, P["keep"], 4)
        body = countersunk(body, holes)
        out[f"shae_pipe_{c+1}"] = body; holes_all[f"shae_pipe_{c+1}"] = holes
    return out, holes_all, segs, info

# =====================================================================================
# ANTONIO - rows 0-1: catch under Ian's exit (u=178) -> drop -> momentum curve -> flap/flag -> exit hood (Group 2)
# =====================================================================================
IAN_EXIT_U, IAN_EXIT_Z = 178.0, 432.0
PIVOT = (hu(1, 4), hz(0, 5))          # flap lever pivot: a real board hole (u 304.8, z 154.9)
A = dict(slope=2.0, R=35.0, RC=20.0, exit_u=W + 15.0, exit_bot=84.0, catch_top=429.0, catch_r=20.0, catch_throat_r=10.5)
def a_track_z(u): return (PIVOT[1] - 24.0) - (u - PIVOT[0]) * math.tan(math.radians(A["slope"]))

def antonio_path():
    sl = A["slope"]
    ang_end = math.radians(270 - sl)
    cu = IAN_EXIT_U + A["R"]
    ce_u = cu + A["R"] * math.cos(ang_end)
    zc = a_track_z(ce_u) - A["R"] * math.sin(ang_end)
    throat = A["catch_top"] - (A["catch_r"] - A["catch_throat_r"])
    drop = np.array([(IAN_EXIT_U, z) for z in np.linspace(throat - 4, zc, 30)])
    curve = arc((cu, zc), A["R"], math.pi, ang_end, 60)
    p = curve[-1]
    cen_u = A["exit_u"] - A["RC"]; start_u = cen_u - A["RC"] * rn(-sl)[0]
    L = (start_u - p[0]) / math.cos(math.radians(sl))
    track = line(p, -sl, L, 40)
    q = track[-1]; ch = q + A["RC"] * rn(-sl); a0 = math.atan2(*(q - ch)[::-1])
    hood = arc(ch, A["RC"], a0, 0.0, 40)
    ex = hood[-1]
    exitv = np.array([(ex[0], z) for z in np.linspace(ex[1], A["exit_bot"], 8)])
    return dict(throat=throat, drop=drop, curve=curve, track=track, hood=hood, exitv=exitv, zc=zc)

# flap lever (pivots on a printed pin through the board hole at PIVOT)
LEV = dict(hub_r=8.0, pin_clear_r=3.5, flap_len=30.0, flap_w=8.0, arm_ang=30.0, arm_len=58.0, arm_w=5.0, y0=8.0, y1=16.0)
def lever_profile(rot_deg=0.0):
    pu, pz = PIVOT
    def R(p, a=rot_deg):
        a = math.radians(a); x, z = p[0] - pu, p[1] - pz
        return (pu + x * math.cos(a) - z * math.sin(a), pz + x * math.sin(a) + z * math.cos(a))
    w = LEV["flap_w"] / 2
    flap = [R((pu - w, pz)), R((pu + w, pz)), R((pu + w, pz - LEV["flap_len"] + w)), R((pu, pz - LEV["flap_len"])), R((pu - w, pz - LEV["flap_len"] + w))]
    a = math.radians(LEV["arm_ang"]); t = np.array([math.cos(a), math.sin(a)]); n = np.array([-t[1], t[0]]); aw = LEV["arm_w"] / 2
    p0 = np.array([pu, pz]); p1 = p0 + t * LEV["arm_len"]
    arm = [R(tuple(p0 + n * aw)), R(tuple(p0 - n * aw)), R(tuple(p1 - n * aw)), R(tuple(p1 + n * aw))]
    # flag: triangle hanging off the arm tip, on the arm's upper side
    fl = [R(tuple(p1)), R(tuple(p1 - t * 18)), R(tuple(p1 - t * 9 + n * 13))]
    return flap, arm, fl

def make_lever():
    flap, arm, fl = lever_profile(0)
    y0, y1 = LEV["y0"], LEV["y1"]
    body = ext(flap, y0, y1).union(ext(arm, y0, y1)).union(ext(fl, y0, y1))
    body = body.union(cq.Workplane("XZ", origin=(0, y0, 0)).center(*PIVOT).circle(LEV["hub_r"]).extrude(-(y1 - y0)))
    body = body.cut(cq.Workplane("XZ").center(*PIVOT).circle(LEV["pin_clear_r"]).extrude(-60, both=True))
    return body

def build_antonio():
    P = antonio_path()
    parts, holes_all = {}, {}
    rz0, rz1 = row_z(0); r1z0, r1z1 = row_z(1)
    # ---- A1: catch funnel + upper drop chute (row 1) ----
    fo, fk = v_funnel(IAN_EXIT_U, P["throat"] - 4, A["catch_top"], 2 * A["catch_r"])
    dr = P["drop"]
    up = dr[dr[:, 1] >= rz1 - 0.5] if False else dr[dr[:, 1] >= r1z0 + 0.6]
    up = np.vstack([up, [(IAN_EXIT_U, r1z0 + 0.6)]])
    walls = ext(band_poly(up, FLOOR, FLOOR + 4), 0, CH_Y).union(ext(band_poly(up, -(FLOOR + 4), -FLOOR), 0, CH_Y))
    keep = Polygon(band_poly(up, -(FLOOR + 6), FLOOR + 6)).buffer(0).union(fk)
    a1 = walls.union(fo).union(plate(150.0, 245.0, r1z0 + 0.6, A["catch_top"] - 12)).union(slotted_cover(up))
    h1 = pick_holes(inner_holes([1], [1]) + inner_holes([1], [0]), keep, 3, lambda p: 150 + 9 < p[0] < 245 - 9 and p[1] < A["catch_top"] - 22)
    parts["antonio_1_catch_drop"] = countersunk(a1, h1); holes_all["antonio_1_catch_drop"] = h1
    # ---- A2: lower drop + momentum curve + track to the seam + flap stops + switch pad (row 0, cols 0-1) ----
    lo = dr[dr[:, 1] <= rz1 - 0.6]; lo = np.vstack([[(IAN_EXIT_U, rz1 - 0.6)], lo])
    tr = P["track"]; seam = 2 * PW
    tr_a = np.vstack([tr[tr[:, 0] < seam], [(seam, a_track_z(seam))]])
    path_a = np.vstack([lo[:-1], P["curve"], tr_a[1:]])
    sol, keep = channel(np.vstack([P["curve"], tr_a[1:]]), -1)
    sol = sol.union(ext(band_poly(lo, FLOOR, FLOOR + 4), 0, CH_Y)).union(ext(band_poly(lo, -(FLOOR + 4), -FLOOR), 0, CH_Y))
    sol = sol.union(slotted_cover(lo))
    keep = keep.union(Polygon(band_poly(lo, -(FLOOR + 6), FLOOR + 6)).buffer(0))
    pu, pz = PIVOT
    # rest post (flag arm sits on it at 30 deg) and top stop (~95 deg), plus a spacer boss under the lever hub
    def polar(r, a): a = math.radians(a); return (pu + r * math.cos(a), pz + r * math.sin(a))
    rest = polar(36, 30); rest = (rest[0] + 2.0, rest[1] - LEV["arm_w"] / 2 - 4.2)
    top_stop = polar(34, 95 + 9)
    for (u, z) in (rest, top_stop):
        sol = sol.union(cq.Workplane("XZ").center(u, z).circle(4).extrude(-(LEV["y1"] + 1)))
    sol = sol.union(cq.Workplane("XZ", origin=(0, PLATE_T, 0)).center(pu, pz).circle(6.5).circle(3.3).extrude(-(LEV["y0"] - PLATE_T - 0.4)))
    # micro-switch pad (KW11-style 20x10 mm switch, 2x M2 holes 9.5 mm apart) - lever pokes into the flag arm's path near 90 deg
    sw = polar(44, 116)
    pad = cq.Workplane("XZ", origin=(0, PLATE_T, 0)).center(*sw).rect(24, 13).extrude(-2.0)
    pad = pad.rotate((sw[0], 0, sw[1]), (sw[0], 1, sw[1]), -(116 - 90))
    sol = sol.union(pad)
    plate_a2 = plate(150.0, seam - 0.6, 100.0, rz1 - 0.6)
    a2 = sol.union(plate_a2).intersect(box(150.0, seam - 0.6, -1, 80, 100.0, rz1 + 20))
    for dx in (-4.75, 4.75):     # switch screw holes
        hx = sw[0] + dx * math.cos(math.radians(116 - 90)); hzz = sw[1] - dx * math.sin(math.radians(116 - 90))
        a2 = a2.cut(cq.Workplane("XZ").center(hx, hzz).circle(1.1).extrude(-30, both=True))
    keep2 = keep.union(Point(PIVOT).buffer(LEV["arm_len"] + 14)).union(Point(sw).buffer(16))
    cands = [p for p in inner_holes([0], [0, 1]) if p != PIVOT]
    h2 = pick_holes(cands, keep2, 3, lambda p: 150 + 9 < p[0] < seam - 9 and 100 + 9 < p[1] < rz1 - 9)
    a2 = countersunk(a2, h2)
    a2 = a2.cut(cq.Workplane("XZ").center(*PIVOT).circle(HOLE_D / 2).extrude(-40, both=True))   # pivot pin hole (plain)
    parts["antonio_2_curve_flap_track"] = a2; holes_all["antonio_2_curve_flap_track"] = h2 + [PIVOT]
    # ---- A3: track end + exit hood + exit chute past the right edge (row 0, col 2) ----
    tr_b = np.vstack([[(seam, a_track_z(seam) - 0.4)], tr[tr[:, 0] > seam] - [0, 0.4]])
    sol, keep = channel(tr_b, -1)
    hd = P["hood"] - [0, 0.4]
    tq = dedup(tr_b); tdir = (tq[-1] - tq[-2]) / np.linalg.norm(tq[-1] - tq[-2]); lid = np.array([tq[-1] - tdir * 15, tq[-1] - tdir * 7.5, tq[-1]])
    hs, hk = channel(np.vstack([lid, hd[1:]]), +1, rim=False)
    ev = P["exitv"] - [0, 0.4]
    es, ek = channel(np.vstack([hd[-2:], ev[1:]]), +1, rim=False)
    inner = ext(band_poly(ev, -(FLOOR + 4), -FLOOR), 0, CH_Y)
    sol = sol.union(hs).union(es).union(inner)
    keep = keep.union(hk).union(ek)
    pl = plate(seam + 0.6, A["exit_u"] + FLOOR + 4, 80.0, 160.0)
    a3 = sol.union(pl)
    h3 = pick_holes(inner_holes([0], [2]), keep, 3, lambda p: seam + 9 < p[0] < W - 9 and 80 + 9 < p[1] < 160 - 9)
    parts["antonio_3_track_exit"] = countersunk(a3, h3); holes_all["antonio_3_track_exit"] = h3
    parts["antonio_flap_lever"] = make_lever()
    return parts, holes_all, P

if __name__ == "__main__":
    sh, shh, segs, info = build_shae()
    an, anh, AP = build_antonio()
    for x in info: print(x)
    print("antonio throat", round(AP["throat"], 1), "zc", round(AP["zc"], 1), "track", np.round(AP["track"][0], 1), np.round(AP["track"][-1], 1),
          "exit", np.round(AP["exitv"][0], 1), np.round(AP["exitv"][-1], 1))
    allp = {**sh, **an}; holes = {**shh, **anh}
    json.dump({k: [list(map(float, h)) for h in v] for k, v in holes.items()}, open(f"{OUT}/team_holes_viewer.json", "w"), indent=1)
    for k, v in allp.items():
        bb = v.val().BoundingBox()
        print(f"{k:28s} {bb.xlen:6.1f} x {bb.ylen:5.1f} x {bb.zlen:6.1f}  u {bb.xmin:6.1f}-{bb.xmax:6.1f} z {bb.zmin:6.1f}-{bb.zmax:6.1f} holes {len(holes.get(k, []))} valid {v.val().isValid()}")
        cq.exporters.export(v, f"{OUT}/{k}_viewer.step")
    # save paths for the sims
    np.save(f"{OUT}/shae_path.npy", np.vstack([s[1] for s in segs]))
    np.save(f"{OUT}/antonio_path.npy", np.vstack([AP["drop"], AP["curve"], AP["track"], AP["hood"], AP["exitv"]]))
