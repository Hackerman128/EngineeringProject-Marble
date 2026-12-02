"""
Modular freestanding pegboard - 22" x 33" total, 3 x 4 grid of identical plates.
Plates join with dovetail "bowtie" keys pressed into pockets on the back.
Three slotted feet hold the board upright.
Every part fits a Bambu Lab P2S (256 x 256 x 256 mm) and prints without supports.
Units: mm
"""
import cadquery as cq
import os

OUT = os.path.join(os.path.dirname(__file__), "out")
os.makedirs(OUT, exist_ok=True)

IN = 25.4
# ---------------- overall ----------------
COLS, ROWS = 3, 4
BOARD_W, BOARD_H = 22 * IN, 33 * IN
PW, PH = BOARD_W / COLS, BOARD_H / ROWS          # 186.27 x 209.55

# ---------------- plate ----------------
FACE_T = 6.0          # face thickness (works with standard 1/4" pegboard hooks)
BOSS_T = 6.0          # extra thickness of the back bosses that hold the keys
HOLE_D = 6.6          # 1/4" peg hole + print clearance
PITCH = 1 * IN        # standard 1" pegboard spacing
NCOL_H = 7            # holes per row in a plate
NROW_H = 8            # holes per column in a plate

# ---------------- bowtie key ----------------
K_HALF = 11.0         # key length on each side of the seam
K_WAIST = 12.0        # key width at the seam
K_END = 20.0          # key width at its ends (the flare locks it in)
POCKET_D = BOSS_T     # pocket depth into the boss (the face is the pocket floor)
KEY_CLEAR = 0.15      # clearance per side - press fit on a P2S, tune if needed
KEY_T = POCKET_D - 0.2
BOSS_IN = 13.0        # how far the boss reaches in from the edge
BOSS_LEN = 32.0       # boss length along the edge

# key positions along each edge (fractions of edge length)
KEY_FRACS = (0.25, 0.75)

# ---------------- foot ----------------
FOOT_LEN = 240.0      # front-to-back footprint
FOOT_W = 50.0         # width along the board
FOOT_BASE_T = 12.0
SLOT_W = FACE_T + 0.4
SLOT_DEPTH = 52.0
CHEEK = 9.0           # wall thickness each side of the slot
FOOT_TOP = FOOT_BASE_T + SLOT_DEPTH + 6
GUSSET_HALF = 95.0    # gusset reach from centre at base level
BOLT_D = 6.6          # M6 or 1/4"-20 bolt through the peg holes


def hole_positions():
    x0 = (PW - (NCOL_H - 1) * PITCH) / 2
    y0 = (PH - (NROW_H - 1) * PITCH) / 2
    return [(x0 + i * PITCH, y0 + j * PITCH) for i in range(NCOL_H) for j in range(NROW_H)]


def half_bowtie_pts(edge, s):
    """Trapezoid (half key pocket) for a key centred at distance s along an edge.
    Narrow side on the edge, flaring inward. Returns 2D points in plate XY."""
    w, e = K_WAIST / 2, K_END / 2
    d = K_HALF
    if edge == "bottom":
        return [(s - w, 0), (s + w, 0), (s + e, d), (s - e, d)]
    if edge == "top":
        return [(s - w, PH), (s - e, PH - d), (s + e, PH - d), (s + w, PH)]
    if edge == "left":
        return [(0, s - w), (d, s - e), (d, s + e), (0, s + w)]
    if edge == "right":
        return [(PW, s - w), (PW, s + w), (PW - d, s + e), (PW - d, s - e)]


def boss_rect(edge, s):
    L, D = BOSS_LEN, BOSS_IN
    if edge == "bottom":
        return (s - L / 2, 0, L, D)
    if edge == "top":
        return (s - L / 2, PH - D, L, D)
    if edge == "left":
        return (0, s - L / 2, D, L)
    if edge == "right":
        return (PW - D, s - L / 2, D, L)


def key_sites():
    sites = []
    for f in KEY_FRACS:
        sites += [("bottom", PW * f), ("top", PW * f), ("left", PH * f), ("right", PH * f)]
    return sites


def make_plate():
    # face printed face-down, so z=0 is the front surface
    plate = cq.Workplane("XY").rect(PW, PH, centered=False).extrude(FACE_T)
    # bosses
    for edge, s in key_sites():
        x, y, w, h = boss_rect(edge, s)
        boss = (cq.Workplane("XY").workplane(offset=FACE_T)
                .center(x + w / 2, y + h / 2).rect(w, h).extrude(BOSS_T))
        plate = plate.union(boss)
    # peg holes
    holes = (cq.Workplane("XY").workplane(offset=-1).pushPoints(hole_positions())
             .circle(HOLE_D / 2).extrude(FACE_T + BOSS_T + 2))
    plate = plate.cut(holes)
    # key pockets (from the back, stop at the face)
    for edge, s in key_sites():
        pts = half_bowtie_pts(edge, s)
        pocket = (cq.Workplane("XY").workplane(offset=FACE_T)
                  .polyline(pts).close().extrude(POCKET_D + 1))
        plate = plate.cut(pocket)
    # small chamfer on the front edges so seams look clean
    return plate


def make_key():
    w = K_WAIST / 2 - KEY_CLEAR
    e = K_END / 2 - KEY_CLEAR
    d = K_HALF - KEY_CLEAR
    pts = [(-d, -e), (0, -w), (d, -e), (d, e), (0, w), (-d, e)]
    key = cq.Workplane("XY").polyline(pts).close().extrude(KEY_T)
    key = key.edges("|Z").fillet(0.4)
    key = key.faces(">Z").edges().chamfer(0.4)   # lead-in chamfer for pressing in
    return key


def make_foot():
    """Printed on its side: profile in XY (X = front/back, Y = up), extruded FOOT_W in Z."""
    sw = SLOT_W / 2
    cw = sw + CHEEK
    prof = [(-FOOT_LEN / 2, 0), (FOOT_LEN / 2, 0), (FOOT_LEN / 2, FOOT_BASE_T),
            (GUSSET_HALF, FOOT_BASE_T), (cw, FOOT_TOP), (-cw, FOOT_TOP),
            (-GUSSET_HALF, FOOT_BASE_T), (-FOOT_LEN / 2, FOOT_BASE_T)]
    foot = cq.Workplane("XY").polyline(prof).close().extrude(FOOT_W)
    # slot for the board face
    slot = (cq.Workplane("XY").center(0, FOOT_BASE_T + (SLOT_DEPTH + 20) / 2)
            .rect(SLOT_W, SLOT_DEPTH + 20).extrude(FOOT_W))
    foot = foot.cut(slot)
    # lightening windows in the gussets
    for sgn in (-1, 1):
        win = [(sgn * (cw + 6), FOOT_BASE_T + 5),
               (sgn * (GUSSET_HALF - 22), FOOT_BASE_T + 5),
               (sgn * (cw + 6), FOOT_TOP - 22)]
        foot = foot.cut(cq.Workplane("XY").polyline(win).close().extrude(FOOT_W))
    # bolt holes lining up with the bottom two rows of peg holes on the plate
    y0 = (PH - (NROW_H - 1) * PITCH) / 2
    for hy in (y0, y0 + PITCH):
        bolt = (cq.Workplane("YZ").workplane(offset=-FOOT_LEN)
                .center(FOOT_BASE_T + hy, FOOT_W / 2).circle(BOLT_D / 2).extrude(2 * FOOT_LEN))
        foot = foot.cut(bolt)
    # chamfer the base bottom edges a little to avoid elephant foot on the floor contact
    return foot


if __name__ == "__main__":
    plate = make_plate()
    key = make_key()
    foot = make_foot()
    for name, obj in (("plate", plate), ("bowtie_key", key), ("foot", foot)):
        bb = obj.val().BoundingBox()
        print(f"{name}: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
        cq.exporters.export(obj, os.path.join(OUT, f"{name}.stl"), tolerance=0.05, angularTolerance=0.1)
        cq.exporters.export(obj, os.path.join(OUT, f"{name}.step"))

    # ---- assembly (board vertical, front facing -Y) ----
    asm = cq.Assembly()
    for c in range(COLS):
        for r in range(ROWS):
            p = plate.rotate((0, 0, 0), (1, 0, 0), 90).translate((c * PW, 0, FOOT_BASE_T + r * PH))
            asm.add(p, name=f"plate_r{r}_c{c}", color=cq.Color(0.85, 0.85, 0.85))
    # keys: in the pockets on the back (back face at y = +FACE_T after rotation... see below)
    n = 0
    for c in range(COLS):
        for r in range(ROWS):
            ox, oz = c * PW, FOOT_BASE_T + r * PH
            if c < COLS - 1:
                for f in KEY_FRACS:
                    k = (key.rotate((0, 0, 0), (1, 0, 0), 90)
                         .translate((ox + PW, -FACE_T, oz + PH * f)))
                    asm.add(k, name=f"key{n}", color=cq.Color(0.9, 0.35, 0.1)); n += 1
            if r < ROWS - 1:
                for f in KEY_FRACS:
                    k = (key.rotate((0, 0, 0), (0, 0, 1), 90).rotate((0, 0, 0), (1, 0, 0), 90)
                         .translate((ox + PW * f, -FACE_T, oz + PH)))
                    asm.add(k, name=f"key{n}", color=cq.Color(0.9, 0.35, 0.1)); n += 1
    for c in range(COLS):
        # foot profile X -> world Y (front/back), profile Y -> world Z, extrude Z -> world X
        f_ = (foot.rotate((0, 0, 0), (1, 0, 0), 90).rotate((0, 0, 0), (0, 0, 1), 90)
              .translate((c * PW + PW / 2 - FOOT_W / 2, -FACE_T / 2, 0)))
        asm.add(f_, name=f"foot{c}", color=cq.Color(0.2, 0.45, 0.8))
    print("keys in assembly:", n)
    asm.save(os.path.join(OUT, "pegboard_assembly.step"))
    cq.exporters.export(asm.toCompound(), os.path.join(OUT, "pegboard_assembly.stl"), tolerance=0.2)
