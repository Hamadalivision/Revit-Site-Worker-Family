# ANSORI Site Worker: roles and dimensions

## Roles

| Worker_Role | Role | EZ_Role | Vest | Helmet | Print (back / chest) | Pose and equipment |
|---|---|---|---|---|---|---|
| 1 | General worker | worker | Fluorescent yellow-green, 2 silver bands + braces | Yellow | ANSORI / none | Standing, arms relaxed at the sides, gloved hands |
| 2 | Guide (유도자) | guide | Fluorescent orange, 2 silver bands + braces | White | 유도자 / 유도자 | Right arm raised to the side, forearm up, red light baton (0.55 m); belt radio |
| 3 | Signal person (신호수) | signal_person | Fluorescent red, 2 silver bands + braces | White | 신호수 (white) / 신호수 | Right arm straight up with a red flag (0.35 x 0.30 m on a 0.62 m pole), left arm horizontal; whistle on a lanyard; belt radio |

Vest colours follow common hi-vis background colours (yellow-green, orange-red, red). The role colours are a modelling convention for this project, not a Korean legal requirement.

## Body (all roles)

| Item | Value | Source |
|---|---|---|
| Stature (bare head) | 1.736 m | Korean adult male, about 50th percentile (Size Korea), rounded |
| Height with helmet | 1.817 m | Model (helmet top) |
| Eye height | 1.612 m (EZ_EyeHeight 1.61 m) | Model |
| Shoulder joint height / half breadth | 1.375 m / 0.170 m | Estimate |
| Upper arm / forearm / hand length | 0.285 / 0.255 / 0.185 m | Estimate |
| Footprint (two boots) | 0.315 m wide x 0.298 m long | Model |
| Boot length | 0.295 m (about size 270-280) | Model |

## Envelope by role (from the Revit geometry)

| Role | Height (m) | x range (m) | y range (m) |
|---|---|---|---|
| 1 | 1.817 | -0.261 .. 0.261 | -0.149 .. 0.183 |
| 2 | 2.173 | -0.527 .. 0.261 | -0.223 .. 0.183 |
| 3 | 2.485 | -0.788 .. 0.888 | -0.149 .. 0.183 |

Orientation: the worker faces -Y (towards the family's Front view); +X is the worker's left. Rotate the instance in the project to face a machine.
Insertion point: centre of the two boot soles at ground level, so a scene `position` [x, y, z] is the feet.
