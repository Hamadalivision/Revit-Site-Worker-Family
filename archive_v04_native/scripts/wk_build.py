# -*- coding: utf-8 -*-
"""ANSORI site worker: parametric Revit 2025 family ANSORI_Site_Worker.rfa (general worker / guide / signal person).

One family, one instance parameter Worker_Role (1 = general worker, 2 = guide (yudoja), 3 = signal person (sinhosu)).
Every solid is a native Revit blend, extrusion or model text: no mesh, import or DirectShape.

Frame: origin = centre of the two boot soles at ground level (insertion point = feet centre).
The worker faces -Y (towards the family's Front view); +X is the worker's left, -X the worker's right.
Body: Korean adult male, about 1.73 m stature (Size Korea 8th survey, 30-39 y, 50th percentile, rounded).

Run inside Revit 2025 via run_wk.py.
"""
import os
import math
from Autodesk.Revit import DB

ROOT = r"D:\BIM TWIN RESEARCH\PAPER_LLM_EXCLUSION_ZONES_AutCon2027"
_V2 = os.path.join(ROOT, r"05_code\partC\build_ez_families_v2.py")
exec(compile(open(_V2).read(), _V2, "exec"), globals())
CODE = os.path.join(ROOT, r"05_code\partF")
NAME = "ANSORI_Site_Worker"

WK_MATS = {  # name: (r, g, b, transparency)
    "WK_Skin": (222, 178, 140, 0), "WK_Hair": (28, 24, 22, 0), "WK_Eye": (20, 18, 18, 0),
    "WK_Jacket_Navy": (38, 50, 74, 0), "WK_Trousers_Navy": (34, 42, 60, 0),
    "WK_Boot_Leather": (52, 38, 28, 0), "WK_Sole_Rubber": (24, 24, 24, 0), "WK_Glove_Grey": (150, 150, 140, 0),
    "WK_Vest_YellowGreen": (196, 230, 0, 0), "WK_Vest_Orange": (255, 110, 0, 0), "WK_Vest_Red": (226, 32, 40, 0),
    "WK_Reflective_Silver": (200, 204, 210, 0), "WK_Print_Black": (20, 20, 22, 0), "WK_Print_White": (245, 245, 245, 0),
    "WK_Helmet_Yellow": (250, 200, 0, 0), "WK_Helmet_White": (240, 240, 236, 0), "WK_Helmet_Harness": (30, 30, 32, 0),
    "WK_Belt_Black": (22, 22, 24, 0), "WK_Buckle_Steel": (160, 162, 166, 0),
    "WK_Baton_Light": (255, 40, 20, 35), "WK_Baton_Handle": (30, 30, 30, 0),
    "WK_Flag_Red": (210, 20, 30, 0), "WK_Flag_Pole": (180, 182, 186, 0),
    "WK_Whistle": (255, 140, 0, 0), "WK_Radio_Black": (26, 26, 28, 0),
}

ROLES = [(1, "general worker", "worker"), (2, "guide", "guide"), (3, "signal person", "signal_person")]
KO_GUIDE = u"\uc720\ub3c4\uc790"     # yudoja (guide)
KO_SIGNAL = u"\uc2e0\ud638\uc218"    # sinhosu (signal person)

# ---------------------------------------------------------------------------- anatomy (metres)
SHOULDER = (0.170, 0.058, 1.375)          # left shoulder joint; the right one is mirrored in x
L_UPPER, L_FORE, L_HAND, L_FIST = 0.285, 0.255, 0.185, 0.100
EYE_Z = 1.61                               # eye centre height (eyes modelled at z 1.612)

# rounded-rectangle torso sections: z, half width a, half depth b, corner radius r, centre y
TORSO = [(0.80, 0.150, 0.095, 0.085, 0.062), (0.87, 0.180, 0.112, 0.100, 0.064), (0.95, 0.172, 0.110, 0.095, 0.058),
         (1.03, 0.156, 0.104, 0.090, 0.052), (1.14, 0.164, 0.110, 0.095, 0.048), (1.25, 0.178, 0.118, 0.100, 0.048),
         (1.34, 0.180, 0.108, 0.092, 0.052), (1.40, 0.160, 0.090, 0.080, 0.058), (1.43, 0.118, 0.074, 0.068, 0.061),
         (1.455, 0.075, 0.064, 0.060, 0.062)]
# leg ellipses (left): z, centre x, centre y, half width, half depth
LEG = [(0.19, 0.100, 0.078, 0.046, 0.050), (0.30, 0.100, 0.082, 0.056, 0.061), (0.45, 0.099, 0.075, 0.058, 0.062),
       (0.52, 0.099, 0.070, 0.060, 0.065), (0.66, 0.099, 0.070, 0.072, 0.078), (0.78, 0.098, 0.068, 0.085, 0.088),
       (0.88, 0.097, 0.068, 0.090, 0.090)]
# boot upper (left), rounded rectangles: z, centre y, a, b, r
BOOT = [(0.025, 0.000, 0.053, 0.143, 0.050), (0.060, 0.000, 0.052, 0.140, 0.048), (0.085, 0.035, 0.050, 0.105, 0.048),
        (0.120, 0.062, 0.049, 0.078, 0.047), (0.170, 0.074, 0.050, 0.060, 0.048), (0.215, 0.077, 0.051, 0.057, 0.049)]
HEAD = [(1.490, 0.012, 0.028, 0.040), (1.505, 0.018, 0.045, 0.062), (1.525, 0.028, 0.058, 0.078), (1.550, 0.036, 0.066, 0.089),
        (1.580, 0.042, 0.072, 0.097), (1.605, 0.046, 0.0765, 0.1005)]
# cranium: half ellipsoid above z 1.62 (semi axes 0.079 x 0.103 x 0.116)
HEAD += [(1.620 + 0.116 * math.sin(math.radians(t)), 0.048 + 0.004 * math.sin(math.radians(t)), 0.079 * math.cos(math.radians(t)),
          0.103 * math.cos(math.radians(t))) for t in (0, 15, 30, 42, 53, 63, 71, 78, 84)]
# hard-hat dome: quarter-ellipse profile, half axes 0.113 x 0.135, height 0.160 above the brim
HELMET = [(1.655 + 0.160 * math.sin(math.radians(t)), 0.048, 0.113 * math.cos(math.radians(t)) + 0.001,
           0.135 * math.cos(math.radians(t)) + 0.001) for t in (0, 14, 28, 40, 51, 61, 70, 78, 84)]
HELMET_TOP = 1.815

# poses: per role, per side (+1 left, -1 right): (upper dir, fore dir, hand dir, grip) for the LEFT-handed frame
# (x of every direction is multiplied by the side); grip = None (open hand) or (item, grip axis)
RELAX = ((0.12, -0.06, -1.0), (0.10, -0.38, -1.0), (0.07, -0.25, -1.0), None)
POSES = {
    1: {1: RELAX, -1: RELAX},
    2: {1: RELAX,
        -1: ((1.0, -0.22, 0.12), (0.12, -0.14, 1.0), (0.05, -0.55, 0.85), ("baton", (0.06, -0.30, 1.0)))},
    3: {1: ((1.0, -0.15, 0.02), (1.0, -0.22, 0.06), (1.0, -0.25, 0.02), None),
        -1: ((0.28, -0.05, 1.0), (0.22, -0.06, 1.0), (0.20, -0.06, 1.0), ("flag", (0.30, -0.10, 1.0)))},
}
# which roles show each arm variant (arms that are the same in several roles are built once)
ARM_SETS = [("relax_l", 1, RELAX, [1, 2]), ("relax_r", -1, RELAX, [1]), ("guide_r", -1, POSES[2][-1], [2]),
            ("signal_l", 1, POSES[3][1], [3]), ("signal_r", -1, POSES[3][-1], [3])]


def V(x, y, z):
    return DB.XYZ(M(x), M(y), M(z))


def vadd(a, b, s=1.0):
    return (a[0] + b[0] * s, a[1] + b[1] * s, a[2] + b[2] * s)


def vnorm(a):
    n = math.sqrt(a[0] ** 2 + a[1] ** 2 + a[2] ** 2)
    return (a[0] / n, a[1] / n, a[2] / n)


def vcross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def mirror(d, side):
    return (d[0] * side, d[1], d[2])


def frame(n):
    """Two unit axes perpendicular to n: a1 roughly lateral, a2 roughly front/back or up."""
    ref = (0.0, 1.0, 0.0) if abs(n[1]) < 0.9 else (1.0, 0.0, 0.0)
    a1 = vnorm(vcross(ref, n))
    a2 = vnorm(vcross(n, a1))
    return a1, a2


def interp(table, z, k):
    for i in range(len(table) - 1):
        z0, z1 = table[i][0], table[i + 1][0]
        if z0 <= z <= z1:
            t = (z - z0) / (z1 - z0)
            return table[i][k] + (table[i + 1][k] - table[i][k]) * t
    return table[0][k] if z < table[0][0] else table[-1][k]


def torso_at(z, off=0.0):
    a, b, r, cy = [interp(TORSO, z, k) for k in (1, 2, 3, 4)]
    return (a + off, b + off, min(r + off, a + off - 0.002, b + off - 0.002), cy)


# ---------------------------------------------------------------------------- profiles
def ell_profile(c, a, b, u, v):
    ca = DB.CurveArray()
    ca.Append(DB.Ellipse.CreateCurve(c, M(a), M(b), u, v, 0, math.pi))
    ca.Append(DB.Ellipse.CreateCurve(c, M(a), M(b), u, v, math.pi, 2 * math.pi))
    return ca


def rr_profile(c, a, b, r, u, v):
    """Rounded rectangle, half sizes a (along u), b (along v), corner radius r; 4 arcs + 4 lines (8 curves)."""
    r = min(r, a - 0.0015, b - 0.0015)
    ca = DB.CurveArray()

    def P(x, y):
        return c + u * M(x) + v * M(y)
    corners = [(a - r, b - r, 0), (-(a - r), b - r, 90), (-(a - r), -(b - r), 180), (a - r, -(b - r), 270)]
    pts = []
    for cx, cy, a0 in corners:
        a0r = math.radians(a0)
        a1r = math.radians(a0 + 90)
        am = (a0r + a1r) / 2
        p0 = P(cx + r * math.cos(a0r), cy + r * math.sin(a0r))
        pm = P(cx + r * math.cos(am), cy + r * math.sin(am))
        p1 = P(cx + r * math.cos(a1r), cy + r * math.sin(a1r))
        pts.append((p0, pm, p1))
    for i in range(4):
        p0, pm, p1 = pts[i]
        ca.Append(DB.Arc.Create(p0, p1, pm))
        ca.Append(DB.Line.CreateBound(p1, pts[(i + 1) % 4][0]))
    return ca


# ---------------------------------------------------------------------------- builder
class Worker(object):
    def __init__(self):
        self.f = Fam(NAME)
        f = self.f
        for n, (r, g, b, tr) in WK_MATS.items():
            mid = DB.Material.Create(f.doc, n)
            m = f.doc.GetElement(mid)
            m.Color = DB.Color(r, g, b)
            m.Transparency = tr
            m.SurfaceForegroundPatternColor = DB.Color(r, g, b)
            if n in ("WK_Helmet_Yellow", "WK_Helmet_White", "WK_Reflective_Silver", "WK_Baton_Light"):
                m.Shininess, m.Smoothness = 90, 70
            f.mats[n] = mid
        self.n = 0
        self.items = {}      # label -> element
        self.meta = {}       # label -> dict(roles, lod, part)

    # ---------- parameters
    def params(self, defs):
        f = self.f
        fm = f.fm
        p = fm.AddParameter("Worker_Role", DB.GroupTypeId.Constraints, DB.SpecTypeId.Int.Integer, True)
        fm.Set(p, 1)
        f.doc.Regenerate()
        yn = DB.SpecTypeId.Boolean.YesNo
        for nm, fo in (("Role_Is_Guide", "Worker_Role = 2"), ("Role_Is_Signal", "Worker_Role = 3"),
                       ("Role_Is_General", "not(or(Worker_Role = 2, Worker_Role = 3))"),
                       ("Role_General_Or_Guide", "not(Worker_Role = 3)"),
                       ("Helmet_Is_White", "or(Worker_Role = 2, Worker_Role = 3)"),
                       ("Helmet_Is_Yellow", "not(or(Worker_Role = 2, Worker_Role = 3))")):
            q = fm.AddParameter(nm, DB.GroupTypeId.Visibility, yn, True)
            fm.SetFormula(q, fo)
        f.own("Personal_Zone_Radius", value=0.60, group=DB.GroupTypeId.Constraints)
        for nm, mat in (("SkinMaterial", "WK_Skin"), ("WorkwearMaterial", "WK_Jacket_Navy"), ("TrousersMaterial", "WK_Trousers_Navy"),
                        ("BootMaterial", "WK_Boot_Leather"), ("GloveMaterial", "WK_Glove_Grey"),
                        ("VestMaterial_General", "WK_Vest_YellowGreen"), ("VestMaterial_Guide", "WK_Vest_Orange"),
                        ("VestMaterial_Signal", "WK_Vest_Red"), ("ReflectiveMaterial", "WK_Reflective_Silver"),
                        ("HelmetMaterial_General", "WK_Helmet_Yellow"), ("HelmetMaterial_Guide_Signal", "WK_Helmet_White")):
            q = fm.AddParameter(nm, DB.GroupTypeId.Materials, DB.SpecTypeId.Reference.Material, True)
            fm.Set(q, f.mats[mat])
        f.shared(defs, ["EZ_ID", "EZ_Class", "EZ_Role", "EZ_AssignedTo"], DB.GroupTypeId.IdentityData)
        f.shared(defs, ["EZ_EyeHeight", "EZ_SignalMethodEstablished"], DB.GroupTypeId.Data)
        f.set("EZ_Class", "person")
        f.set("EZ_ID", "PER-01")
        f.set("EZ_EyeHeight", EYE_Z)
        fm.SetFormula(fm.get_Parameter("EZ_Role"),
                      'if(Worker_Role = 2, "guide", if(Worker_Role = 3, "signal_person", "worker"))')
        fm.SetFormula(fm.get_Parameter("EZ_SignalMethodEstablished"), "or(Worker_Role = 2, Worker_Role = 3)")
        f.doc.Regenerate()

    # ---------- element bookkeeping
    def _reg(self, e, label, mat, roles=None, lod="C", part="body"):
        f = self.f
        mp = e.get_Parameter(DB.BuiltInParameter.MATERIAL_ID_PARAM)
        if mp is not None:
            if mat in f.mats:
                mp.Set(f.mats[mat])
            elif f.fm.get_Parameter(mat) is not None:
                f.fm.AssociateElementParameterToFamilyParameter(mp, f.fm.get_Parameter(mat))
        if roles is not None:
            vp = e.get_Parameter(DB.BuiltInParameter.IS_VISIBLE_PARAM)
            f.fm.AssociateElementParameterToFamilyParameter(vp, f.fm.get_Parameter(roles))
        v = DB.FamilyElementVisibility(DB.FamilyElementVisibilityType.Model)
        if lod in ("M", "F"):
            v.IsShownInCoarse = False
        if lod == "F":
            v.IsShownInMedium = False
        e.SetVisibility(v)
        self.items[label] = e
        self.meta[label] = {"roles": roles, "lod": lod, "part": part, "mat": mat}
        return e

    def blend(self, label, base, top, kind, mat, **kw):
        """base / top: (centre tuple, a, b, r or None); both on planes perpendicular to the axis base -> top-centre
        projection; axis given explicitly as kw['n'] or derived from the centres."""
        f = self.f
        n = kw.pop("n", None)
        c0, c1 = base[0], top[0]
        if n is None:
            n = vnorm((c1[0] - c0[0], c1[1] - c0[1], c1[2] - c0[2]))
        a1, a2 = kw.pop("axes", None) or frame(n)
        u, v = DB.XYZ(*a1), DB.XYZ(*a2)
        sp = DB.SketchPlane.Create(f.doc, DB.Plane.CreateByNormalAndOrigin(DB.XYZ(*n), V(*c0)))
        if kind == "e":
            pb = ell_profile(V(*c0), base[1], base[2], u, v)
            pt = ell_profile(V(*c1), top[1], top[2], u, v)
        else:
            pb = rr_profile(V(*c0), base[1], base[2], base[3], u, v)
            pt = rr_profile(V(*c1), top[1], top[2], top[3], u, v)
        b = f.fc.NewBlend(True, pt, pb, sp)
        return self._reg(b, label, mat, **kw)

    def chain(self, label, secs, kind, mat, n=None, axes=None, **kw):
        out = []
        for i in range(len(secs) - 1):
            e = self.blend("%s_%d" % (label, i), secs[i], secs[i + 1], kind, mat, n=n, axes=axes, **kw)
            out.append(e)
        return out

    def extrude(self, label, profile_fn, origin, n, depth, mat, axes=None, **kw):
        f = self.f
        a1, a2 = axes or frame(n)
        sp = DB.SketchPlane.Create(f.doc, DB.Plane.CreateByNormalAndOrigin(DB.XYZ(*n), V(*origin)))
        caa = DB.CurveArrArray()
        caa.Append(profile_fn(V(*origin), DB.XYZ(*a1), DB.XYZ(*a2)))
        e = f.fc.NewExtrusion(True, caa, sp, M(depth))
        return self._reg(e, label, mat, **kw)

    def box(self, label, x0, x1, y0, y1, z0, z1, mat, **kw):
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        a, b = (x1 - x0) / 2.0, (y1 - y0) / 2.0

        def prof(c, u, v):
            ca = DB.CurveArray()
            pts = [c + u * M(sx * a) + v * M(sy * b) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for i in range(4):
                ca.Append(DB.Line.CreateBound(pts[i], pts[(i + 1) % 4]))
            return ca
        return self.extrude(label, prof, (cx, cy, z0), (0, 0, 1), z1 - z0, mat, axes=((1, 0, 0), (0, 1, 0)), **kw)

    def rod(self, label, p0, d, length, r, mat, **kw):
        d = vnorm(d)
        return self.blend(label, (p0, r, r, None), (vadd(p0, d, length), r, r, None), "e", mat, **kw)

    def text(self, label, txt, size, centre, normal_y, mat, depth=0.004, **kw):
        """Model text on a vertical plane facing +Y (back, normal_y = 1) or -Y (front); bbox centred on centre[0], centre[2]
        and embedded so it stands 2 mm proud of the plane y = centre[1]."""
        f = self.f
        tt = [t for t in DB.FilteredElementCollector(f.doc).OfClass(DB.ModelTextType)]
        mtt = None
        for t in tt:
            if t.get_Parameter(DB.BuiltInParameter.SYMBOL_NAME_PARAM).AsString() == "WK_Text_%d" % int(size * 1000):
                mtt = t
        if mtt is None:
            mtt = tt[0].Duplicate("WK_Text_%d" % int(size * 1000))
            mtt.LookupParameter("Text Font").Set("Malgun Gothic")
            mtt.LookupParameter("Text Size").Set(M(size))
            try:
                mtt.LookupParameter("Bold").Set(1)
            except Exception:
                pass
        xdir = DB.XYZ(-1, 0, 0) if normal_y > 0 else DB.XYZ(1, 0, 0)
        pl = DB.Plane.CreateByOriginAndBasis(V(centre[0], centre[1], centre[2]), xdir, DB.XYZ.BasisZ)
        sp = DB.SketchPlane.Create(f.doc, pl)
        mt = f.fc.NewModelText(txt, mtt, sp, V(centre[0], centre[1], centre[2]), DB.HorizontalAlign.Center, M(depth))
        f.doc.Regenerate()
        bb = mt.get_BoundingBox(None)
        cx = (bb.Min.X + bb.Max.X) / 2
        cz = (bb.Min.Z + bb.Max.Z) / 2
        if normal_y > 0:
            dy = M(centre[1] + 0.002) - bb.Max.Y
        else:
            dy = M(centre[1] - 0.002) - bb.Min.Y
        DB.ElementTransformUtils.MoveElement(f.doc, mt.Id, DB.XYZ(M(centre[0]) - cx, dy, M(centre[2]) - cz))
        self._reg(mt, label, mat, **kw)
        return mt

    # ---------------------------------------------------------------- body
    def boots(self):
        for s, nm in ((1, "l"), (-1, "r")):
            cx = 0.100 * s
            self.extrude("sole_" + nm, lambda c, u, v: rr_profile(c, 0.056, 0.1475, 0.052, u, v), (cx, 0.0, 0.0),
                         (0, 0, 1), 0.025, "WK_Sole_Rubber", axes=((1, 0, 0), (0, 1, 0)))
            secs = [((cx, yc, z), a, b, r) for z, yc, a, b, r in BOOT]
            self.chain("boot_" + nm, secs, "r", "BootMaterial", n=(0, 0, 1), axes=((1, 0, 0), (0, 1, 0)))
            # toe cap and heel counter (Medium)
            self.extrude("toecap_" + nm, lambda c, u, v: rr_profile(c, 0.0545, 0.040, 0.038, u, v), (cx, -0.103, 0.025),
                         (0, 0, 1), 0.040, "WK_Sole_Rubber", axes=((1, 0, 0), (0, 1, 0)), lod="M")
            # laces (Fine): five bars across the instep
            for k in range(5):
                y = -0.045 + 0.022 * k
                z = 0.088 + 0.016 * k
                self.box("lace_%s_%d" % (nm, k), cx - 0.022, cx + 0.022, y - 0.004, y + 0.004, z, z + 0.008, "WK_Print_Black", lod="F")

    def legs(self):
        for s, nm in ((1, "l"), (-1, "r")):
            secs = [((x * s, y, z), a, b, None) for z, x, y, a, b in LEG]
            self.chain("leg_" + nm, secs, "e", "TrousersMaterial", n=(0, 0, 1), axes=((1, 0, 0), (0, 1, 0)))
            # cargo pocket on the outer thigh (Fine)
            x0, x1 = (0.166, 0.190) if s > 0 else (-0.190, -0.166)
            self.box("pocket_" + nm, x0, x1, 0.030, 0.110, 0.60, 0.72, "TrousersMaterial", lod="F")

    def torso(self):
        rr = [((0.0, cy, z), a, b, r) for z, a, b, r, cy in TORSO]
        lo = [x for x in rr if x[0][2] <= 0.95]
        hi = [x for x in rr if x[0][2] >= 0.95]
        self.chain("pelvis", lo, "r", "TrousersMaterial", n=(0, 0, 1), axes=((1, 0, 0), (0, 1, 0)))
        self.chain("jacket", hi, "r", "WorkwearMaterial", n=(0, 0, 1), axes=((1, 0, 0), (0, 1, 0)))
        # belt and buckle
        b0, b1 = torso_at(0.955, 0.006), torso_at(0.990, 0.006)
        self.blend("belt", ((0, b0[3], 0.955), b0[0], b0[1], b0[2]), ((0, b1[3], 0.990), b1[0], b1[1], b1[2]), "r",
                   "WK_Belt_Black", n=(0, 0, 1), axes=((1, 0, 0), (0, 1, 0)), lod="M")
        fy = b0[3] - b0[1]
        self.box("buckle", -0.032, 0.032, fy - 0.006, fy + 0.004, 0.952, 0.993, "WK_Buckle_Steel", lod="M")
        # collar
        self.chain("collar", [((0, 0.062, 1.425), 0.072, 0.066, None), ((0, 0.062, 1.47), 0.064, 0.062, None)], "e",
                   "WorkwearMaterial", n=(0, 0, 1), axes=((1, 0, 0), (0, 1, 0)))

    def neck_head(self):
        self.chain("neck", [((0, 0.062, 1.43), 0.058, 0.058, None), ((0, 0.058, 1.53), 0.053, 0.055, None)], "e", "SkinMaterial",
                   n=(0, 0, 1), axes=((1, 0, 0), (0, 1, 0)))
        secs = [((0, cy, z), a, b, None) for z, cy, a, b in HEAD]
        self.chain("head", secs, "e", "SkinMaterial", n=(0, 0, 1), axes=((1, 0, 0), (0, 1, 0)))
        # hair band visible under the helmet at the sides and back
        self.chain("hair", [((0, 0.060, 1.600), 0.0785, 0.0985, None), ((0, 0.062, 1.665), 0.0790, 0.0990, None)], "e",
                   "WK_Hair", n=(0, 0, 1), axes=((1, 0, 0), (0, 1, 0)), lod="M")
        # nose, ears, eyes, brows, mouth (Medium / Fine)
        self.chain("nose", [((0, -0.042, 1.592), 0.012, 0.022, None), ((0, -0.057, 1.580), 0.011, 0.012, None),
                            ((0, -0.064, 1.573), 0.007, 0.006, None)], "e", "SkinMaterial", n=(0, -1, 0), axes=((1, 0, 0), (0, 0, 1)), lod="M")
        for s, nm in ((1, "l"), (-1, "r")):
            self.extrude("ear_" + nm, lambda c, u, v: ell_profile(c, 0.017, 0.028, u, v), (s * 0.074, 0.056, 1.602),
                         (s, 0, 0), 0.008, "SkinMaterial", axes=((0, 1, 0), (0, 0, 1)), lod="M")
            self.extrude("eye_" + nm, lambda c, u, v: ell_profile(c, 0.0075, 0.0042, u, v), (s * 0.031, -0.040, 1.612),
                         (0, -1, 0), 0.0076, "WK_Eye", axes=((1, 0, 0), (0, 0, 1)), lod="F")
            self.box("brow_" + nm, s * 0.031 - 0.014, s * 0.031 + 0.014, -0.0505, -0.040, 1.625, 1.628, "WK_Hair", lod="F")
        self.box("mouth", -0.016, 0.016, -0.0545, -0.046, 1.539, 1.5415, "WK_Eye", lod="F")

    def dome(self, label, mat, **kw):
        """Hard-hat shell: revolved quarter ellipse (radius 0.121, height 0.160) about the vertical axis through the head."""
        f = self.f
        cy, z0, R, H = 0.048, 1.655, 0.121, 0.160
        sp = DB.SketchPlane.Create(f.doc, DB.Plane.CreateByNormalAndOrigin(DB.XYZ.BasisY, V(0, cy, 0)))
        ca = DB.CurveArray()
        p0, p1, p2 = V(0, cy, z0), V(R, cy, z0), V(0, cy, z0 + H)
        ca.Append(DB.Line.CreateBound(p0, p1))
        ca.Append(DB.Ellipse.CreateCurve(V(0, cy, z0), M(R), M(H), DB.XYZ.BasisX, DB.XYZ.BasisZ, 0, math.pi / 2))
        ca.Append(DB.Line.CreateBound(p2, p0))
        caa = DB.CurveArrArray()
        caa.Append(ca)
        axis = DB.Line.CreateBound(V(0, cy, 0), V(0, cy, 2))
        e = f.fc.NewRevolution(True, caa, sp, axis, 0, 2 * math.pi)
        return self._reg(e, label, mat, **kw)

    def helmets(self):
        for key, roles, mat in (("y", "Helmet_Is_Yellow", "HelmetMaterial_General"), ("w", "Helmet_Is_White", "HelmetMaterial_Guide_Signal")):
            self.dome("helmet_%s" % key, mat, roles=roles, part="helmet")
            self.extrude("brim_%s" % key, lambda c, u, v: ell_profile(c, 0.131, 0.133, u, v), (0, 0.048, 1.650), (0, 0, 1), 0.010,
                         mat, axes=((1, 0, 0), (0, 1, 0)), roles=roles, part="helmet")
            self.extrude("peak_%s" % key, lambda c, u, v: ell_profile(c, 0.095, 0.060, u, v), (0, -0.060, 1.651), (0, 0, 1), 0.010,
                         mat, axes=((1, 0, 0), (0, 1, 0)), roles=roles, part="helmet")
        # chin strap (Fine)
        for s, nm in ((1, "l"), (-1, "r")):
            self.rod("strap_" + nm, (s * 0.074, 0.040, 1.660), (s * -0.010, -0.030, -1.0), 0.130, 0.004, "WK_Helmet_Harness", lod="F")

    def vests(self):
        zs = [(0.975, 0), (1.03, 0), (1.14, 0), (1.25, 0), (1.30, 0), (1.345, -0.024), (1.40, -0.035), (1.432, -0.030)]
        for key, roles, mat in (("gen", "Role_Is_General", "VestMaterial_General"), ("gui", "Role_Is_Guide", "VestMaterial_Guide"),
                                ("sig", "Role_Is_Signal", "VestMaterial_Signal")):
            secs = []
            for z, da in zs:
                a, b, r, cy = torso_at(z, 0.012)
                a += da
                secs.append(((0, cy, z), a, b, min(r, a - 0.002, b - 0.002)))
            self.chain("vest_" + key, secs, "r", mat, n=(0, 0, 1), axes=((1, 0, 0), (0, 1, 0)), roles=roles, part="vest")
            for k, (z0, z1) in enumerate(((1.05, 1.10), (1.19, 1.24))):
                t0, t1 = torso_at(z0, 0.016), torso_at(z1, 0.016)
                self.blend("band_%s_%d" % (key, k), ((0, t0[3], z0), t0[0], t0[1], t0[2]), ((0, t1[3], z1), t1[0], t1[1], t1[2]), "r",
                           "ReflectiveMaterial", n=(0, 0, 1), axes=((1, 0, 0), (0, 1, 0)), roles=roles, lod="M", part="vest")
            # vertical braces over the shoulders, front and back (Medium)
            t = torso_at(1.25, 0.012)
            yfr, ybk = t[3] - t[1], t[3] + t[1]
            for s in (1, -1):
                x0, x1 = sorted((s * 0.055, s * 0.080))
                self.box("brace_%s_f_%d" % (key, s), x0, x1, yfr - 0.004, yfr + 0.012, 1.24, 1.40, "ReflectiveMaterial", roles=roles,
                         lod="M", part="vest")
                self.box("brace_%s_b_%d" % (key, s), x0, x1, ybk - 0.012, ybk + 0.004, 1.24, 1.40, "ReflectiveMaterial", roles=roles,
                         lod="M", part="vest")
            # zip line (Fine)
            yf = torso_at(1.14, 0.012)[3] - torso_at(1.14, 0.012)[1]
            self.box("zip_" + key, -0.004, 0.004, yf - 0.003, yf + 0.004, 0.98, 1.39, "WK_Print_Black", roles=roles, lod="F", part="vest")
        # role print on the back, between the reflective bands (Medium)
        _, b, _, cy = torso_at(1.145, 0.012)
        yback = cy + b
        self.text("print_gen", "ANSORI", 0.050, (0.0, yback, 1.145), 1, "WK_Print_Black", roles="Role_Is_General", lod="M", part="print")
        self.text("print_gui", KO_GUIDE, 0.060, (0.0, yback, 1.145), 1, "WK_Print_Black", roles="Role_Is_Guide", lod="M", part="print")
        self.text("print_sig", KO_SIGNAL, 0.060, (0.0, yback, 1.145), 1, "WK_Print_White", roles="Role_Is_Signal", lod="M", part="print")
        # small chest print, left chest
        _, b, _, cy = torso_at(1.30, 0.012)
        yfront = cy - b
        self.text("chest_gui", KO_GUIDE, 0.028, (0.085, yfront, 1.295), -1, "WK_Print_Black", roles="Role_Is_Guide", lod="F", part="print")
        self.text("chest_sig", KO_SIGNAL, 0.028, (0.085, yfront, 1.295), -1, "WK_Print_White", roles="Role_Is_Signal", lod="F", part="print")

    # ---------------------------------------------------------------- arms
    def arm(self, key, side, pose, roles):
        du, df, dh = vnorm(mirror(pose[0], side)), vnorm(mirror(pose[1], side)), vnorm(mirror(pose[2], side))
        grip = pose[3]
        S = (SHOULDER[0] * side, SHOULDER[1], SHOULDER[2])
        E = vadd(S, du, L_UPPER)
        W = vadd(E, df, L_FORE)
        sec = lambda p, a, b: (p, a, b, None)
        # upper arm (sleeve), starts inside the shoulder
        s0 = vadd(S, du, -0.035)
        pts = [(s0, 0.060, 0.058), (vadd(S, du, 0.07), 0.055, 0.055), (vadd(S, du, 0.17), 0.047, 0.048), (E, 0.041, 0.042)]
        n = du
        ax = frame(n)
        self.chain("uarm_" + key, [sec(*p) for p in pts], "e", "WorkwearMaterial", n=n, axes=ax, roles=roles, part="arm")
        # elbow ball
        bis = vnorm(vadd(du, df))
        self.chain("elbow_" + key, [sec(vadd(E, bis, -0.035), 0.040, 0.041), sec(vadd(E, bis, 0.035), 0.040, 0.041)], "e",
                   "WorkwearMaterial", n=bis, axes=frame(bis), roles=roles, part="arm")
        # forearm (sleeve) and glove cuff
        pts = [(vadd(E, df, -0.01), 0.042, 0.043), (vadd(E, df, 0.08), 0.045, 0.044), (vadd(E, df, 0.19), 0.036, 0.033),
               (vadd(E, df, 0.215), 0.034, 0.031)]
        ax = frame(df)
        self.chain("farm_" + key, [sec(*p) for p in pts], "e", "WorkwearMaterial", n=df, axes=ax, roles=roles, part="arm")
        self.chain("cuff_" + key, [sec(vadd(E, df, 0.205), 0.037, 0.034), sec(W, 0.031, 0.026)], "e", "GloveMaterial", n=df, axes=ax,
                   roles=roles, part="hand")
        # hand
        a1, a2 = frame(dh)
        if grip is None:
            # open glove: flat palm along the hand axis, palm facing the body side (a1 lateral -> thickness along a1)
            pts = [(W, 0.022, 0.030), (vadd(W, dh, 0.07), 0.020, 0.045), (vadd(W, dh, 0.14), 0.018, 0.043), (vadd(W, dh, L_HAND), 0.012, 0.030)]
            self.chain("hand_" + key, [sec(*p) for p in pts], "e", "GloveMaterial", n=dh, axes=(a1, a2), roles=roles, part="hand")
            tb = vnorm(vadd(dh, a2, -0.9 if side > 0 else -0.9))
            t0 = vadd(W, dh, 0.03)
            self.chain("thumb_" + key, [sec(t0, 0.013, 0.013), sec(vadd(t0, tb, 0.07), 0.010, 0.010)], "e", "GloveMaterial", n=tb,
                       axes=frame(tb), roles=roles, part="hand", lod="M")
            return {"wrist": W, "elbow": E, "shoulder": S}
        item, g = grip
        g = vnorm(mirror(g, side))
        pts = [(W, 0.030, 0.026), (vadd(W, dh, 0.045), 0.046, 0.042), (vadd(W, dh, L_FIST), 0.036, 0.034)]
        self.chain("fist_" + key, [sec(*p) for p in pts], "e", "GloveMaterial", n=dh, axes=(a1, a2), roles=roles, part="hand")
        C = vadd(W, dh, 0.050)
        if item == "baton":
            self.rod("baton_handle", vadd(C, g, -0.075), g, 0.150, 0.017, "WK_Baton_Handle", roles=roles, part="item")
            self.rod("baton_light", vadd(C, g, 0.075), g, 0.400, 0.019, "WK_Baton_Light", roles=roles, part="item")
            self.rod("baton_cap", vadd(C, g, 0.475), g, 0.012, 0.017, "WK_Baton_Handle", roles=roles, part="item", lod="M")
        else:
            self.rod("flag_pole", vadd(C, g, -0.060), g, 0.620, 0.009, "WK_Flag_Pole", roles=roles, part="item")
            # cloth: 0.40 x 0.30, on the outer side of the pole near its top, 2 mm thick
            out = vnorm(vcross(g, (0.0, 1.0, 0.0)))
            if out[0] * side < 0:
                out = (-out[0], -out[1], -out[2])
            top = vadd(C, g, 0.545)
            o = vadd(vadd(top, g, -0.20), out, 0.175)

            def cloth(c, u, v):
                ca = DB.CurveArray()
                pts_ = [c + u * M(sx * 0.175) + v * M(sy * 0.150) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                for i in range(4):
                    ca.Append(DB.Line.CreateBound(pts_[i], pts_[(i + 1) % 4]))
                return ca
            nrm = vnorm(vcross(out, g))
            self.extrude("flag_cloth", cloth, vadd(o, nrm, -0.001), nrm, 0.002, "WK_Flag_Red", axes=(out, g), roles=roles, part="item")
        return {"wrist": W, "elbow": E, "shoulder": S, "grip": C, "grip_axis": g}

    def accessories(self):
        # radio on the belt, right hip (guide and signal person)
        b = torso_at(0.97, 0.006)
        self.box("radio", -0.150, -0.090, b[3] - 0.030, b[3] + 0.010, 0.94, 1.06, "WK_Radio_Black", roles="Helmet_Is_White", lod="M",
                 part="item")
        self.rod("radio_antenna", (-0.130, b[3] - 0.010, 1.06), (0, 0, 1), 0.10, 0.005, "WK_Radio_Black", roles="Helmet_Is_White",
                 lod="F", part="item")
        # whistle on a lanyard (signal person)
        _, bb, _, cy = torso_at(1.22, 0.012)
        yf = cy - bb
        self.box("whistle", -0.022, 0.022, yf - 0.018, yf - 0.002, 1.200, 1.222, "WK_Whistle", roles="Role_Is_Signal", lod="M", part="item")
        for s in (1, -1):
            self.rod("lanyard_%d" % s, (s * 0.012, yf - 0.006, 1.215), (s * 0.30, 0.15, 1.0), 0.20, 0.0025, "WK_Print_Black",
                     roles="Role_Is_Signal", lod="F", part="item")

    def zone(self):
        self.f.ring("personal_zone", "Personal_Zone_Radius", 0.03, "EZ_Zone_Worker", z1=0.02)

    def build(self, defs):
        self.params(defs)
        self.boots()
        self.legs()
        self.torso()
        self.neck_head()
        self.helmets()
        self.vests()
        self.grips = {}
        for key, side, pose, roles in ARM_SETS:
            rp_ = {(1, 2): "Role_General_Or_Guide", (1,): "Role_Is_General", (2,): "Role_Is_Guide", (3,): "Role_Is_Signal"}[tuple(roles)]
            self.grips[key] = self.arm(key, side, pose, rp_)
        self.accessories()
        self.zone()
        self.f.doc.Regenerate()
        return self


# ============================================================================ save and QA
OUTF = os.path.join(ROOT, r"04_scenes\revit\families")
LOGQ = []


def q(*a):
    LOGQ.append(" ".join(str(x) for x in a))


def _next_version():
    k = 1
    while os.path.exists(os.path.join(OUTF, "%s_v%02d.rfa" % (NAME, k))):
        k += 1
    return os.path.join(OUTF, "%s_v%02d.rfa" % (NAME, k))


def _solids_of(e):
    out = []
    opt = DB.Options()
    opt.DetailLevel = DB.ViewDetailLevel.Fine

    def walk(ge, tr):
        for g in ge:
            if isinstance(g, DB.GeometryInstance):
                walk(g.GetSymbolGeometry(), tr.Multiply(g.Transform))
            elif isinstance(g, DB.Solid) and g.Volume > 1e-12:
                out.append(DB.SolidUtils.CreateTransformed(g, tr) if not tr.IsIdentity else g)
    geo = e.get_Geometry(opt)
    if geo is not None:
        walk(geo, DB.Transform.Identity)
    return out


def _bb(sols):
    mn = [1e9] * 3
    mx = [-1e9] * 3
    for s in sols:
        b = s.GetBoundingBox()
        for c in (b.Min, b.Max):
            p = b.Transform.OfPoint(c)
            for i, v in enumerate((p.X, p.Y, p.Z)):
                mn[i] = min(mn[i], v * 0.3048)
                mx[i] = max(mx[i], v * 0.3048)
    return mn, mx


def _visible(e):
    vp = e.get_Parameter(DB.BuiltInParameter.IS_VISIBLE_PARAM)
    return vp is None or vp.AsInteger() == 1


def _inter(a, b):
    try:
        r = DB.BooleanOperationsUtils.ExecuteBooleanOperation(a, b, DB.BooleanOperationsType.Intersect)
        return r.Volume * 0.3048 ** 3
    except Exception:
        return -1.0


def _bbtouch(b1, b2, tol=0.0015):
    return all(b1[0][i] <= b2[1][i] + tol and b2[0][i] <= b1[1][i] + tol for i in range(3))


def role_state(w, role):
    f = w.f
    doc = f.doc
    res = {"role": role}
    vis = [(lab, e) for lab, e in w.items.items() if _visible(e)]
    sols = {}
    for lab, e in vis:
        s = _solids_of(e)
        if s:
            sols[lab] = s
    allsol = [s for v in sols.values() for s in v]
    mn, mx = _bb(allsol)
    res["elements_visible"] = len(vis)
    res["solids"] = len(allsol)
    res["bbox_min"] = [round(v, 4) for v in mn]
    res["bbox_max"] = [round(v, 4) for v in mx]
    smn, smx = _bb(sols["sole_l"] + sols["sole_r"])
    res["footprint_centre"] = [round((smn[0] + smx[0]) / 2, 4), round((smn[1] + smx[1]) / 2, 4)]
    res["sole_zmin"] = round(smn[2], 4)
    res["footprint_size"] = [round(smx[0] - smn[0], 3), round(smx[1] - smn[1], 3)]
    # role-specific parts visible
    res["vest"] = sorted(set(w.meta[l]["mat"] for l in sols if w.meta[l]["part"] == "vest" and l.startswith("vest_")))
    res["helmet"] = sorted(set(w.meta[l]["mat"] for l in sols if l.startswith("helmet_")))
    res["prints"] = sorted(l for l, e in vis if w.meta[l]["part"] == "print")
    res["items"] = sorted(set(l.split("_")[0] for l in sols if w.meta[l]["part"] == "item"))
    # hand-held items must sit in a fist
    fists = [s for l in sols if l.startswith("fist_") for s in sols[l]]
    held = [l for l in sols if l in ("baton_handle", "flag_pole")]
    res["grip_overlap_m3"] = dict((l, round(max(_inter(a, b) for a in sols[l] for b in fists), 7)) for l in held)
    # connectivity: every visible part touches the rest
    labs = sorted(sols)
    boxes = dict((l, _bb(sols[l])) for l in labs)
    parent = dict((l, l) for l in labs)

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for i in range(len(labs)):
        for j in range(i + 1, len(labs)):
            a, b = labs[i], labs[j]
            if find(a) == find(b) or not _bbtouch(boxes[a], boxes[b]):
                continue
            ok = any(_inter(x, y) > 1e-10 for x in sols[a] for y in sols[b])
            if not ok:
                # face contact (sole / boot): boxes share a face within 0.5 mm
                ok = _bbtouch(boxes[a], boxes[b], 0.0005)
            if ok:
                parent[find(a)] = find(b)
    comps = {}
    for l in labs:
        comps.setdefault(find(l), []).append(l)
    comps = sorted(comps.values(), key=len, reverse=True)
    res["components"] = len(comps)
    res["detached"] = [c for c in comps[1:]]
    # LOD
    cnt = {"Coarse": 0, "Medium": 0, "Fine": 0}
    for lab, e in vis:
        v = e.GetVisibility() if hasattr(e, "GetVisibility") else None
        if v is None:
            continue
        cnt["Coarse"] += 1 if v.IsShownInCoarse else 0
        cnt["Medium"] += 1 if v.IsShownInMedium else 0
        cnt["Fine"] += 1 if v.IsShownInFine else 0
    res["lod_elements"] = cnt
    fm = f.fm
    t = fm.CurrentType
    res["EZ_Role"] = t.AsString(fm.get_Parameter("EZ_Role"))
    res["EZ_SignalMethodEstablished"] = t.AsInteger(fm.get_Parameter("EZ_SignalMethodEstablished"))
    res["EZ_EyeHeight"] = round(t.AsDouble(fm.get_Parameter("EZ_EyeHeight")) * 0.3048, 3)
    return res


def run_qa(w):
    f = w.f
    doc = f.doc
    fm = f.fm
    rep = {"roles": []}
    for role, nm, ez in ROLES:
        t = DB.Transaction(doc, "role")
        t.Start()
        fm.Set(fm.get_Parameter("Worker_Role"), role)
        doc.Regenerate()
        r = role_state(w, role)
        t.RollBack()
        exp_vest = {1: "VestMaterial_General", 2: "VestMaterial_Guide", 3: "VestMaterial_Signal"}[role]
        exp_items = {1: [], 2: ["baton", "radio"], 3: ["flag", "lanyard", "radio", "whistle"]}[role]
        r["checks"] = {
            "feet_at_origin": abs(r["footprint_centre"][0]) < 0.002 and abs(r["footprint_centre"][1]) < 0.002,
            "on_ground": abs(r["sole_zmin"]) < 0.0005 and r["bbox_min"][2] > -0.0005,
            "vest": r["vest"] == [exp_vest],
            "helmet": r["helmet"] == (["HelmetMaterial_General"] if role == 1 else ["HelmetMaterial_Guide_Signal"]),
            "items": r["items"] == exp_items,
            "grip": all(v > 1e-7 for v in r["grip_overlap_m3"].values()) and len(r["grip_overlap_m3"]) == (0 if role == 1 else 1),
            "connected": r["components"] == 1,
            "ez_role": r["EZ_Role"] == ez,
            "signal_method": r["EZ_SignalMethodEstablished"] == (0 if role == 1 else 1),
            "print": len(r["prints"]) == (1 if role == 1 else 2),
        }
        r["ok"] = all(r["checks"].values())
        rep["roles"].append(r)
        q("role %d %s: %s height %.3f footprint %s centre %s comps %d grip %s %s" % (
            role, nm, "OK" if r["ok"] else "FAIL", r["bbox_max"][2], r["footprint_size"], r["footprint_centre"], r["components"],
            r["grip_overlap_m3"], [k for k, v in r["checks"].items() if not v]))
    # flex: personal zone radius
    t = DB.Transaction(doc, "flex")
    t.Start()
    ring = f.solids["personal_zone"]
    b0 = ring.get_BoundingBox(None)
    fm.Set(fm.get_Parameter("Personal_Zone_Radius"), M(1.0))
    doc.Regenerate()
    b1 = ring.get_BoundingBox(None)
    t.RollBack()
    rep["flex_zone"] = {"before": round(b0.Max.X * 0.3048, 4), "after": round(b1.Max.X * 0.3048, 4)}
    rep["flex_zone"]["ok"] = abs(rep["flex_zone"]["after"] - 1.0) < 0.001 and abs(rep["flex_zone"]["before"] - 0.6) < 0.001
    q("flex Personal_Zone_Radius 0.6 -> 1.0: ring", rep["flex_zone"])
    # materials
    used = set()
    for lab, e in w.items.items():
        for s in _solids_of(e):
            for fc in s.Faces:
                m = doc.GetElement(fc.MaterialElementId)
                used.add(m.Name if m else "<none>")
    rep["materials_used"] = sorted(used)
    q("materials:", rep["materials_used"])
    return rep


def save(w):
    f = w.f
    f.doc.Regenerate()
    f.t.Commit()
    so = DB.SaveAsOptions()
    so.OverwriteExistingFile = True
    so.MaximumBackups = 1
    vpath = _next_version()
    f.doc.SaveAs(vpath, so)
    main = os.path.join(OUTF, NAME + ".rfa")
    f.doc.SaveAs(main, so)
    q("saved", vpath, "and", main, "elements", len(w.items))
    return main, vpath


def reopen_and_place(path):
    rep = {}
    d = app.OpenDocumentFile(path)
    fm = d.FamilyManager
    rep["parameters"] = fm.Parameters.Size
    texts = [t.Text for t in DB.FilteredElementCollector(d).OfClass(DB.ModelText)]
    rep["model_text"] = texts
    rep["hyundai"] = [x for x in texts if "hyundai" in x.lower()]
    d.Close(False)
    # place in a new metric project
    p = app.NewProjectDocument(DB.UnitSystem.Metric)
    t = DB.Transaction(p, "place")
    t.Start()
    lv = DB.Level.Create(p, 0.0)
    fam = clr_ref = None
    import clr
    ref = clr.Reference[DB.Family]()
    p.LoadFamily(path, ref)
    fam = ref.Value
    sym = p.GetElement(list(fam.GetFamilySymbolIds())[0])
    sym.Activate()
    pt = DB.XYZ(M(12.0), M(7.5), 0)
    inst = p.Create.NewFamilyInstance(pt, sym, lv, DB.Structure.StructuralType.NonStructural)
    p.Regenerate()
    DB.ElementTransformUtils.RotateElement(p, inst.Id, DB.Line.CreateBound(pt, pt + DB.XYZ.BasisZ), math.radians(30))
    inst.LookupParameter("Worker_Role").Set(3)
    p.Regenerate()
    sols = _solids_of(inst)
    soles = []
    for s in sols:
        mats = set(p.GetElement(fc.MaterialElementId).Name for fc in s.Faces if p.GetElement(fc.MaterialElementId) is not None)
        if mats == set(["WK_Sole_Rubber"]):
            b = s.GetBoundingBox()
            if b.Transform.OfPoint(b.Max).Z * 0.3048 < 0.03:
                soles.append(s)
    smn, smx = _bb(soles)
    mn, mx = _bb(sols)
    rep["placed_at"] = [12.0, 7.5, 0.0]
    rep["sole_solids"] = len(soles)
    rep["placed_footprint_centre"] = [round((smn[0] + smx[0]) / 2, 4), round((smn[1] + smx[1]) / 2, 4), round(smn[2], 4)]
    rep["placed_height"] = round(mx[2], 3)
    rep["placed_EZ_Role"] = inst.LookupParameter("EZ_Role").AsString()
    rep["placed_signal_method"] = inst.LookupParameter("EZ_SignalMethodEstablished").AsInteger()
    t.RollBack()
    p.Close(False)
    q("reopen/place:", rep)
    return rep


def build_all():
    import json
    del LOG[:]
    del LOGQ[:]
    defs = shared_defs()
    w = Worker()
    try:
        w.build(defs)
    except Exception:
        import traceback
        q("BUILD FAILED", traceback.format_exc()[-1500:])
        try:
            w.f.t.RollBack()
            w.f.doc.Close(False)
        except Exception:
            pass
        return LOG + LOGQ
    main, vpath = save(w)
    rep = run_qa(w)
    rep["version_file"] = vpath
    w.f.doc.Close(False)
    rep["reopen"] = reopen_and_place(main)
    with open(os.path.join(CODE, "wk_qa.json"), "w") as fh:
        fh.write(json.dumps(rep, indent=1, default=str))
    return LOG + LOGQ
