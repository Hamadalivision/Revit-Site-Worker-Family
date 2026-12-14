# -*- coding: utf-8 -*-
"""ANSORI site worker, mesh release (v05+): Revit 2025 family ANSORI_Site_Worker.rfa built from the posed,
clothed MakeHuman workers exported by wk_dev.py (one DirectShape per garment / item and role).

Worker_Role (1 general worker, 2 guide, 3 signal person) switches the visible set through yes/no formulas.
Frame: insertion point = centre of the two boot soles at ground level; the worker faces -Y (+X = worker's left).
Run inside Revit 2025 with run_wkm.py.
"""
import os, json, math
from Autodesk.Revit import DB
from System.Collections.Generic import List

ROOT = r"D:\BIM TWIN RESEARCH\PAPER_LLM_EXCLUSION_ZONES_AutCon2027"
_V2 = os.path.join(ROOT, r"05_code\partC\build_ez_families_v2.py")
exec(compile(open(_V2).read(), _V2, "exec"), globals())
G = os.path.join(ROOT, r"05_code\partG")
NAME = "ANSORI_Site_Worker"
OUTF = os.path.join(ROOT, r"04_scenes\revit\families")
FT = 0.3048
ROLEP = {1: "Role_Is_General", 2: "Role_Is_Guide", 3: "Role_Is_Signal"}
TRANSP = {"WK_Lens_Clear": 75, "WK_Baton_Light": 25}
SHINY = ("WK_Helmet_White", "WK_Lens_Dark", "WK_Baton_Light", "WK_Lens_Clear")
LOGQ = []

def q(*a):
    LOGQ.append(" ".join(str(x) for x in a))

def P(v):
    return DB.XYZ(v[0] / FT, v[1] / FT, v[2] / FT)

class MeshWorker(object):
    def __init__(self):
        self.f = Fam(NAME)
        self.meshes = dict((r, json.load(open(os.path.join(G, "mesh", "role_%d.json" % r)))) for r in (1, 2, 3))
        self.info = dict((r, json.load(open(os.path.join(G, "mesh", "role_%d_info.json" % r)))) for r in (1, 2, 3))
        self.items = []      # (role, name, element, triangles)
        self.skipped = 0

    def materials(self, doc, mats):
        for r, d in self.meshes.items():
            for o in d["objects"]:
                for n, m in o["mats"].items():
                    if n in mats: continue
                    mid = DB.Material.Create(doc, n); mm = doc.GetElement(mid)
                    c = DB.Color(*[int(x) for x in m["rgb"]])
                    mm.Color = c; mm.SurfaceForegroundPatternColor = c
                    mm.Transparency = TRANSP.get(n, 0)
                    if n in SHINY: mm.Shininess, mm.Smoothness = 90, 75
                    self.appearance(doc, mm, c)
                    mats[n] = mid

    def appearance(self, doc, mm, c):
        """Give the material a Generic appearance asset of the same colour, so Realistic views and renders show it."""
        try:
            if not hasattr(self, "_base_asset"):
                lib = __revit__.Application.GetAssets(DB.Visual.AssetType.Appearance)
                self._base_asset = [a for a in lib if a.Name.lower().startswith("generic")][0]
            aae = DB.AppearanceAssetElement.Create(doc, mm.Name + "_Appearance", self._base_asset)
            with DB.Visual.AppearanceAssetEditScope(doc) as sc:
                ed = sc.Start(aae.Id)
                pr = ed.FindByName("generic_diffuse")
                pr.SetValueAsColor(c)
                g = ed.FindByName("generic_glossiness")
                if g is not None: g.Value = 0.6 if mm.Name in SHINY else 0.15
                sc.Commit(True)
            mm.AppearanceAssetId = aae.Id
            self.appearance_ok = getattr(self, "appearance_ok", 0) + 1
        except Exception as ex:
            self.appearance_err = str(ex)[:200]

    def params(self, defs):
        f = self.f; fm = f.fm
        p = fm.AddParameter("Worker_Role", DB.GroupTypeId.Constraints, DB.SpecTypeId.Int.Integer, True)
        fm.Set(p, 1); f.doc.Regenerate()
        yn = DB.SpecTypeId.Boolean.YesNo
        for nm, fo in (("Role_Is_Guide", "Worker_Role = 2"), ("Role_Is_Signal", "Worker_Role = 3"),
                       ("Role_Is_General", "not(or(Worker_Role = 2, Worker_Role = 3))")):
            qq = fm.AddParameter(nm, DB.GroupTypeId.Visibility, yn, True); fm.SetFormula(qq, fo)
        f.own("Personal_Zone_Radius", value=0.60, group=DB.GroupTypeId.Constraints)
        f.shared(defs, ["EZ_ID", "EZ_Class", "EZ_Role", "EZ_AssignedTo"], DB.GroupTypeId.IdentityData)
        f.shared(defs, ["EZ_EyeHeight", "EZ_SignalMethodEstablished"], DB.GroupTypeId.Data)
        f.set("EZ_Class", "person"); f.set("EZ_ID", "PER-01")
        f.set("EZ_EyeHeight", round(self.info[2]["eye_height_m"], 2))
        fm.SetFormula(fm.get_Parameter("EZ_Role"), 'if(Worker_Role = 2, "guide", if(Worker_Role = 3, "signal_person", "worker"))')
        fm.SetFormula(fm.get_Parameter("EZ_SignalMethodEstablished"), "or(Worker_Role = 2, Worker_Role = 3)")
        f.doc.Regenerate()

    def shape(self, doc, mats, role, o):
        b = DB.TessellatedShapeBuilder()
        b.OpenConnectedFaceSet(False)
        V = [P(v) for v in o["verts"]]
        n = 0
        tol = 0.0009 / FT
        for mname, idx in o["groups"].items():
            mid = mats.get(mname, DB.ElementId.InvalidElementId)
            for k in range(0, len(idx), 3):
                a, bb, c = V[idx[k]], V[idx[k + 1]], V[idx[k + 2]]
                if a.DistanceTo(bb) < tol or bb.DistanceTo(c) < tol or c.DistanceTo(a) < tol:
                    self.skipped += 1; continue
                b.AddFace(DB.TessellatedFace(List[DB.XYZ]([a, bb, c]), mid)); n += 1
        b.CloseConnectedFaceSet()
        b.Target = DB.TessellatedShapeBuilderTarget.Mesh
        b.Fallback = DB.TessellatedShapeBuilderFallback.Salvage
        b.Build()
        res = b.GetBuildResult()
        ds = DB.DirectShape.CreateElement(doc, DB.ElementId(DB.BuiltInCategory.OST_GenericModel))
        ds.ApplicationId = "ANSORI_Site_Worker"; ds.ApplicationDataId = "role%d_%s" % (role, o["name"])
        ds.SetShape(res.GetGeometricalObjects())
        ds.Name = "R%d_%s" % (role, o["name"])
        return n

    def nested(self, role):
        """One nested Generic Model family per role holding that worker's meshes (one DirectShape per part)."""
        nd = app.NewFamilyDocument(TPL)
        t = DB.Transaction(nd, "role %d" % role); t.Start()
        if nd.FamilyManager.CurrentType is None: nd.FamilyManager.NewType("Role%d" % role)
        mats = {}
        self.materials(nd, mats)
        tri = 0; parts = 0
        for o in self.meshes[role]["objects"]:
            # one DirectShape per part and material: a DirectShape mesh carries a single material
            for mname, idx in o["groups"].items():
                sub = {"name": "%s_%s" % (o["name"], mname.replace("WK_", "")), "verts": o["verts"], "groups": {mname: idx}}
                tri += self.shape(nd, mats, role, sub); parts += 1
        t.Commit()
        nf = os.path.join(OUTF, "nested"); 
        if not os.path.isdir(nf): os.makedirs(nf)
        path = os.path.join(nf, "%s_Role%d_Mesh.rfa" % (NAME, role))
        so = DB.SaveAsOptions(); so.OverwriteExistingFile = True; so.MaximumBackups = 1
        nd.SaveAs(path, so)
        self.nested_info[role] = {"file": path, "parts": parts, "triangles": tri}
        return nd

    def build(self, defs):
        f = self.f
        self.materials(f.doc, f.mats)
        self.params(defs)
        self.nested_info = {}
        for r in (1, 2, 3):
            nd = self.nested(r)
            f.doc.Regenerate(); f.t.Commit()          # LoadFamily needs the host outside a transaction
            fam = nd.LoadFamily(f.doc, _LoadOpts())
            nd.Close(False)
            f.t = DB.Transaction(f.doc, "place role %d" % r); f.t.Start()
            sym = f.doc.GetElement(list(fam.GetFamilySymbolIds())[0])
            if not sym.IsActive: sym.Activate(); f.doc.Regenerate()
            inst = f.fc.NewFamilyInstance(DB.XYZ.Zero, sym, DB.Structure.StructuralType.NonStructural)
            vp = inst.get_Parameter(DB.BuiltInParameter.IS_VISIBLE_PARAM)
            f.fm.AssociateElementParameterToFamilyParameter(vp, f.fm.get_Parameter(ROLEP[r]))
            self.items.append((r, "Role%d_Mesh" % r, inst, self.nested_info[r]["triangles"]))
        f.ring("personal_zone", "Personal_Zone_Radius", 0.03, "EZ_Zone_Worker", z1=0.02)
        f.doc.Regenerate()
        return self

# ------------------------------------------------------------------ QA
def _meshes(geo, tr=None):
    out = []
    for g in geo:
        if isinstance(g, DB.Mesh): out.append(g)
        elif isinstance(g, DB.GeometryInstance): out += _meshes(g.GetInstanceGeometry())
        elif isinstance(g, DB.Solid) and g.Volume > 0: pass
    return out

def _geo(e):
    o = DB.Options(); o.DetailLevel = DB.ViewDetailLevel.Fine
    return e.get_Geometry(o)

def _ext(meshes, doc, mat=None):
    mn = [1e9] * 3; mx = [-1e9] * 3; n = 0
    for m in meshes:
        if mat is not None:
            me = doc.GetElement(m.MaterialElementId)
            if me is None or me.Name != mat: continue
        for i in range(m.Vertices.Count):
            p = m.Vertices[i]
            for k, v in enumerate((p.X, p.Y, p.Z)):
                mn[k] = min(mn[k], v * FT); mx[k] = max(mx[k], v * FT)
        n += m.NumTriangles
    return mn, mx, n

def role_state(w, role):
    f = w.f; fm = f.fm
    fm.Set(fm.get_Parameter("Worker_Role"), role); f.doc.Regenerate()
    res = {"role": role}
    vis = [(r, nm, e, n) for (r, nm, e, n) in w.items if e.get_Parameter(DB.BuiltInParameter.IS_VISIBLE_PARAM).AsInteger() == 1]
    res["visible_elements"] = len(vis)
    res["visible_roles"] = sorted(set(r for r, _, _, _ in vis))
    meshes = []
    for (r, nm, e, n) in vis: meshes += _meshes(_geo(e))
    mn, mx, nt = _ext(meshes, f.doc)
    res["triangles"] = nt; res["bbox_min"] = [round(x, 4) for x in mn]; res["bbox_max"] = [round(x, 4) for x in mx]
    smn, smx, _ = _ext(meshes, f.doc, "WK_Sole_Rubber")
    res["feet_centre"] = [round((smn[0] + smx[0]) / 2, 4), round((smn[1] + smx[1]) / 2, 4), round(smn[2], 4)]
    res["head_top"] = round(_ext(meshes, f.doc, "WK_Skin")[1][2], 4)
    res["helmet_top"] = round(_ext(meshes, f.doc, "WK_Helmet_White")[1][2], 4)
    vest = "WK_Vest_Orange" if role == 3 else "WK_Vest_YellowGreen"
    res["vest_material"] = vest if _ext(meshes, f.doc, vest)[2] > 0 else None
    res["baton_triangles"] = _ext(meshes, f.doc, "WK_Baton_Light")[2]
    res["EZ_Role"] = fm.CurrentType.AsString(fm.get_Parameter("EZ_Role"))
    res["EZ_SignalMethodEstablished"] = fm.CurrentType.AsInteger(fm.get_Parameter("EZ_SignalMethodEstablished"))
    c = res["checks"] = {}
    c["only_own_role_visible"] = res["visible_roles"] == [role]
    c["feet_at_origin"] = smn[0] < 1e8 and abs(res["feet_centre"][0]) < 0.03 and abs(res["feet_centre"][1]) < 0.03 and abs(res["feet_centre"][2]) < 0.003
    c["on_ground"] = abs(res["bbox_min"][2]) < 0.002
    c["stature_5ft7_to_5ft9"] = 1.70 <= res["head_top"] <= 1.753
    c["vest"] = res["vest_material"] is not None
    c["batons"] = (res["baton_triangles"] > 0) == (role == 3)
    c["ez_role"] = res["EZ_Role"] == {1: "worker", 2: "guide", 3: "signal_person"}[role]
    c["signal_method"] = res["EZ_SignalMethodEstablished"] == (1 if role in (2, 3) else 0)
    return res

def run_qa(w):
    rep = {"roles": [role_state(w, r) for r in (1, 2, 3)]}
    f = w.f; fm = f.fm
    fm.Set(fm.get_Parameter("Worker_Role"), 1); f.doc.Regenerate()
    # zone ring flex
    def ring_r():
        e = f.solids.get("personal_zone")
        if e is None: return None
        bb = e.get_BoundingBox(None); return round((bb.Max.X - bb.Min.X) * FT / 2, 3)
    r0 = ring_r(); f.set("Personal_Zone_Radius", 1.0); f.doc.Regenerate(); r1 = ring_r()
    f.set("Personal_Zone_Radius", 0.6); f.doc.Regenerate()
    rep["flex_zone"] = {"r0": r0, "r1": r1, "ok": r0 is not None and abs(r0 - 0.6) < 0.01 and abs(r1 - 1.0) < 0.01}
    rep["elements"] = len(w.items); rep["skipped_tiny_triangles"] = w.skipped; rep["nested"] = w.nested_info
    rep["kinds"] = {}
    for e in DB.FilteredElementCollector(f.doc).WhereElementIsNotElementType():
        k = type(e).__name__
        if k in ("DirectShape", "FreeFormElement", "ImportInstance", "Extrusion", "Blend", "ModelText", "Revolution", "FamilyInstance"):
            rep["kinds"][k] = rep["kinds"].get(k, 0) + 1
    rep["info"] = w.info
    rep["appearance_assets"] = getattr(w, "appearance_ok", 0); rep["appearance_error"] = getattr(w, "appearance_err", None)
    return rep

def _next_version():
    k = 1
    while os.path.exists(os.path.join(OUTF, "%s_v%02d.rfa" % (NAME, k))): k += 1
    return os.path.join(OUTF, "%s_v%02d.rfa" % (NAME, k))

def save(w):
    f = w.f; f.doc.Regenerate(); f.t.Commit()
    so = DB.SaveAsOptions(); so.OverwriteExistingFile = True; so.MaximumBackups = 1
    vpath = _next_version(); f.doc.SaveAs(vpath, so)
    main = os.path.join(OUTF, NAME + ".rfa"); f.doc.SaveAs(main, so)
    return main, vpath

def reopen_and_place(path):
    import clr
    rep = {}
    d = app.OpenDocumentFile(path)
    rep["parameters"] = d.FamilyManager.Parameters.Size
    rep["directshapes"] = DB.FilteredElementCollector(d).OfClass(DB.DirectShape).GetElementCount()
    d.Close(False)
    p = app.NewProjectDocument(DB.UnitSystem.Metric)
    t = DB.Transaction(p, "place"); t.Start()
    lv = DB.Level.Create(p, 0.0)
    ref = clr.Reference[DB.Family](); p.LoadFamily(path, ref); fam = ref.Value
    sym = p.GetElement(list(fam.GetFamilySymbolIds())[0]); sym.Activate()
    pt = DB.XYZ(M(12.0), M(7.5), 0)
    inst = p.Create.NewFamilyInstance(pt, sym, lv, DB.Structure.StructuralType.NonStructural)
    p.Regenerate()
    DB.ElementTransformUtils.RotateElement(p, inst.Id, DB.Line.CreateBound(pt, pt + DB.XYZ.BasisZ), math.radians(30))
    out = {}
    for role in (1, 2, 3):
        inst.LookupParameter("Worker_Role").Set(role); p.Regenerate()
        ms = _meshes(_geo(inst))
        smn, smx, _ = _ext(ms, p, "WK_Sole_Rubber")
        mn, mx, nt = _ext(ms, p)
        out[role] = {"feet_centre": [round((smn[0] + smx[0]) / 2, 3), round((smn[1] + smx[1]) / 2, 3), round(smn[2], 4)],
                     "top": round(mx[2], 3), "triangles": nt,
                     "EZ_Role": inst.LookupParameter("EZ_Role").AsString(),
                     "signal": inst.LookupParameter("EZ_SignalMethodEstablished").AsInteger()}
    rep["placed_at"] = [12.0, 7.5, 0.0]; rep["rotation_deg"] = 30; rep["placed"] = out
    t.RollBack(); p.Close(False)
    return rep

def build_all():
    del LOG[:]; del LOGQ[:]
    defs = shared_defs()
    w = MeshWorker()
    try:
        w.build(defs)
    except Exception:
        import traceback
        q("BUILD FAILED", traceback.format_exc()[-1500:])
        try:
            w.f.t.RollBack(); w.f.doc.Close(False)
        except Exception: pass
        return LOG + LOGQ
    rep = run_qa(w)
    main, vpath = save(w)
    rep["version_file"] = vpath
    w.f.doc.Close(False)
    rep["reopen"] = reopen_and_place(main)
    rep["file_mb"] = round(os.path.getsize(main) / 1048576.0, 2)
    with open(os.path.join(G, "wkm_qa.json"), "w") as fh:
        fh.write(json.dumps(rep, indent=1, default=str))
    q("saved", vpath, rep["file_mb"], "MB")
    return LOG + LOGQ
