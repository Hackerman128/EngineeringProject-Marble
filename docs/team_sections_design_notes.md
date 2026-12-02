# Team sections - Shae (top) and Antonio (bottom), redesigned onto the Rev A pegboard

Open in Fusion: the design "marble_run_full_board" (unsaved) has the board + every part + screws.
To rebuild it: import pegboard_files/pegboard_assembly.step and team_sections/marble_parts_and_fasteners.step into one design.

## Marble path (whole board, ~3.8 s in the Blender physics sim)
1. SHAE (top plate row): drop the marble into the V start funnel (top-left) -> 3 green runs at 3 deg with 2 switchback turns
   -> hood drops it straight down into Ian's catch funnel.
2. IAN (row 2): catch -> left ramp -> hood -> tilted ? cube -> exit funnel.
3. ANTONIO (bottom two rows): catch under Ian's exit -> 250 mm covered drop (windows let you see the marble)
   -> momentum curve (~2 m/s) -> hits the BUTTON FLAP -> the lever swings up, FLAG RAISES (~63 deg), marble rolls under
   -> exit hood turns it straight down off the bottom-right corner -> GROUP 2.

## Hand-off to Group 2
Marble drops straight down 15 mm past the board's right edge, 72 mm above the table, 14 mm out from the board face.
Group 2's funnel goes under that point (rim below ~65 mm, at least 50 mm across).

## Parts (print/ folder - all oriented, no supports)
| File | Qty | Notes |
|---|---|---|
| shae_pipe_1 / _2 / _3 | 1 each | one per top-row plate (left/middle/right), back plate down. Print green. |
| antonio_1_catch_drop | 1 | row 1, back plate down |
| antonio_2_curve_flap_track | 1 | row 0, back plate down (has the flag rest/stop posts + switch pad) |
| antonio_3_track_exit | 1 | row 0 right plate, overhangs the board edge by ~28 mm |
| antonio_flap_lever | 1 | print flat, PETG or PLA, 100% infill not needed |
| pivot_pin | 1 | head down, PETG 100% infill - smooth shank is the lever's axle |
| printed_screw + thumb_nut | 19 + 19 (+ spares) | for the team parts (Ian's section needs 13 more) |

## Flag lever assembly
pivot_pin goes through the lever hub (7 mm hole, spins freely), through antonio_2's plate and the board; thumb nut behind.
Snug the nut only until the lever still swings freely. At rest the flag arm sits on the lower post; the marble pushes
the flap and the arm swings up to the top post. Gravity brings it back.
Music (optional): screw a KW11-style micro-switch (20x10 mm, M2 screws, holes 9.5 mm apart) onto the small pad
up-left of the pivot so the flag arm presses its lever at full rise; wire it to a greeting-card sound module.

## What changed from the original STLs
- Shae's spiral: 280 mm tall (taller than the P2S's 256 mm), a sealed pipe (internal supports impossible to remove),
  and a free-standing 178 mm coil with no way to mount it. Replaced by a flat switchback "pipe slide" that keeps the
  look (green, rounded turns) and bolts to the board.
- ramp.stl: 64 faces, 6 loose pieces, not watertight - not printable. Its idea (a long run) is now Antonio's track.
- Sketch "stairs": read as the flag rising. Tell Claude if you meant steps for the marble to bounce down.

## Checked
- No part collides with another part, Ian's section or the board; every nut clears the bosses behind the board.
- 16 mm sphere swept along every path: no contact (except the flap, which it is meant to hit).
- Full-board Blender rigid-body sim: marble goes start -> Group 2 hand-off; flag rises to 63 deg and returns.
- Simulations, not prints. Test the lever and one switchback turn first.
