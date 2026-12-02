# Engineering Project - Marble Run

Design and physics simulation of a 3-person marble run on a modular, 3D-printable pegboard
(22 x 33 in, 3 x 4 plates, sized for a Bambu Lab P2S 256 mm bed).

The marble (16 mm) goes **Shae's section** (top: switchback pipe slide) -> **Ian's section**
(middle: hopper, slide, tilted lucky block, funnel) -> **Antonio's section** (bottom: long drop,
momentum curve, flag flap, exit) -> hand-off to the next group.

Everything is generated from Python: the CAD parts (CadQuery), the screw holes, the physics tests and
the Excel reports.

## Who prints what

| Person | Section | Folder |
|---|---|---|
| **Ian** | pegboard + middle section (hopper, slide, lucky block, exit funnel) | [`print/ian`](print/ian) |
| **Shae** | top section: switchback pipe slide | [`print/shae`](print/shae) |
| **Antonio** | bottom section: drop, momentum curve, flag flap, exit | [`print/antonio`](print/antonio) |
| **Timothy** | every printed screw, thumb nut and the flag pivot pin | [`print/timothy`](print/timothy) |

Each folder has ready-to-print STLs (already oriented, no supports) and a README with quantities, settings and the
exact pegboard holes each part screws into.

![Whole board](media/whole_board.png)

## Results (Blender rigid-body simulation, 54 runs per test set)

| Test | Made it | Time |
|---|---|---|
| Whole board, Shae -> Group 2 | 53 / 54 (98.1%) | 3.2 - 4.3 s |
| Shae's section on its own | 54 / 54 (100%) | 1.9 - 2.4 s |
| Antonio's section on its own | 53 / 54 (98.1%) | 0.78 - 1.29 s |

Each set varies marble bounciness (0.5 / 0.7 / 0.9), friction (0.2 / 0.4 / 0.6), where the
marble starts (3 positions) and drop height (2 heights). Both failures are the same problem: the
marble lifts the flag, then stops on the track just past the flap.

## Folders

```
print/            ready-to-print STLs + instructions, one folder per person
results/          all Excel workbooks (Blender tests + Ian's 2D sweeps + design comparison)
media/            board render, drawing, simulation videos (whole board + one per section)
mini/             one-plate miniature of the whole run (256 mm and 220 mm beds, 3MF ready to slice)
pegboard/         CadQuery model of the modular pegboard (Rev A: plates, bowtie keys, feet)
ian_section/      Ian's parts, printed screws/nuts, and a fast 2D Python physics sim
  results/          855-run sweeps of the current and first design (CSV) -> Excel
team_sections/    Shae's and Antonio's parts, built onto the same board
blender_sim/
  marble_sim_blender.py   3D rigid-body tests + per-section videos (runs inside Blender)
  whole_board_sim.blend   the scene: board, every printed part, marble, hinged flag lever
  data/                   JSON results from the runs above
  excel/                  JSON -> Excel workbooks with formulas and charts
```

## Setup

Python 3.10+:

```
pip install -r requirements.txt
```

Blender 5.x for the 3D simulation (Blender ships with its own Python; nothing to install).

## How to run

**1. Build the CAD** (writes STEP/STL to each folder's `out/`). Run each script from inside its folder:

```
cd pegboard      && python build.py
cd ian_section   && python build_parts.py && python export2.py
cd team_sections && python build_team.py   && python export_team.py
```

**2. 3D physics tests in Blender**

```
cd blender_sim
blender -b whole_board_sim.blend --python marble_sim_blender.py -- all
```

Modes: `full` (whole board), `shae`, `antonio`, `all`, `videos` (one real-time MP4 per section).
Writes `whole_board_results.json` and `segment_results.json`. You can also open the `.blend`, go to
the Scripting tab, open `marble_sim_blender.py` and press Run Script.
Each run takes about 3 s, so a full set of 54 takes about 3 minutes.

**3. Excel reports**

```
cd blender_sim/excel
python make_whole_board_xlsx.py   # -> whole_board_sim_tests.xlsx
python make_segment_xlsx.py       # -> shae_section_tests.xlsx, antonio_section_tests.xlsx
```

Each workbook has a Summary sheet (success rate, pass rate per checkpoint, time per part, success by
each variable, charts), a Tests sheet (one row per run) and a Notes sheet (how the runs were set up).

**4. Fast 2D sim of Ian's section** (no Blender needed)

```
cd ian_section
python sweep.py      && python make_xlsx.py      # current design, 855 runs
python sweep_v1.py   && python make_xlsx_v1.py   # first design
python make_compare.py                           # both designs side by side
```

## Mini version

`mini/256mm_plate/` (29.5% scale, 4.5 mm steel BB) and `mini/220mm_plate/` (25.7% scale, 4 mm steel ball):
the whole run fused into one board that prints flat in one go with no supports. Open the `.3mf` in Bambu Studio.
Rebuild with `python mini/build_mini.py` then `python mini/plate_mini.py` (set `MINI_SCALE=0.257` for the 220 mm bed;
needs `ian_section/out/*.step`, so run `ian_section/build_parts.py` first).

## Notes

- Units are mm. Parts are designed in "viewer" coordinates (u = mm from the board's left edge as
  you face it) and mirrored into the board frame (X = 558.8 - u) on export.
- Physics runs once per frame in Blender, so the scene must stay at **120 fps**. At 60 fps the
  marble moves about twice as fast and results change.
- Effective bounce on a hit = marble restitution x part restitution (0.6).
- These are simulations: real PLA/PETG, layer lines and screw fit change friction and bounce. Use
  the numbers to compare conditions, then test the printed parts.
