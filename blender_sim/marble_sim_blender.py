"""
Marble-run physics tests in Blender (rigid-body / Bullet).

Needs the scene file  whole_board_sim.blend  (the pegboard + every printed part as passive
mesh colliders, the 16 mm marble, and Antonio's flag lever on a hinge).

Run it either way:
  1. Blender GUI  : open whole_board_sim.blend -> Scripting tab -> open this file -> Run Script
  2. Command line : blender -b whole_board_sim.blend --python marble_sim_blender.py -- full
                    (modes: full | shae | antonio | all | videos)

Results are written as JSON next to the .blend file (or to --out <folder>):
  whole_board_results.json  - 54 runs of the whole board (Shae -> Ian -> Antonio -> Group 2)
  segment_results.json      - 54 runs each of Shae's and Antonio's sections on their own
Turn them into Excel with the scripts in  excel/ .

Coordinates: Blender units are metres in the board frame (X along the board, Y out of the face,
Z up). The code reports positions in "viewer" mm: u = distance from the board's left edge as you
face it (u = 558.8 - X*1000), z = height in mm.
"""
import bpy, math, itertools, json, os, sys, time

W = 0.5588                 # board width (m)
FPS = 120                  # physics runs once per frame -> keep 120 fps for every test
SUBSTEPS = 40
PART_RESTITUTION = 0.6     # set on the printed parts in the .blend; effective bounce = marble e * this

scn = bpy.context.scene
world = scn.rigidbody_world
marble = bpy.data.objects["marble"]
lever = bpy.data.objects["flag_lever"]

# the test grid: 3 bounciness x 3 friction x 3 start offsets x 2 heights = 54 runs
GRID_FULL = list(itertools.product((0.5, 0.7, 0.9), (0.2, 0.4, 0.6), (-10, 0, 10), (0, 40)))
GRID_SHAE = GRID_FULL
GRID_ANT = list(itertools.product((0.5, 0.7, 0.9), (0.2, 0.4, 0.6), (-4, 0, 4), (0, 40)))


# ----------------------------------------------------------------------------------------- helpers
def _bake(frames):
    """free the old cache, force Blender to rebuild collision shapes, bake `frames` frames"""
    scn.render.fps = FPS; scn.render.fps_base = 1.0
    with bpy.context.temp_override(scene=scn, point_cache=world.point_cache):
        bpy.ops.ptcache.free_bake()
    world.substeps_per_frame = SUBSTEPS + 1; world.substeps_per_frame = SUBSTEPS   # invalidates stale shapes
    world.point_cache.frame_start = 1; world.point_cache.frame_end = frames
    scn.frame_start = 1; scn.frame_end = frames; scn.frame_set(1)
    with bpy.context.temp_override(scene=scn, point_cache=world.point_cache):
        bpy.ops.ptcache.bake(bake=True)

def _pos(f):
    scn.frame_set(f); p = marble.matrix_world.translation
    return ((W - p.x) * 1000.0, p.y * 1000.0, p.z * 1000.0)

def _lever_deg():
    return math.degrees(lever.matrix_world.to_euler().y)

def _place_marble(u_mm, z_mm, e, mu, hold_frames=0):
    """put the marble at (u, z) on the channel centre line (Y = 14 mm).
    hold_frames > 0 keeps it still that long (lets the flag lever settle) before releasing it."""
    marble.animation_data_clear(); marble.rigid_body.kinematic = False
    scn.frame_set(1)
    marble.location = (W - u_mm / 1000.0, 0.014, z_mm / 1000.0); marble.rotation_euler = (0, 0, 0)
    marble.rigid_body.restitution = e; marble.rigid_body.friction = mu
    if hold_frames:
        marble.rigid_body.kinematic = True
        marble.keyframe_insert("location", frame=1); marble.keyframe_insert("location", frame=hold_frames)
        marble.keyframe_insert("rigid_body.kinematic", frame=hold_frames)
        marble.rigid_body.kinematic = False
        marble.keyframe_insert("rigid_body.kinematic", frame=hold_frames + 1)

def _cleanup():
    marble.animation_data_clear(); marble.rigid_body.kinematic = False

def _speed(a, b):            # mm/frame -> m/s
    return math.dist(a, b) * FPS / 1000.0


# ----------------------------------------------------------------------------------- whole board
def run_full(e, mu, du, dz, frames=480):
    """marble dropped into Shae's start funnel; times (s) when it reaches each section"""
    _place_marble(45.0 + du, 862.0 + dz, e, mu)
    _bake(frames)
    r = dict(e=e, mu=mu, du=du, dz=dz, shae=None, ian=None, ant_drop=None, flap_hit=None, exit=None,
             flag_deg=0.0, lost_at=None, last=None)
    for f in range(1, frames + 1):
        u, y, z = _pos(f); t = round(f / FPS, 3)
        if r["shae"] is None and 455 < u < 527 and z < 630: r["shae"] = t          # into Ian's hopper
        if r["shae"] and r["ian"] is None and 150 < u < 206 and z < 425: r["ian"] = t   # into Antonio's catch
        if r["ian"] and r["ant_drop"] is None and u > 225 and 110 < z < 150: r["ant_drop"] = t  # through the curve
        if r["ant_drop"] and r["flap_hit"] is None and u > 312: r["flap_hit"] = t      # past the flag flap
        if r["flap_hit"] and r["exit"] is None and 560 < u < 590 and z < 90: r["exit"] = t   # to Group 2
        if f > 200: r["flag_deg"] = max(r["flag_deg"], _lever_deg())
        if r["lost_at"] is None and (z < 0 or u < -20 or u > 620) and r["exit"] is None: r["lost_at"] = t
        if r["exit"] is not None and f > r["exit"] * FPS + 20: break
    r["last"] = [round(u, 1), round(y, 1), round(z, 1)]; r["flag_deg"] = round(r["flag_deg"], 1)
    _cleanup(); return r


# --------------------------------------------------------------------------------- Shae on its own
def run_shae(e, mu, du, dz, frames=360):
    _place_marble(45.0 + du, 862.0 + dz, e, mu)
    _bake(frames)
    r = dict(e=e, mu=mu, du=du, dz=dz, turn1=None, turn2=None, hood=None, exit_speed=None, max_speed=0.0, last=None)
    prev = None
    for f in range(1, frames + 1):
        u, y, z = _pos(f); v = _speed((u, y, z), prev) if prev else 0.0
        r["max_speed"] = max(r["max_speed"], v)
        if r["turn1"] is None and u > 500 and z > 700: r["turn1"] = round(f / FPS, 3)
        if r["turn1"] and r["turn2"] is None and u < 60 and z > 660: r["turn2"] = round(f / FPS, 3)
        if r["hood"] is None and 455 < u < 527 and z < 638:
            r["hood"] = round(f / FPS, 3); r["exit_speed"] = round(v, 2); break
        prev = (u, y, z)
    r["last"] = [round(u, 1), round(y, 1), round(z, 1)]; r["max_speed"] = round(r["max_speed"], 2)
    _cleanup(); return r


# ------------------------------------------------------------------------------ Antonio on its own
def run_antonio(e, mu, du, dz, hold=60, frames=330):
    """marble held above Antonio's catch for `hold` frames (flag lever settles), then released"""
    _place_marble(178.0 + du, 440.0 + dz, e, mu, hold_frames=hold)
    _bake(frames)
    r = dict(e=e, mu=mu, du=du, dz=dz, curve=None, flap=None, exit=None, flag_deg=0.0,
             curve_speed=None, exit_speed=None, last=None)
    prev = None
    for f in range(hold, frames + 1):
        u, y, z = _pos(f); t = round((f - hold) / FPS, 3); ang = _lever_deg()
        v = _speed((u, y, z), prev) if prev else 0.0
        if f > hold + 2: r["flag_deg"] = max(r["flag_deg"], ang)
        if r["curve"] is None and u > 225 and z < 150: r["curve"] = t; r["curve_speed"] = round(v, 2)
        if r["flap"] is None and ang > 10 and f > hold + 2: r["flap"] = t
        if r["exit"] is None and 560 < u < 590 and z < 90: r["exit"] = t; r["exit_speed"] = round(v, 2)
        prev = (u, y, z)
        if r["exit"] is not None and f > hold + r["exit"] * FPS + 30: break
    r["last"] = [round(u, 1), round(y, 1), round(z, 1)]; r["flag_deg"] = round(r["flag_deg"], 1)
    _cleanup(); return r


# ------------------------------------------------------------------------------------------ batches
def batch(fn, grid, long_frames, done_key, label):
    out = []; t0 = time.time()
    for i, g in enumerate(grid, 1):
        r = fn(*g)
        if r[done_key] is None:                          # slow or stuck: re-run with a longer window
            r = fn(*g, frames=long_frames); r["rerun"] = True
        out.append(r)
        print(f"[{label}] {i}/{len(grid)} e={g[0]} mu={g[1]} du={g[2]} dz={g[3]} -> "
              f"{'PASS' if r[done_key] is not None else 'FAIL'} ({time.time() - t0:.0f}s)")
    ok = sum(r[done_key] is not None for r in out)
    print(f"[{label}] {ok}/{len(out)} = {100 * ok / len(out):.1f}% made it")
    return out

def run_all_full():   return batch(run_full, GRID_FULL, 1000, "exit", "whole board")
def run_all_shae():   return batch(run_shae, GRID_SHAE, 720, "hood", "Shae")
def run_all_antonio(): return batch(run_antonio, GRID_ANT, 900, "exit", "Antonio")


# ----------------------------------------------------------------------------- per-section videos
def render_segment(path, label, u, z, frames, cam_u, cam_z, view_width, show, hold=0, start=1):
    """real-time 120 fps MP4 of one section; only parts whose name starts with a prefix in `show` render"""
    for o in bpy.data.objects:
        if o.type == "MESH" and not o.name.startswith("levcol"):
            o.hide_render = not (o.name in ("marble", "pegboard") or o.name.split("_")[0] in show
                                 or (o.name == "flag_lever" and "antonio" in show))
    _place_marble(u, z, 0.8, 0.4, hold_frames=hold)
    _bake(frames)
    r = scn.render; cam = scn.camera
    cam.data.type = "PERSP"; cam.data.lens = 50; cam.data.sensor_width = 36; cam.data.sensor_fit = "HORIZONTAL"
    cam.location = (W - cam_u / 1000, view_width * 50 / 36, cam_z / 1000); cam.rotation_euler = (math.pi / 2, 0, math.pi)
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1280, 720, 100
    r.image_settings.media_type = "VIDEO"; r.ffmpeg.format = "MPEG4"; r.ffmpeg.codec = "H264"
    r.ffmpeg.constant_rate_factor = "HIGH"
    r.use_stamp = True
    for a in dir(r):
        if a.startswith("use_stamp_") and isinstance(getattr(r, a), bool):
            try: setattr(r, a, False)
            except Exception: pass
    r.use_stamp_note = True; r.stamp_note_text = label; r.stamp_font_size = 24
    scn.frame_start, scn.frame_end, scn.frame_step = start, frames, 1
    r.filepath = path
    bpy.ops.render.render(animation=True)
    for o in bpy.data.objects:
        if o.type == "MESH" and not o.name.startswith("levcol"): o.hide_render = False
    _cleanup()

def render_all_segments(folder):
    os.makedirs(folder, exist_ok=True)
    render_segment(os.path.join(folder, "1_shae_pipe_slide_"), "SHAE - switchback pipe slide (real time)",
                   45.0, 862.0, 270, 279.4, 752.0, 0.70, ("shae",))
    render_segment(os.path.join(folder, "2_ian_slide_lucky_block_funnel_"), "IAN - hopper, slide, lucky block, funnel (real time)",
                   491.07, 648.0, 120, 295.0, 535.0, 0.66, ("ian",))
    render_segment(os.path.join(folder, "3_antonio_drop_curve_flag_exit_"), "ANTONIO - drop, curve, flag flap, exit (real time)",
                   178.0, 440.0, 290, 365.0, 255.0, 0.68, ("antonio",), hold=150, start=140)


# ---------------------------------------------------------------------------------------------- main
def _out_dir():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--out" in argv: return argv[argv.index("--out") + 1]
    return os.path.dirname(bpy.data.filepath) or os.getcwd()

def main(mode="all"):
    out = _out_dir()
    if mode in ("full", "all"):
        json.dump(run_all_full(), open(os.path.join(out, "whole_board_results.json"), "w"), indent=1)
    if mode in ("shae", "antonio", "all"):
        seg = {}
        if mode in ("shae", "all"): seg["shae"] = run_all_shae()
        if mode in ("antonio", "all"): seg["antonio"] = run_all_antonio()
        json.dump(seg, open(os.path.join(out, "segment_results.json"), "w"), indent=1)
    if mode == "videos":
        render_all_segments(os.path.join(out, "segment_videos"))
    print("done ->", out)

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    main(argv[0] if argv and not argv[0].startswith("--") else "all")
