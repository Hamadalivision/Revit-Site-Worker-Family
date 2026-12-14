# ANSORI Site Worker: how the family is built

## Pipeline

1. **Body**: `prep_human.py` reads the CC0 MakeHuman hm08 base mesh, macro targets, game_engine skeleton and skin weights from the MPFB 2.0.18 data folder and computes the shaped adult male. No MPFB add-on code is run in the pipeline; only its CC0 data files are read.
2. **Worker**: `wk_dev.py` (Blender 5.3, factory settings) builds the body and skeleton, fits the clothes as offset layers of the body (so they follow every pose), adds the hard hat, glasses, boots, batons and back print, poses the role, and puts the centre of the boot soles on the origin.
3. **Revit export**: each part is decimated to a budget (about 67-70k triangles per worker), welded at 1.2 mm and written per material.
4. **Family**: `wk_mesh_family.py` (Revit 2025) makes one nested Generic Model family per role (`nested/ANSORI_Site_Worker_RoleN_Mesh.rfa`) with one DirectShape per part, loads the three into `ANSORI_Site_Worker.rfa`, places them at the origin and ties each instance's Visible parameter to Role_Is_General / Role_Is_Guide / Role_Is_Signal. A DirectShape's own Visible parameter cannot be associated with a family parameter, which is why the meshes sit in nested families.
5. **QA and renders**: the same run checks every role in Revit and reopens and places the saved family; `wk_dev.py` renders the stills, lineup and turntable in Cycles on the GPU.

## Nested families

| Role | DirectShapes | Triangles |
|---|---|---|
| 1 | 17 | 67425 |
| 2 | 18 | 67597 |
| 3 | 24 | 68633 |

One DirectShape per part and material (a DirectShape mesh carries one material). Parts per worker: body (head, neck, eyes), hair, brows, jacket, trousers, cargo pockets, vest, gloves, boots, helmet, helmet harness, glasses (lens and two temples); plus the back print for roles 2 and 3 and two batons (handle, light, tip) for role 3.

## Use in the C4 scene

- Insertion point = feet, so a scene `position` is the feet; `EZ_EyeHeight` is measured from there.
- `EZ_Role` and `EZ_SignalMethodEstablished` follow `Worker_Role`; set `EZ_ID` and `EZ_AssignedTo` per instance.
- `Personal_Zone_Radius` draws a ground ring on `EZ_Envelope_Visual` (hide it with that subcategory).
- Rotate the instance to face the machine; the worker faces -Y in the family.
