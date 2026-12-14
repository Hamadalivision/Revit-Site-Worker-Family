# ANSORI Site Worker (Revit family)

A detailed, realistic construction site worker for the C4 exclusion-zone scenes. One family, three roles chosen with `Worker_Role`:

| Worker_Role | Role | Vest | Helmet | Pose and equipment |
|---|---|---|---|---|
| 1 | General worker | Yellow-green, ANSORI back print | Yellow | Standing, arms relaxed |
| 2 | Guide (유도자) | Orange, 유도자 back and chest | White | Right arm raised with a red light baton, belt radio |
| 3 | Signal person (신호수) | Red, 신호수 back and chest | White | Flag raised in the right hand, left arm out, whistle, belt radio |

All roles wear a hard hat with chin straps, a hi-vis vest with reflective bands, navy work jacket and trousers, gloves and safety boots. Body: about a 50th-percentile Korean adult male, 1.736 m bare-headed, 1.817 m with the helmet.

**Insertion point:** centre of the feet at ground level. **EZ parameters:** EZ_ID, EZ_Class (person), EZ_Role (worker / guide / signal_person, from Worker_Role), EZ_AssignedTo, EZ_EyeHeight (1.61 m), EZ_SignalMethodEstablished (yes for guide and signal person), plus `Personal_Zone_Radius` for a ring on EZ_Envelope_Visual.

## Folder
| Path | Contents |
|---|---|
| family/ANSORI_Site_Worker.rfa | The family (Revit 2025), release v04 |
| family/versions/ | v01-v04 (on the device) |
| renders/ | 22 renders: lineup, each role front/back/side/iso, details, scale beside the HL960 loader |
| obj/ | OBJ export per role (on the device) |
| docs/ | Parameter schedule (md, csv), roles and dimensions, materials, architecture, validation report, wk_qa.json |
| scripts/ | wk_build.py (build + QA), run_wk.py, wk_product.py (OBJ export), bl_wk_views.py (Blender renders) |

## Validation (in Revit, release v04)
All three roles pass: feet centred at the origin on z = 0, correct vest and helmet per role, baton and flag held inside the fist, no floating parts, correct EZ values. The family was closed, reopened and placed in a new project at (12, 7.5) rotated 30 degrees; the feet measured exactly at that point. Details and limitations: `docs/ANSORI_Site_Worker_Validation_Report.md`.

Main limitations: fixed pose per role, one body size, simplified face and hands, and a round helmet dome.

To rebuild: open Revit 2025 and run `exec(open(r"<...>\05_code\partF\run_wk.py").read())` in the Revit connector.
