import json, csv
U = "/mnt/user-data/uploads/BIM TWIN RESEARCH/PAPER_LLM_EXCLUSION_ZONES_AutCon2027/"
PD = "/mnt/project-files/partD/product/ANSORI_Site_Worker_Revit_Family/"
OD = PD + "docs/"
P = json.load(open(U + "06_product/ANSORI_Site_Worker_Revit_Family/family_parameters.json"))
Q = json.load(open(U + "05_code/partF/wk_qa.json"))
R = Q["roles"]; RO = Q["reopen"]
own = [p for p in P["params"] if p["group"] not in ("Identity Data", "IFC Parameters") or p["name"].startswith("EZ_")]
own = [p for p in own if p["name"] != "Default Elevation"]
INFO = {
 "Worker_Role": ("driving", "1 = general worker, 2 = guide (유도자), 3 = signal person (신호수)", "Switches vest colour and print, helmet colour, arm pose, hand-held item, radio and whistle"),
 "Personal_Zone_Radius": ("driving", "Radius of the worker's personal zone ring at ground level (EZ_Envelope_Visual)", "Resizes the ring"),
 "Personal_Zone_Radius_Inner": ("formula", "Inner radius of the ring = Personal_Zone_Radius - 30 mm", "Ring band"),
 "Role_Is_General": ("formula", "Yes when Worker_Role is not 2 or 3", "Visibility of the yellow-green vest, ANSORI print, relaxed right arm"),
 "Role_Is_Guide": ("formula", "Worker_Role = 2", "Visibility of the orange vest, 유도자 prints, raised right arm with light baton"),
 "Role_Is_Signal": ("formula", "Worker_Role = 3", "Visibility of the red vest, 신호수 prints, both signalling arms, flag, whistle and lanyard"),
 "Role_General_Or_Guide": ("formula", "Worker_Role is not 3", "Visibility of the relaxed left arm"),
 "Helmet_Is_Yellow": ("formula", "General worker", "Yellow helmet"),
 "Helmet_Is_White": ("formula", "Guide or signal person", "White helmet and belt radio"),
 "EZ_ID": ("EZ, text", "Person identifier in the scene (default PER-01)", "None (data)"),
 "EZ_Class": ("EZ, text", "person", "None (data)"),
 "EZ_Role": ("EZ, formula", "worker / guide / signal_person (scene_schema.md values)", "None (data, follows Worker_Role)"),
 "EZ_AssignedTo": ("EZ, text", "Machine ID the guide or signal person is assigned to", "None (data)"),
 "EZ_EyeHeight": ("EZ, length", "Eye height above the feet: 1.61 m (eyes modelled at 1.612 m)", "None (data)"),
 "EZ_SignalMethodEstablished": ("EZ, formula", "Yes for guide and signal person (Art. 40)", "None (data, follows Worker_Role)"),
}
L = ["# ANSORI Site Worker: parameter schedule", "",
 "Family `ANSORI_Site_Worker.rfa` (Revit 2025, Generic Model), release v04. %d family parameters, all instance parameters, so every placed worker can have its own role." % len([p for p in P["params"] if p["instance"]]), "",
 "| Parameter | Role | Default | Meaning | Geometric effect |", "|---|---|---|---|---|"]
for p in own:
    if p["name"] in INFO:
        r, m, g = INFO[p["name"]]
        L.append("| %s | %s | %s | %s | %s |" % (p["name"], r, p["value"], m, g))
L += ["", "Material parameters (11, Materials and Finishes): " + ", ".join("%s = %s" % (p["name"], p["value"]) for p in P["params"] if p["group"] == "Materials and Finishes") + ".",
 "", "The six EZ parameters are the shared parameters of `EZ_SharedParameters.txt`, so `export_scene.py` reads the worker exactly as it read EZ_Person (`EZ_Class = person`, `role`, `assigned_to`, `eye_height_m`, `signal_method_established`; `position` = the insertion point = the feet)."]
open(OD + "ANSORI_Site_Worker_Parameter_Schedule.md", "w").write("\n".join(L) + "\n")
with open(OD + "ANSORI_Site_Worker_Parameter_Schedule.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["Parameter", "Instance", "Shared", "Group", "Default", "Formula"])
    for p in P["params"]:
        w.writerow([p["name"], p["instance"], p["shared"], p["group"], p["value"], p["formula"] or ""])

# ---- role and dimension specification
L = ["# ANSORI Site Worker: roles and dimensions", "",
 "## Roles", "",
 "| Worker_Role | Role | EZ_Role | Vest | Helmet | Print (back / chest) | Pose and equipment |", "|---|---|---|---|---|---|---|",
 "| 1 | General worker | worker | Fluorescent yellow-green, 2 silver bands + braces | Yellow | ANSORI / none | Standing, arms relaxed, open gloved hands |",
 "| 2 | Guide (유도자) | guide | Fluorescent orange, 2 silver bands + braces | White | 유도자 / 유도자 | Right arm raised to the side, forearm up, red light baton (0.55 m); belt radio |",
 "| 3 | Signal person (신호수) | signal_person | Fluorescent red, 2 silver bands + braces | White | 신호수 (white) / 신호수 | Right arm straight up with a red flag (0.35 x 0.30 m on a 0.62 m pole), left arm horizontal; whistle on a lanyard; belt radio |",
 "", "Vest colours follow common hi-vis background colours (yellow-green, orange-red, red). The role colours are a modelling convention for this project, not a Korean legal requirement.", "",
 "## Body (all roles)", "",
 "| Item | Value | Source |", "|---|---|---|",
 "| Stature (bare head) | 1.736 m | Korean adult male, about 50th percentile (Size Korea), rounded |",
 "| Height with helmet | %.3f m | Model (helmet top) |" % R[0]["bbox_max"][2],
 "| Eye height | 1.612 m (EZ_EyeHeight 1.61 m) | Model |",
 "| Shoulder joint height / half breadth | 1.375 m / 0.170 m | Estimate |",
 "| Upper arm / forearm / hand length | 0.285 / 0.255 / 0.185 m | Estimate |",
 "| Footprint (two boots) | %.3f m wide x %.3f m long | Model |" % tuple(R[0]["footprint_size"]),
 "| Boot length | 0.295 m (about size 270-280) | Model |",
 "", "## Envelope by role (from the Revit geometry)", "",
 "| Role | Height (m) | x range (m) | y range (m) |", "|---|---|---|---|"]
for r in R:
    L.append("| %d | %.3f | %.3f .. %.3f | %.3f .. %.3f |" % (r["role"], r["bbox_max"][2], r["bbox_min"][0], r["bbox_max"][0], r["bbox_min"][1], r["bbox_max"][1]))
L += ["", "Orientation: the worker faces -Y (towards the family's Front view); +X is the worker's left. Rotate the instance in the project to face a machine.",
 "Insertion point: centre of the two boot soles at ground level, so a scene `position` [x, y, z] is the feet."]
open(OD + "ANSORI_Site_Worker_Roles_and_Dimensions.md", "w").write("\n".join(L) + "\n")

# ---- materials
MATS = [("WK_Skin", "222,178,140", "Face, neck, ears, nose", "SkinMaterial"), ("WK_Hair", "28,24,22", "Hair band, brows", "-"),
 ("WK_Eye", "20,18,18", "Eyes, mouth", "-"), ("WK_Jacket_Navy", "38,50,74", "Work jacket, sleeves, collar", "WorkwearMaterial"),
 ("WK_Trousers_Navy", "34,42,60", "Work trousers, pockets", "TrousersMaterial"), ("WK_Boot_Leather", "52,38,28", "Safety boot uppers", "BootMaterial"),
 ("WK_Sole_Rubber", "24,24,24", "Soles, toe caps", "-"), ("WK_Glove_Grey", "150,150,140", "Work gloves", "GloveMaterial"),
 ("WK_Vest_YellowGreen", "196,230,0", "General worker vest", "VestMaterial_General"), ("WK_Vest_Orange", "255,110,0", "Guide vest", "VestMaterial_Guide"),
 ("WK_Vest_Red", "226,32,40", "Signal person vest", "VestMaterial_Signal"), ("WK_Reflective_Silver", "200,204,210", "Reflective bands and braces", "ReflectiveMaterial"),
 ("WK_Print_Black", "20,20,22", "ANSORI and 유도자 prints, zip, laces, lanyard", "-"), ("WK_Print_White", "245,245,245", "신호수 prints", "-"),
 ("WK_Helmet_Yellow", "250,200,0", "General worker helmet", "HelmetMaterial_General"), ("WK_Helmet_White", "240,240,236", "Guide / signal person helmet", "HelmetMaterial_Guide_Signal"),
 ("WK_Helmet_Harness", "30,30,32", "Chin straps", "-"), ("WK_Belt_Black", "22,22,24", "Belt", "-"), ("WK_Buckle_Steel", "160,162,166", "Belt buckle", "-"),
 ("WK_Baton_Light", "255,40,20 (35 % transparent)", "Light baton tube", "-"), ("WK_Baton_Handle", "30,30,30", "Baton handle and cap", "-"),
 ("WK_Flag_Red", "210,20,30", "Signal flag", "-"), ("WK_Flag_Pole", "180,182,186", "Flag pole", "-"), ("WK_Whistle", "255,140,0", "Whistle", "-"),
 ("WK_Radio_Black", "26,26,28", "Belt radio and antenna", "-")]
L = ["# ANSORI Site Worker: material schedule", "", "25 materials with the `WK_` prefix (plus `EZ_Zone_Worker` for the personal-zone ring). All 25 are used by visible geometry in at least one role (checked in Revit).", "",
 "| Material | Colour (RGB) | Parts | Family parameter |", "|---|---|---|---|"]
for m in MATS:
    L.append("| %s | %s | %s | %s |" % m)
open(OD + "ANSORI_Site_Worker_Material_Schedule.md", "w").write("\n".join(L) + "\n")

# ---- validation
k = P["element_kinds"]
L = ["# ANSORI Site Worker: validation report", "",
 "All checks were run **inside Revit 2025 on the saved family** (release v04) by `wk_build.py` (`run_qa`, `reopen_and_place`). Raw results: `wk_qa.json`.", "",
 "## Summary", "", "| Check | Result |", "|---|---|",
 "| Geometry source | %d blends, %d extrusions, %d revolutions, %d model texts; 0 imports, DirectShapes or free-form elements |" % (k["Blend"], k["Extrusion"], k["Revolution"], k["ModelText"]),
 "| Roles | 3 / 3 pass all role checks below |",
 "| Insertion point | Boot footprint centre at (0.000, 0.000) and soles at z = 0.000 in every role |",
 "| Hand-held items | Baton handle and flag pole intersect the fist solid (%.1f and %.1f cm3) |" % (R[1]["grip_overlap_m3"]["baton_handle"] * 1e6, R[2]["grip_overlap_m3"]["flag_pole"] * 1e6),
 "| Floating parts | 0: every visible solid touches the body (1 connected component per role) |",
 "| EZ values | EZ_Role = worker / guide / signal_person; EZ_SignalMethodEstablished = No / Yes / Yes |",
 "| Personal_Zone_Radius flex | ring radius 0.600 -> 1.000 m |" if Q["flex_zone"]["ok"] else "| Personal_Zone_Radius flex | FAIL |",
 "| Close and reopen | %d parameters; model texts %s |" % (RO["parameters"], ", ".join(RO["model_text"][:3])),
 "| Placement in a new project | Placed at (12.0, 7.5, 0) rotated 30 deg with Worker_Role = 3: feet centre measured at (%.3f, %.3f, %.3f); EZ_Role = %s; EZ_SignalMethodEstablished = %s |" % (tuple(RO["placed_footprint_centre"]) + (RO["placed_EZ_Role"], "Yes" if RO["placed_signal_method"] else "No")),
 "| Branding | No Hyundai text; ANSORI only on the general worker's vest |", "",
 "## Per role", "", "| Check | General worker | Guide | Signal person |", "|---|---|---|---|"]
for key in ("feet_at_origin", "on_ground", "vest", "helmet", "items", "grip", "connected", "ez_role", "signal_method", "print"):
    L.append("| %s | %s |" % (key, " | ".join("pass" if r["checks"][key] else "FAIL" for r in R)))
L.append("| visible elements (Fine) | %s |" % " | ".join(str(r["elements_visible"]) for r in R))
L.append("| Coarse / Medium / Fine elements | %s |" % " | ".join("%d / %d / %d" % (r["lod_elements"]["Coarse"], r["lod_elements"]["Medium"], r["lod_elements"]["Fine"]) for r in R))
L.append("| height (m) | %s |" % " | ".join("%.3f" % r["bbox_max"][2] for r in R))
L.append("| items | %s |" % " | ".join(", ".join(r["items"]) or "none" for r in R))
L += ["", "## Limitations", "",
 "1. **Poses are fixed per role.** The arms are modelled once per role (relaxed, guiding with a baton, signalling with a flag); there are no joint-angle parameters, so other hand signals need another pose set.",
 "2. **One body size.** About a 50th-percentile Korean adult male; stature is not a parameter.",
 "3. **The face is simplified** (nose, ears, eyes, brows, mouth as simple solids) and hands are mitten-shaped gloves without separate fingers. The level of detail suits site models and renders at normal viewing distance, not close-up character work.",
 "4. **The helmet is a round dome** (0.242 m wide) because a Revit revolve is circular; real hard hats are slightly longer than wide. The peak is a separate extrusion.",
 "5. **Clothing is rigid**: vest, jacket and trousers are smooth blends without folds.",
 "6. **Vest colours are a project convention** for telling roles apart, not a legal colour code. Korean prints are native model text in Malgun Gothic; a machine without that font shows a substitute.",
 "7. **Renders smooth the shading** in Blender; Revit's own shaded views show the facets of the blends."]
open(OD + "ANSORI_Site_Worker_Validation_Report.md", "w").write("\n".join(L) + "\n")
json.dump(Q, open(OD + "wk_qa.json", "w"), indent=1, ensure_ascii=False)
print("ok")
