# ANSORI Site Worker: validation report

All checks were run **inside Revit 2025 on the saved family** (release v04) by `wk_build.py` (`run_qa`, `reopen_and_place`). Raw results: `wk_qa.json`.

## Summary

| Check | Result |
|---|---|
| Geometry source | 143 blends, 47 extrusions, 2 revolutions, 5 model texts; 0 imports, DirectShapes or free-form elements |
| Roles | 3 / 3 pass all role checks below |
| Insertion point | Boot footprint centre at (0.000, 0.000) and soles at z = 0.000 in every role |
| Hand-held items | Baton handle and flag pole intersect the fist solid (52.0 and 14.1 cm3) |
| Floating parts | 0: every visible solid touches the body (1 connected component per role) |
| EZ values | EZ_Role = worker / guide / signal_person; EZ_SignalMethodEstablished = No / Yes / Yes |
| Personal_Zone_Radius flex | ring radius 0.600 -> 1.000 m |
| Close and reopen | 38 parameters; model texts ANSORI, 유도자, 신호수 |
| Placement in a new project | Placed at (12.0, 7.5, 0) rotated 30 deg with Worker_Role = 3: feet centre measured at (12.000, 7.500, 0.000); EZ_Role = signal_person; EZ_SignalMethodEstablished = Yes |
| Branding | No Hyundai text; ANSORI only on the general worker's vest |

## Per role

| Check | General worker | Guide | Signal person |
|---|---|---|---|
| feet_at_origin | pass | pass | pass |
| on_ground | pass | pass | pass |
| vest | pass | pass | pass |
| helmet | pass | pass | pass |
| items | pass | pass | pass |
| grip | pass | pass | pass |
| connected | pass | pass | pass |
| ez_role | pass | pass | pass |
| signal_method | pass | pass | pass |
| print | pass | pass | pass |
| visible elements (Fine) | 119 | 123 | 125 |
| Coarse / Medium / Fine elements | 81 / 99 / 119 | 82 / 101 / 123 | 82 / 101 / 125 |
| height (m) | 1.817 | 2.173 | 2.485 |
| items | none | baton, radio | flag, lanyard, radio, whistle |

## Limitations

1. **Poses are fixed per role.** The arms are modelled once per role (relaxed, guiding with a baton, signalling with a flag); there are no joint-angle parameters, so other hand signals need another pose set.
2. **One body size.** About a 50th-percentile Korean adult male; stature is not a parameter.
3. **The face is simplified** (nose, ears, eyes, brows, mouth as simple solids) and gloved hands are a palm with a thumb (open) or a closed fist (holding an item), without separate fingers. The level of detail suits site models and renders at normal viewing distance, not close-up character work.
4. **The helmet is a round dome** (0.242 m wide) because a Revit revolve is circular; real hard hats are slightly longer than wide. The peak is a separate extrusion.
5. **Clothing is rigid**: vest, jacket and trousers are smooth blends without folds.
6. **Vest colours are a project convention** for telling roles apart, not a legal colour code. Korean prints are native model text in Malgun Gothic; a machine without that font shows a substitute.
7. **Renders smooth the shading** in Blender; Revit's own shaded views show the facets of the blends.
