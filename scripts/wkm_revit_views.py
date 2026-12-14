# Shaded Revit views of the released family placed in a project: the three roles side by side
import os, clr
from Autodesk.Revit import DB
from System.Collections.Generic import List
ROOT = r"D:\BIM TWIN RESEARCH\PAPER_LLM_EXCLUSION_ZONES_AutCon2027"
OUT = os.path.join(ROOT, r"05_code\partG\revit_views")
if not os.path.isdir(OUT): os.makedirs(OUT)
for f in os.listdir(OUT): os.remove(os.path.join(OUT, f))
app = __revit__.Application
p = app.NewProjectDocument(DB.UnitSystem.Metric)
t = DB.Transaction(p, "place"); t.Start()
lv = DB.Level.Create(p, 0.0)
ref = clr.Reference[DB.Family]()
p.LoadFamily(os.path.join(ROOT, r"04_scenes\revit\families\ANSORI_Site_Worker.rfa"), ref)
sym = p.GetElement(list(ref.Value.GetFamilySymbolIds())[0]); sym.Activate()
for role, x in ((1, -1.6), (2, 0.0), (3, 1.7)):
    i = p.Create.NewFamilyInstance(DB.XYZ(x / 0.3048, 0, 0), sym, lv, DB.Structure.StructuralType.NonStructural)
    i.LookupParameter("Worker_Role").Set(role)
vft = [x for x in DB.FilteredElementCollector(p).OfClass(DB.ViewFamilyType) if x.ViewFamily == DB.ViewFamily.ThreeDimensional][0]
views = []
for name, eye, style in (("shaded_front", DB.XYZ(-6, -30, 8), DB.DisplayStyle.Shading), ("shaded_back", DB.XYZ(6, 30, 8), DB.DisplayStyle.Shading),
                         ("realistic_front", DB.XYZ(-6, -30, 8), DB.DisplayStyle.Realistic)):
    v = DB.View3D.CreateIsometric(p, vft.Id)
    up = DB.XYZ(-eye.X * eye.Z, -eye.Y * eye.Z, eye.X ** 2 + eye.Y ** 2).Normalize()
    v.SetOrientation(DB.ViewOrientation3D(eye, up, (-eye).Normalize()))
    v.DisplayStyle = style; v.DetailLevel = DB.ViewDetailLevel.Fine
    views.append((name, v))
t.Commit()
for name, v in views:
    o = DB.ImageExportOptions(); o.ExportRange = DB.ExportRange.SetOfViews
    o.SetViewsAndSheets(List[DB.ElementId]([v.Id])); o.ZoomType = DB.ZoomFitType.FitToPage; o.PixelSize = 2400
    o.ImageResolution = DB.ImageResolution.DPI_150; o.HLRandWFViewsFileType = DB.ImageFileType.PNG; o.ShadowViewsFileType = DB.ImageFileType.PNG
    o.FilePath = os.path.join(OUT, "revit_" + name)
    p.ExportImage(o)
p.Close(False)
print(sorted(os.listdir(OUT)))
