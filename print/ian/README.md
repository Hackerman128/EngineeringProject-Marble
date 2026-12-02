# Ian - the pegboard + middle section (hopper, slide, lucky block, exit funnel)

## 1. Pegboard (`pegboard/`)
| File | Qty | On the bed | Settings |
|---|---|---|---|
| plate.stl | 12 | front face DOWN (pockets up) | 0.2 mm, 3 walls, 15-20% gyroid |
| bowtie_key.stl | 36 (34 + 2 spare) | flat, chamfer up | 100% infill, 4 walls |
| foot.stl | 3 | on its side (triangle flat on the bed) | 4 walls, 25% infill, PETG preferred |

Hardware (store-bought): 6x M6 x 40 mm bolts + nuts + washers (or 1/4"-20 x 1.5"), two per foot.

Assembly: lay the 12 plates face-down in a 3 x 4 grid, press a bowtie key into every pocket pair across the seams
(34), stand the board up, slide each bottom plate into a foot and bolt each foot through its two bottom peg holes.
Board: 22 x 33 in, holes 6.6 mm at 1 in pitch (7 x 8 per plate).

## 2. Middle section (`marble_section/`) - plate row 2 (2nd row from the top)
| File | Qty | On the bed | Notes |
|---|---|---|---|
| hopper.stl | 1 | upright | add a brim (stands on a 5 mm edge) |
| slide_A.stl | 1 | back plate down | entry curve + upper ramp (right plate) |
| slide_B.stl | 1 | back plate down | lower ramp + hood (middle plate) |
| lucky_cube.stl | 1 | back plate down | tilted ? block - the "?" ends up on top |
| exit_funnel.stl | 1 | upright | drops into Antonio's catch |

13 screws + 13 thumb nuts (from Timothy). PLA/PETG, 0.2 mm, 3 walls, 15-20% infill.

### Screw holes (as you face the board, 2nd row from the top)
- **hopper**: plate 3 from left, hole 4 from left / 7 from bottom; plate 3 from left, hole 6 from left / 7 from bottom
- **slide_A**: plate 3 from left, hole 2 from left / 6 from bottom; hole 3 from left / 6 from bottom; hole 4 from left / 6 from bottom
- **slide_B**: plate 2 from left, hole 6 from left / 5 from bottom; hole 3 from left / 5 from bottom; hole 5 from left / 5 from bottom
- **lucky_cube**: plate 2 from left, hole 4 from left / 1 from bottom; hole 4 from left / 2 from bottom
- **exit_funnel**: plate 1 from left, hole 3 from left / 2 from bottom; hole 4 from left / 1 from bottom; hole 5 from left / 2 from bottom

Simulation: 2D sweeps in `results/marble_accuracy_tests.xlsx`; video `media/videos/2_ian_slide_lucky_block_funnel.mp4`.
