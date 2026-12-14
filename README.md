# ANSORI Site Worker (Revit family, realistic mesh release v09)

A realistic construction-site worker for the C4 exclusion-zone scenes, modelled after the supplied reference image. One family with three roles chosen with `Worker_Role`:

| Worker_Role | Role | Pose | Vest |
|---|---|---|---|
| 1 | General worker | Walking | Fluorescent yellow-green |
| 2 | Guide (유도자) | Right arm out to the side, left hand raised as a stop sign | Fluorescent yellow-green, 유도자 on the back |
| 3 | Signal person (신호수) | Both arms raised with two red light batons | Fluorescent orange, 신호수 on the back |

All wear a white hard hat, safety glasses, navy work jacket and cargo trousers, grey gloves and tan safety boots. Height: **1.736 m (5'8.3") to the top of the head in boots**, inside the requested 5'7" to 5'9".

**Insertion point:** centre of the two boot soles at ground level. **EZ parameters:** EZ_ID, EZ_Class (person), EZ_Role (from Worker_Role), EZ_AssignedTo, EZ_EyeHeight, EZ_SignalMethodEstablished, plus `Personal_Zone_Radius`.

## Folder

| Path | Contents |
|---|---|
| family/ANSORI_Site_Worker.rfa | The family (Revit 2025), release v09 |
| family/nested/ | The three role mesh families loaded into it |
| family/versions/ | v01-v04 (native-solid figure, superseded) and v05 onwards (mesh) |
| blender/ | Rigged, posable Blender 5.3 file per role (to make new poses) |
| renders/ | 8 angles per role (360°), lineup front/back/iso, close-ups, turnaround sheets |
| turntable/ | 360° turntable video per role (MP4) |
| revit_views/ | Shaded and realistic views of the family placed in a Revit project |
| docs/ | Parameter schedule (md, csv), roles and dimensions, materials, how it is built, validation report, wkm_qa.json |
| scripts/ | Full pipeline: prep_human.py, wk_*.py (Blender), wk_mesh_family.py and run_wkm.py (Revit), comp.py, gen_wkm_docs.py |
| archive_v04_native/ | The earlier native-solid renders and OBJ exports |

## Validation (in Revit)

All checks pass: in each role only that worker is visible, the sole centre is at the origin on z = 0, the height is within 1.70-1.75 m, the vest colour and batons are right, and EZ_Role and EZ_SignalMethodEstablished follow the role. The family was reopened and placed in a new project at (12, 7.5) rotated 30°, and the feet landed on that point. Details: `docs/ANSORI_Site_Worker_Validation_Report.md`.

Main limitations: mesh geometry (about 68k triangles per worker, DirectShapes in nested families), fixed pose per role, one body size, no lighter Coarse version, and reflective tapes only in renders.

Body source: MakeHuman hm08 base mesh, targets, skeleton and weights (CC0), read as data. No Hyundai text or logos.
