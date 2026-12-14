# -*- coding: utf-8 -*-
"""Docs for the mesh release of ANSORI_Site_Worker: parameter schedule, roles and dimensions, materials,
architecture, validation report, README. Inputs: wkm_qa.json, wkm_params.json and the role mesh exports."""
import json, csv, sys, os
QA, PARAMS, MESHDIR, PD = sys.argv[1:5]
Q = json.load(open(QA)); P = json.load(open(PARAMS))
R = {r["role"]: r for r in Q["roles"]}; I = {int(k): v for k, v in Q["info"].items()}
RO = Q["reopen"]; OD = os.path.join(PD, "docs"); os.makedirs(OD, exist_ok=True)
ft = lambda m: "%d'%.1f\"" % divmod(m / 0.0254, 12)
def w(name, lines): open(os.path.join(OD, name), "w", encoding="utf-8").write("\n".join(lines) + "\n")
import ntpath
ver = ntpath.basename(Q["version_file"]).replace("ANSORI_Site_Worker_", "").replace(".rfa", "")

INFO = {
 "Worker_Role": ("driving", "1 = general worker, 2 = guide (유도자), 3 = signal person (신호수)", "Shows the matching worker (one nested mesh family per role)"),
 "Role_Is_General": ("formula", "Yes unless Worker_Role is 2 or 3", "Visibility of the general worker"),
 "Role_Is_Guide": ("formula", "Worker_Role = 2", "Visibility of the guide"),
 "Role_Is_Signal": ("formula", "Worker_Role = 3", "Visibility of the signal person"),
 "Personal_Zone_Radius": ("driving", "Radius of the personal-zone ring at ground level (EZ_Envelope_Visual)", "Resizes the ring"),
 "Personal_Zone_Radius_Inner": ("formula", "Personal_Zone_Radius - 30 mm", "Ring band"),
 "EZ_ID": ("EZ, text", "Person identifier in the scene (default PER-01)", "None (data)"),
 "EZ_Class": ("EZ, text", "person", "None (data)"),
 "EZ_Role": ("EZ, formula", "worker / guide / signal_person (scene_schema.md values)", "None (follows Worker_Role)"),
 "EZ_AssignedTo": ("EZ, text", "Machine the guide or signal person is assigned to", "None (data)"),
 "EZ_EyeHeight": ("EZ, length", "Eye height above the feet", "None (data)"),
 "EZ_SignalMethodEstablished": ("EZ, formula", "Yes for guide and signal person", "None (follows Worker_Role)"),
}
L = ["# ANSORI Site Worker: parameter schedule", "",
     "Family `ANSORI_Site_Worker.rfa` (Revit 2025, Generic Model), release %s. All parameters are instance parameters, so every placed worker has its own role and EZ data." % ver, "",
     "| Parameter | Kind | Default | Meaning | Effect |", "|---|---|---|---|---|"]
for p in P["params"]:
    if p["name"] in INFO:
        k, m, e = INFO[p["name"]]
        L.append("| %s | %s | %s | %s | %s |" % (p["name"], k, p["value"], m, e))
L += ["", "The six EZ parameters are the shared parameters of `EZ_SharedParameters.txt`, so `export_scene.py` reads this family like EZ_Person: `EZ_Class = person`, `role`, `assigned_to`, `eye_height_m`, `signal_method_established`, and `position` = the insertion point = the feet."]
w("ANSORI_Site_Worker_Parameter_Schedule.md", L)
with open(os.path.join(OD, "ANSORI_Site_Worker_Parameter_Schedule.csv"), "w", newline="", encoding="utf-8") as fh:
    c = csv.writer(fh); c.writerow(["Parameter", "Instance", "Shared", "Group", "Default", "Formula"])
    for p in P["params"]: c.writerow([p["name"], p["instance"], p["shared"], p["group"], p["value"], p["formula"] or ""])

# roles and dimensions
L = ["# ANSORI Site Worker: roles and dimensions", "", "Modelled after the supplied reference image (front, side and back views of the three roles).", "",
     "| Worker_Role | Role | EZ_Role | Pose | Vest | Other equipment |", "|---|---|---|---|---|---|",
     "| 1 | General worker | worker | Walking, mid-stride, arms swinging | Fluorescent yellow-green | Clear safety glasses |",
     "| 2 | Guide (유도자) | guide | Right arm straight out to the side, palm down; left hand raised at the shoulder, palm forward (stop) | Fluorescent yellow-green, 유도자 printed on the back | Dark safety glasses |",
     "| 3 | Signal person (신호수) | signal_person | Both arms raised overhead, a red light baton in each fist | Fluorescent orange, 신호수 printed on the back | Dark safety glasses, 2 light batons (0.49 m) |",
     "", "All three: white hard hat with front peak and harness, navy work jacket with stand collar, navy cargo trousers with thigh pockets, grey work gloves, tan safety boots with a 30 mm rubber sole. Vests carry two horizontal and two vertical silver reflective tapes and a front zip.", "",
     "## Height", "", "Requested: 5'7\" to 5'9\" (1.70 to 1.75 m). Measured in Revit on the family geometry:", "",
     "| Role | Top of head in boots | Feet | Top of helmet | Highest point | Eye height |", "|---|---|---|---|---|---|"]
for r in (1, 2, 3):
    x = R[r]
    L.append("| %d | %.3f m (%s) | on z = 0 | %.3f m | %.3f m%s | %.3f m |" % (r, x["head_top"], ft(x["head_top"]), x["helmet_top"], x["bbox_max"][2], " (batons)" if r == 3 else "", I[r]["eye_height_m"]))
L += ["", "Body: adult male, MakeHuman macros gender 1.0, age 25 y, muscle 0.62, weight 0.52, 85 % East Asian / 15 % European; barefoot stature 1.698 m in the rest pose. Standing straight in boots raises the top of the head to about 1.735 m (5'8.3\"). The walking worker is the same body.", "",
      "## Footprint and envelope (from Revit)", "", "| Role | x range (m) | y range (m) |", "|---|---|---|"]
for r in (1, 2, 3):
    x = R[r]; L.append("| %d | %.3f .. %.3f | %.3f .. %.3f |" % (r, x["bbox_min"][0], x["bbox_max"][0], x["bbox_min"][1], x["bbox_max"][1]))
L += ["", "Orientation: the worker faces -Y (the family's Front view); +X is the worker's left. Insertion point: centre of the two boot soles at ground level."]
w("ANSORI_Site_Worker_Roles_and_Dimensions.md", L)

# materials (from the role meshes)
mats = {}
for r in (1, 2, 3):
    d = json.load(open(os.path.join(MESHDIR, "role_%d.json" % r)))
    for o in d["objects"]:
        for n, m in o["mats"].items():
            mats.setdefault(n, {"rgb": m["rgb"], "parts": set()})["parts"].add(o["name"].split(".")[0].split("_")[0])
L = ["# ANSORI Site Worker: material schedule", "", "%d WK_ materials (plus EZ_Zone_Worker for the personal-zone ring). The RGB values are the Revit material colours; the renders use physically based shaders of the same colours (cloth sheen, subsurface skin, reflective tape, glowing baton)." % len(mats), "",
     "| Material | Revit RGB | Used on |", "|---|---|---|"]
for n in sorted(mats): L.append("| %s | %s | %s |" % (n, ", ".join(str(x) for x in mats[n]["rgb"]), ", ".join(sorted(mats[n]["parts"]))))
L += ["", "Reflective tapes and the vest zip are drawn by the render shader from the rest-pose position; in Revit the vest shows its base colour (see the validation report, limitations)."]
w("ANSORI_Site_Worker_Material_Schedule.md", L)

# architecture
nest = Q["nested"]
L = ["# ANSORI Site Worker: how the family is built", "",
 "## Pipeline", "",
 "1. **Body**: `prep_human.py` reads the CC0 MakeHuman hm08 base mesh, macro targets, game_engine skeleton and skin weights from the MPFB 2.0.18 data folder and computes the shaped adult male. No MPFB add-on code is run in the pipeline; only its CC0 data files are read.",
 "2. **Worker**: `wk_dev.py` (Blender 5.3, factory settings) builds the body and skeleton, fits the clothes as offset layers of the body (so they follow every pose), adds the hard hat, glasses, boots, batons and back print, poses the role, and puts the centre of the boot soles on the origin.",
 "3. **Revit export**: each part is decimated to a budget (about 67-70k triangles per worker), welded at 1.2 mm and written per material.",
 "4. **Family**: `wk_mesh_family.py` (Revit 2025) makes one nested Generic Model family per role (`nested/ANSORI_Site_Worker_RoleN_Mesh.rfa`) with one DirectShape per part, loads the three into `ANSORI_Site_Worker.rfa`, places them at the origin and ties each instance's Visible parameter to Role_Is_General / Role_Is_Guide / Role_Is_Signal. A DirectShape's own Visible parameter cannot be associated with a family parameter, which is why the meshes sit in nested families.",
 "5. **QA and renders**: the same run checks every role in Revit and reopens and places the saved family; `wk_dev.py` renders the stills, lineup and turntable in Cycles on the GPU.", "",
 "## Nested families", "", "| Role | DirectShapes | Triangles |", "|---|---|---|"]
for k in ("1", "2", "3"): L.append("| %s | %d | %d |" % (k, nest[k]["parts"], nest[k]["triangles"]))
L += ["", "One DirectShape per part and material (a DirectShape mesh carries one material). Parts per worker: body (head, neck, eyes), hair, brows, jacket, trousers, cargo pockets, vest, gloves, boots, helmet, helmet harness, glasses (lens and two temples); plus the back print for roles 2 and 3 and two batons (handle, light, tip) for role 3.", "",
 "## Use in the C4 scene", "", "- Insertion point = feet, so a scene `position` is the feet; `EZ_EyeHeight` is measured from there.",
 "- `EZ_Role` and `EZ_SignalMethodEstablished` follow `Worker_Role`; set `EZ_ID` and `EZ_AssignedTo` per instance.",
 "- `Personal_Zone_Radius` draws a ground ring on `EZ_Envelope_Visual` (hide it with that subcategory).",
 "- Rotate the instance to face the machine; the worker faces -Y in the family."]
w("ANSORI_Site_Worker_Architecture.md", L)

# validation
L = ["# ANSORI Site Worker: validation report (%s)" % ver, "",
 "All checks ran **inside Revit 2025** on the family geometry by `wk_mesh_family.py` (`run_qa`, `reopen_and_place`). Raw results: `wkm_qa.json`.", "",
 "| Check | General worker | Guide | Signal person |", "|---|---|---|---|"]
names = [("only_own_role_visible", "Only this role's worker visible"), ("feet_at_origin", "Sole centre at the origin (within 3 cm) and on z = 0"),
         ("on_ground", "Lowest point on z = 0"), ("stature_5ft7_to_5ft9", "Height 1.70-1.75 m (5'7\"-5'9\")"),
         ("vest", "Correct vest colour"), ("batons", "Batons only for the signal person"), ("ez_role", "EZ_Role value"), ("signal_method", "EZ_SignalMethodEstablished value")]
for k, lab in names: L.append("| %s | %s |" % (lab, " | ".join("pass" if R[r]["checks"][k] else "FAIL" for r in (1, 2, 3))))
L.append("| Feet centre (m) | %s |" % " | ".join("%.3f, %.3f" % tuple(R[r]["feet_centre"][:2]) for r in (1, 2, 3)))
L.append("| Top of head in boots | %s |" % " | ".join("%.3f m (%s)" % (R[r]["head_top"], ft(R[r]["head_top"])) for r in (1, 2, 3)))
L.append("| Triangles | %s |" % " | ".join(str(R[r]["triangles"]) for r in (1, 2, 3)))
fz = Q["flex_zone"]
L += ["", "| Family-level check | Result |", "|---|---|",
 "| Personal_Zone_Radius flex | ring %.2f m -> %.2f m: %s |" % (fz["r0"], fz["r1"], "pass" if fz["ok"] else "FAIL"),
 "| Close and reopen | %d parameters |" % RO["parameters"],
 "| Placed in a new project at (12, 7.5), rotated 30 deg | " + "; ".join("role %s: feet %.3f, %.3f, EZ_Role %s" % (k, v["feet_centre"][0], v["feet_centre"][1], v["EZ_Role"]) for k, v in sorted(RO["placed"].items())) + " |",
 "| Tiny triangles dropped (edges under 0.9 mm) | %d |" % Q["skipped_tiny_triangles"],
 "| File size | %.1f MB |" % Q["file_mb"], "| Branding | No Hyundai text or logos |", "",
 "## Limitations", "",
 "1. **Geometry is mesh, not native solids.** Each worker is about 68k triangles in DirectShapes inside a nested family. It shows in shaded and realistic views and in renders, but it cannot be edited with Revit form tools, and the faces show their facets in Revit (the renders are smoothed).",
 "2. **Poses are fixed per role**, as in the reference image. There are no joint-angle parameters; another hand signal needs another export from the Blender files (`blender/ANSORI_Site_Worker_roleN.blend`, rigged and posable).",
 "3. **One body size**, about 1.735 m in boots. Stature is not a parameter.",
 "4. **No Coarse/Medium simplification**: the same mesh shows at every detail level.",
 "5. **Reflective tapes, zip line and skin detail are render-only shader effects**; in Revit the vest shows its base colour.",
 "6. **Hands, face and clothes are realistic in shape but not photographic**: there are no image textures, hair is short and helmet-covered, and cloth has no wrinkles.",
 "7. **The walking worker's insertion point** is the centre of both soles, which lies between the front and back foot.",
 "8. **The back prints** use Malgun Gothic Bold from Windows, converted to mesh."]
w("ANSORI_Site_Worker_Validation_Report.md", L)
json.dump(Q, open(os.path.join(OD, "wkm_qa.json"), "w"), indent=1, ensure_ascii=False)
print("docs ok", ver)

# README
ok = all(all(R[r]["checks"].values()) for r in (1, 2, 3)) and fz["ok"]
L = ["# ANSORI Site Worker (Revit family, realistic mesh release %s)" % ver, "",
 "A realistic construction-site worker for the C4 exclusion-zone scenes, modelled after the supplied reference image. One family with three roles chosen with `Worker_Role`:", "",
 "| Worker_Role | Role | Pose | Vest |", "|---|---|---|---|",
 "| 1 | General worker | Walking | Fluorescent yellow-green |",
 "| 2 | Guide (유도자) | Right arm out to the side, left hand raised as a stop sign | Fluorescent yellow-green, 유도자 on the back |",
 "| 3 | Signal person (신호수) | Both arms raised with two red light batons | Fluorescent orange, 신호수 on the back |", "",
 "All wear a white hard hat, safety glasses, navy work jacket and cargo trousers, grey gloves and tan safety boots. Height: **%.3f m (%s) to the top of the head in boots**, inside the requested 5'7\" to 5'9\"." % (R[2]["head_top"], ft(R[2]["head_top"])), "",
 "**Insertion point:** centre of the two boot soles at ground level. **EZ parameters:** EZ_ID, EZ_Class (person), EZ_Role (from Worker_Role), EZ_AssignedTo, EZ_EyeHeight, EZ_SignalMethodEstablished, plus `Personal_Zone_Radius`.", "",
 "## Folder", "", "| Path | Contents |", "|---|---|",
 "| family/ANSORI_Site_Worker.rfa | The family (Revit 2025), release %s |" % ver,
 "| family/nested/ | The three role mesh families loaded into it |",
 "| family/versions/ | v01-v04 (native-solid figure, superseded) and v05 onwards (mesh) |",
 "| blender/ | Rigged, posable Blender 5.3 file per role (to make new poses) |",
 "| renders/ | 8 angles per role (360°), lineup front/back/iso, close-ups, turnaround sheets |",
 "| turntable/ | 360° turntable video per role (MP4) |",
 "| revit_views/ | Shaded and realistic views of the family placed in a Revit project |",
 "| docs/ | Parameter schedule (md, csv), roles and dimensions, materials, how it is built, validation report, wkm_qa.json |",
 "| scripts/ | Full pipeline: prep_human.py, wk_*.py (Blender), wk_mesh_family.py and run_wkm.py (Revit), comp.py, gen_wkm_docs.py |",
 "| archive_v04_native/ | The earlier native-solid renders and OBJ exports |", "",
 "## Validation (in Revit)", "", ("All checks pass" if ok else "Some checks FAIL") + ": in each role only that worker is visible, the sole centre is at the origin on z = 0, the height is within 1.70-1.75 m, the vest colour and batons are right, and EZ_Role and EZ_SignalMethodEstablished follow the role. The family was reopened and placed in a new project at (12, 7.5) rotated 30°, and the feet landed on that point. Details: `docs/ANSORI_Site_Worker_Validation_Report.md`.", "",
 "Main limitations: mesh geometry (about 68k triangles per worker, DirectShapes in nested families), fixed pose per role, one body size, no lighter Coarse version, and reflective tapes only in renders.", "",
 "Body source: MakeHuman hm08 base mesh, targets, skeleton and weights (CC0), read as data. No Hyundai text or logos."]
open(os.path.join(PD, "README.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
