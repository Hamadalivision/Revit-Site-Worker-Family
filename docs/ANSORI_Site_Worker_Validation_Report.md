# ANSORI Site Worker: validation report (v09)

All checks ran **inside Revit 2025** on the family geometry by `wk_mesh_family.py` (`run_qa`, `reopen_and_place`). Raw results: `wkm_qa.json`.

| Check | General worker | Guide | Signal person |
|---|---|---|---|
| Only this role's worker visible | pass | pass | pass |
| Sole centre at the origin (within 3 cm) and on z = 0 | pass | pass | pass |
| Lowest point on z = 0 | pass | pass | pass |
| Height 1.70-1.75 m (5'7"-5'9") | pass | pass | pass |
| Correct vest colour | pass | pass | pass |
| Batons only for the signal person | pass | pass | pass |
| EZ_Role value | pass | pass | pass |
| EZ_SignalMethodEstablished value | pass | pass | pass |
| Feet centre (m) | 0.000, -0.000 | -0.000, -0.000 | -0.000, -0.000 |
| Top of head in boots | 1.739 m (5'8.5") | 1.736 m (5'8.3") | 1.735 m (5'8.3") |
| Triangles | 67425 | 67597 | 68633 |

| Family-level check | Result |
|---|---|
| Personal_Zone_Radius flex | ring 0.60 m -> 1.00 m: pass |
| Close and reopen | 24 parameters |
| Placed in a new project at (12, 7.5), rotated 30 deg | role 1: feet 12.003, 7.500, EZ_Role worker; role 2: feet 12.008, 7.499, EZ_Role guide; role 3: feet 12.007, 7.499, EZ_Role signal_person |
| Tiny triangles dropped (edges under 0.9 mm) | 2 |
| File size | 13.0 MB |
| Branding | No Hyundai text or logos |

## Limitations

1. **Geometry is mesh, not native solids.** Each worker is about 68k triangles in DirectShapes inside a nested family. It shows in shaded and realistic views and in renders, but it cannot be edited with Revit form tools, and the faces show their facets in Revit (the renders are smoothed).
2. **Poses are fixed per role**, as in the reference image. There are no joint-angle parameters; another hand signal needs another export from the Blender files (`blender/ANSORI_Site_Worker_roleN.blend`, rigged and posable).
3. **One body size**, about 1.735 m in boots. Stature is not a parameter.
4. **No Coarse/Medium simplification**: the same mesh shows at every detail level.
5. **Reflective tapes, zip line and skin detail are render-only shader effects**; in Revit the vest shows its base colour.
6. **Hands, face and clothes are realistic in shape but not photographic**: there are no image textures, hair is short and helmet-covered, and cloth has no wrinkles.
7. **The walking worker's insertion point** is the centre of both soles, which lies between the front and back foot.
8. **The back prints** use Malgun Gothic Bold from Windows, converted to mesh.
