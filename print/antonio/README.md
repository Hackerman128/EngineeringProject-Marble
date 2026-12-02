# Antonio - bottom section: drop, momentum curve, flag, exit to Group 2

Catch funnel under Ian's exit -> 250 mm covered drop (windows show the marble) -> momentum curve -> marble pushes the
flap -> flag swings up ~63 deg -> exit hood drops the marble off the bottom-right corner to Group 2.

| File | Qty | On the bed | Notes |
|---|---|---|---|
| antonio_1_catch_drop.stl | 1 | back plate down | 2nd row from bottom, middle plate |
| antonio_2_curve_flap_track.stl | 1 | back plate down | bottom row, middle plate (flag rest/stop posts + switch pad) |
| antonio_3_track_exit.stl | 1 | back plate down | bottom row, right plate; overhangs the board edge ~28 mm |
| antonio_flap_lever.stl | 1 | flat | the flag lever; PLA or PETG |

7 screws + 7 thumb nuts, plus the **pivot pin** and 1 extra thumb nut (all from Timothy).

## Print settings (unless noted)
PLA or PETG, 0.4 mm nozzle, 0.2 mm layers, 3 walls, 15-20% infill, **no supports**.
Every file is already oriented the way it should sit on the bed. All parts fit a Bambu P2S (256 mm).

## Mounting
Parts bolt to the pegboard with the printed screws + thumb nuts (Timothy prints them for everyone).
Push the screw through the part from the front (countersunk head sits flush), spin the thumb nut on behind the board,
snug by hand. Plates are counted **as you face the front of the board**; holes are counted from that plate's
bottom-left corner (each plate has 7 holes across, 8 up).

## Screw holes
- **antonio_1_catch_drop**
  - plate 2 from left in the 2nd row from bottom, hole 2 from left / 7 from bottom
  - plate 2 from left in the 2nd row from bottom, hole 2 from left / 2 from bottom
  - plate 2 from left in the 2nd row from bottom, hole 2 from left / 4 from bottom
- **antonio_2_curve_flap_track**
  - plate 2 from left in the bottom row, hole 2 from left / 7 from bottom
  - PIVOT (pivot pin, not a screw): plate 2 from left in the bottom row, hole 5 from left / 6 from bottom
- **antonio_3_track_exit**
  - plate 3 from left in the bottom row, hole 2 from left / 4 from bottom
  - plate 3 from left in the bottom row, hole 3 from left / 4 from bottom
  - plate 3 from left in the bottom row, hole 4 from left / 4 from bottom

## Flag lever
Pivot pin goes through the lever hub, through antonio_2 and the board; thumb nut behind. Tighten only until the lever
still swings freely. At rest the arm sits on the lower post; the marble pushes the flap and the flag swings up to the top post.
Optional music: a KW11-style micro-switch (20 x 10 mm, M2 screws 9.5 mm apart) on the small pad up-left of the pivot.

## Hand-off to Group 2
Marble drops straight down 15 mm past the board's right edge, 72 mm above the table, 14 mm out from the board face.

Simulation: 53 / 54 runs made it (`results/antonio_section_tests.xlsx`). The one failure stopped just past the flag flap;
test that spot first once it's printed.
