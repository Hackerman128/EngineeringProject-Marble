# Freestanding Modular Pegboard: 22" x 33"

## Parts to print (all fit the P2S 256 mm bed, no supports needed)
| File | Qty | Orientation | Suggested settings |
|---|---|---|---|
| plate.stl | 12 | Front face DOWN on the plate (pockets face up) | PLA/PETG, 0.2 mm layers, 3 walls, 15-20% gyroid |
| bowtie_key.stl | 36 (34 + 2 spares) | Flat, chamfer up | 100% infill, 4 walls (they take the load) |
| foot.stl | 3 | On its side (triangle profile flat on the bed) | 4 walls, 25% infill, PETG preferred |

## Hardware
- 6x M6 x 40 mm bolts + nuts + washers (or 1/4"-20 x 1.5"), two per foot, passing through the bottom two peg holes of each bottom plate.

## Assembly
1. Lay all 12 plates face-down in a 3 x 4 grid.
2. Press a bowtie key into each pocket pair across every seam (34 total). Chamfered side goes in first. A rubber mallet helps.
   - Too tight: change KEY_CLEAR in build.py from 0.15 to 0.2. Too loose: try 0.1, or add a drop of CA glue for a permanent board.
3. Stand the board up and slide the bottom edge of each bottom plate into a foot slot (centered on the plate).
4. Bolt each foot through the two peg holes.

## Specs
- Plate: 186.3 x 209.6 mm, 6 mm face (works with standard 1/4" pegboard hooks), 12 mm at the key bosses
- Holes: 6.6 mm (1/4" + clearance) at 1" pitch, 7 x 8 per plate, 672 total
- Overall: 22" x 33" board, standing about 850 mm tall on 240 mm deep feet

Everything is parametric in build.py (CadQuery). Change the numbers at the top and re-run `python3 build.py`.
The .step files open directly in Fusion (File > Open > Open from my computer).
