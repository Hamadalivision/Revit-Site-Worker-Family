# Dump the family parameters of the released family (run in Revit after run_wkm.py)
import os, json
from Autodesk.Revit import DB
ROOT = r"D:\BIM TWIN RESEARCH\PAPER_LLM_EXCLUSION_ZONES_AutCon2027"
path = os.path.join(ROOT, r"04_scenes\revit\families\ANSORI_Site_Worker.rfa")
d = __revit__.Application.OpenDocumentFile(path)
fm = d.FamilyManager; ty = fm.CurrentType; out = []
for p in fm.GetParameters():
    v = None
    try:
        st = p.StorageType
        if st == DB.StorageType.String: v = ty.AsString(p)
        elif st == DB.StorageType.Integer: v = ty.AsInteger(p)
        elif st == DB.StorageType.Double:
            x = ty.AsDouble(p)
            v = round(DB.UnitUtils.ConvertFromInternalUnits(x, DB.UnitTypeId.Meters), 4) if x is not None and p.Definition.GetDataType() == DB.SpecTypeId.Length else x
        elif st == DB.StorageType.ElementId:
            e = d.GetElement(ty.AsElementId(p)); v = e.Name if e else None
    except Exception as ex: v = "?"
    out.append({"name": p.Definition.Name, "instance": p.IsInstance, "shared": p.IsShared,
                "group": DB.LabelUtils.GetLabelForGroup(p.Definition.GetGroupTypeId()), "formula": p.Formula, "value": v})
mats = sorted(m.Name for m in DB.FilteredElementCollector(d).OfClass(DB.Material) if m.Name.startswith(("WK_", "EZ_")))
d.Close(False)
json.dump({"params": out, "materials": mats}, open(os.path.join(ROOT, r"05_code\partG\wkm_params.json"), "w"), indent=1)
print(len(out), "parameters")
