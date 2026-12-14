# ANSORI Site Worker: roles and dimensions

Modelled after the supplied reference image (front, side and back views of the three roles).

| Worker_Role | Role | EZ_Role | Pose | Vest | Other equipment |
|---|---|---|---|---|---|
| 1 | General worker | worker | Walking, mid-stride, arms swinging | Fluorescent yellow-green | Clear safety glasses |
| 2 | Guide (유도자) | guide | Right arm straight out to the side, palm down; left hand raised at the shoulder, palm forward (stop) | Fluorescent yellow-green, 유도자 printed on the back | Dark safety glasses |
| 3 | Signal person (신호수) | signal_person | Both arms raised overhead, a red light baton in each fist | Fluorescent orange, 신호수 printed on the back | Dark safety glasses, 2 light batons (0.49 m) |

All three: white hard hat with front peak and harness, navy work jacket with stand collar, navy cargo trousers with thigh pockets, grey work gloves, tan safety boots with a 30 mm rubber sole. Vests carry two horizontal and two vertical silver reflective tapes and a front zip.

## Height

Requested: 5'7" to 5'9" (1.70 to 1.75 m). Measured in Revit on the family geometry:

| Role | Top of head in boots | Feet | Top of helmet | Highest point | Eye height |
|---|---|---|---|---|---|
| 1 | 1.739 m (5'8.5") | on z = 0 | 1.763 m | 1.763 m | 1.624 m |
| 2 | 1.736 m (5'8.3") | on z = 0 | 1.760 m | 1.760 m | 1.626 m |
| 3 | 1.735 m (5'8.3") | on z = 0 | 1.759 m | 2.413 m (batons) | 1.625 m |

Body: adult male, MakeHuman macros gender 1.0, age 25 y, muscle 0.62, weight 0.52, 85 % East Asian / 15 % European; barefoot stature 1.698 m in the rest pose. Standing straight in boots raises the top of the head to about 1.735 m (5'8.3"). The walking worker is the same body.

## Footprint and envelope (from Revit)

| Role | x range (m) | y range (m) |
|---|---|---|
| 1 | -0.308 .. 0.302 | -0.400 .. 0.399 |
| 2 | -0.889 .. 0.394 | -0.204 .. 0.178 |
| 3 | -0.360 .. 0.360 | -0.204 .. 0.178 |

Orientation: the worker faces -Y (the family's Front view); +X is the worker's left. Insertion point: centre of the two boot soles at ground level.
