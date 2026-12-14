# -*- coding: utf-8 -*-
"""ANSORI site worker product copy + OBJ export of configuration states (run inside Revit, IronPython).

make_product(): copies the main family and its versions to 06_product/ANSORI_Site_Worker_Revit_Family/family.
export_states(): one OBJ per state (metres, Z up), geometry read from the family document itself (forms + nested
                 instances, recursively); envelope rings and hidden parts are left out. Grouped by Revit material.
"""
import os, shutil
from Autodesk.Revit import DB

app = __revit__.Application
ROOT = r"D:\BIM TWIN RESEARCH\PAPER_LLM_EXCLUSION_ZONES_AutCon2027"
FAM = os.path.join(ROOT, r"04_scenes\revit\families")
SRC = os.path.join(FAM, "ANSORI_Site_Worker.rfa")
PD = os.path.join(ROOT, r"06_product\ANSORI_Site_Worker_Revit_Family")
FAMDIR = os.path.join(PD, "family")
OBJ = os.path.join(PD, "obj")
F = 0.3048
LOD = 1.0

STATES = [("role_%d" % n, {"Worker_Role": n}) for n in (1, 2, 3)]


def M(m):
    return DB.UnitUtils.ConvertToInternalUnits(float(m), DB.UnitTypeId.Meters)


def make_product():
    out = []
    for d in (FAMDIR, os.path.join(FAMDIR, "versions")):
        if not os.path.isdir(d):
            os.makedirs(d)
    shutil.copy2(SRC, os.path.join(FAMDIR, os.path.basename(SRC)))
    out.append(os.path.basename(SRC))
    for fn in sorted(os.listdir(FAM)):
        if fn.startswith("ANSORI_Site_Worker_v") and fn.endswith(".rfa"):
            shutil.copy2(os.path.join(FAM, fn), os.path.join(FAMDIR, "versions", fn))
            out.append("versions/" + fn)
    return out


def _solids(elem, out):
    opt = DB.Options()
    opt.DetailLevel = DB.ViewDetailLevel.Fine

    def walk(ge, tr):
        for g in ge:
            if isinstance(g, DB.GeometryInstance):
                walk(g.GetSymbolGeometry(), tr.Multiply(g.Transform))
            elif isinstance(g, DB.Solid) and g.Volume > 1e-9:
                out.append(DB.SolidUtils.CreateTransformed(g, tr))
    geo = elem.get_Geometry(opt)
    if geo is not None:
        walk(geo, DB.Transform.Identity)


def scene_solids(doc):
    sol = []
    els = list(DB.FilteredElementCollector(doc).OfClass(DB.GenericForm).ToElements())
    els += list(DB.FilteredElementCollector(doc).OfClass(DB.ModelText).ToElements())
    for e in els:
        if e.Subcategory is not None and e.Subcategory.Name == "EZ_Envelope_Visual":
            continue
        vp = e.get_Parameter(DB.BuiltInParameter.IS_VISIBLE_PARAM)
        if vp is not None and vp.AsInteger() == 0:
            continue
        _solids(e, sol)
    for e in DB.FilteredElementCollector(doc).OfClass(DB.FamilyInstance).ToElements():
        _solids(e, sol)
    return sol


def write_obj(doc, name):
    groups = {}
    for s in scene_solids(doc):
        for fc in s.Faces:
            mat = doc.GetElement(fc.MaterialElementId)
            mname = mat.Name if mat is not None else "Default"
            mesh = fc.Triangulate(LOD)
            lst = groups.setdefault(mname, [])
            for i in range(mesh.NumTriangles):
                tri = mesh.get_Triangle(i)
                lst.append([tri.get_Vertex(k) for k in range(3)])
    if not os.path.isdir(OBJ):
        os.makedirs(OBJ)
    lines = ["# ANSORI site worker, metres, Z up", "mtllib materials.mtl"]
    vi, ntri = 1, 0
    for mname in sorted(groups):
        lines.append("o %s" % mname)
        lines.append("usemtl %s" % mname)
        for tri in groups[mname]:
            for p in tri:
                lines.append("v %.4f %.4f %.4f" % (p.X * F, p.Y * F, p.Z * F))
            lines.append("f %d %d %d" % (vi, vi + 1, vi + 2))
            vi += 3
            ntri += 1
    with open(os.path.join(OBJ, name + ".obj"), "w") as fh:
        fh.write("\n".join(lines))
    mtl = []
    for m in DB.FilteredElementCollector(doc).OfClass(DB.Material):
        c = m.Color
        if c is None or not c.IsValid:
            continue
        mtl += ["newmtl %s" % m.Name, "Kd %.3f %.3f %.3f" % (c.Red / 255.0, c.Green / 255.0, c.Blue / 255.0),
                "d %.2f" % (1 - m.Transparency / 100.0), ""]
    with open(os.path.join(OBJ, "materials.mtl"), "w") as fh:
        fh.write("\n".join(mtl))
    return ntri, sorted(groups)


def _set(fm, k, v):
    p = fm.get_Parameter(k)
    if p.StorageType == DB.StorageType.Integer:
        fm.Set(p, int(v))
    elif p.Definition.GetDataType() == DB.SpecTypeId.Angle:
        fm.Set(p, float(v) * 3.141592653589793 / 180.0)
    else:
        fm.Set(p, M(v))


def export_states(path=SRC, states=STATES):
    ds = [x for x in app.Documents if x.PathName.lower() == path.lower()]
    d = ds[0] if ds else app.OpenDocumentFile(path)
    fm = d.FamilyManager
    out = []
    try:
        for name, vals in states:
            g = DB.TransactionGroup(d, "state")
            g.Start()
            t = DB.Transaction(d, "set")
            try:
                t.Start()
                for k, v in vals.items():
                    _set(fm, k, v)
                d.Regenerate()
                t.Commit()
                n, mats = write_obj(d, name)
                out.append((name, n, len(mats)))
            except Exception as e:
                import traceback
                out.append((name, "ERROR %s %s" % (e, traceback.format_exc()[-600:])))
                if t.GetStatus() == DB.TransactionStatus.Started:
                    t.RollBack()
            g.RollBack()
    finally:
        if not ds:
            d.Close(False)
    return out
