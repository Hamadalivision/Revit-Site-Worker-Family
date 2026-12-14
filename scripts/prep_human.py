"""Build the shaped MakeHuman (hm08, CC0) base body from MPFB *data files only* (no MPFB code is run).
Applies the macro targets the same way MPFB's TargetService does, computes the joint positions of the
game_engine rig and writes one JSON that wk_blender.py turns into a mesh + armature in Blender."""
import gzip, json, os, sys, numpy as np
D = sys.argv[1] if len(sys.argv) > 1 else "/tmp/mpfb/data"
OUT = sys.argv[2] if len(sys.argv) > 2 else "/tmp/wkm/human.json"
TARGET_STATURE = float(sys.argv[3]) if len(sys.argv) > 3 else 1.715

# ---- base mesh
V, VT, F, FG = [], [], [], []
g = None
for line in open(os.path.join(D, "3dobjs/base.obj")):
    if line.startswith("v "): V.append([float(x) for x in line.split()[1:4]])
    elif line.startswith("vt "): VT.append([float(x) for x in line.split()[1:3]])
    elif line.startswith("g "): g = line.split()[1]
    elif line.startswith("f "):
        F.append([tuple(int(i) - 1 for i in p.split("/")[:2]) for p in line.split()[1:]]); FG.append(g)
V = np.array(V)
groups = json.load(open(os.path.join(D, "mesh_metadata/basemesh_vertex_groups.json")))
def gverts(name): return np.concatenate([np.arange(a, b + 1) for a, b in groups[name]])

macro = json.load(open(os.path.join(D, "targets/macrodetails/macro.json")))["macrotargets"]
def comps(name, value):
    out = []
    for p in macro[name]["parts"]:
        if p["lowest"] < value < p["highest"]:
            t = (value - p["lowest"]) / (p["highest"] - p["lowest"])
            if p["low"]: out.append((p["low"], round(1 - t, 4)))
            if p["high"]: out.append((p["high"], round(t, 4)))
    return out
def stack(m, cutoff=0.01):
    c = {k: comps(k, m[k]) for k in ("gender", "age", "muscle", "weight", "proportions", "height")}
    T = []
    for race, rw in m["race"].items():
        if rw > 1e-4:
            for a, aw in c["age"]:
                for ge, gw in c["gender"]:
                    w = rw * gw * aw
                    if w > cutoff: T.append(("macrodetails/%s-%s-%s" % (race, ge, a), w))
    for ge, gw in c["gender"]:
        for a, aw in c["age"]:
            for mu, mw in c["muscle"]:
                for we, ww in c["weight"]:
                    w = gw * aw * mw * ww
                    if w > cutoff: T.append(("macrodetails/universal-%s-%s-%s-%s" % (ge, a, mu, we), w))
                    for h, hw in c["height"]:
                        if w * hw > cutoff: T.append(("macrodetails/height/%s-%s-%s-%s-%s" % (ge, a, mu, we, h), w * hw))
                    for p, pw in c["proportions"]:
                        if w * pw > cutoff: T.append(("macrodetails/proportions/%s-%s-%s-%s-%s" % (ge, a, mu, we, p), w * pw))
    return T
_cache = {}
def target(name):
    if name not in _cache:
        d = np.zeros_like(V)
        for line in gzip.open(os.path.join(D, "targets", name + ".target.gz"), "rt"):
            s = line.split()
            if len(s) == 4 and not line.startswith("#"):
                d[int(s[0])] = [float(x) for x in s[1:]]
        _cache[name] = d
    return _cache[name]
def shaped(m):
    X = V.copy()
    for n, w in stack(m): X += w * target(n)
    return X
body_v = np.unique([i for f, gg in zip(F, FG) if gg == "body" for i, _ in f])
def stature(X): return (X[body_v, 1].max() - X[body_v, 1].min()) * 0.1

base = dict(gender=1.0, age=0.5, muscle=0.62, weight=0.52, proportions=0.75, height=0.5,
            race={"asian": 0.85, "caucasian": 0.15, "african": 0.0})
lo, hi = 0.0, 1.0
for _ in range(20):   # bisection on the height macro for the requested stature
    base["height"] = (lo + hi) / 2
    s = stature(shaped(base))
    if s < TARGET_STATURE: lo = base["height"]
    else: hi = base["height"]
X = shaped(base)
print("height macro %.4f -> stature %.4f m" % (base["height"], stature(X)))

# ---- MakeHuman Y-up decimetres -> Blender Z-up metres, feet on the ground
B = np.stack([X[:, 0], -X[:, 2], X[:, 1]], 1) * 0.1
B[:, 2] -= B[body_v, 2].min()

# ---- rig joints (CUBE = mean of the joint cube, MEAN = mean of listed vertices)
rig = json.load(open(os.path.join(D, "rigs/standard/rig.game_engine.json")))
def joint(spec):
    if spec["strategy"] == "CUBE": idx = gverts(spec["cube_name"])
    else: idx = np.array(spec["vertex_indices"])
    return B[idx].mean(0).tolist()
bones = {n: {"head": joint(b["head"]), "tail": joint(b["tail"]), "roll": b["roll"], "parent": b["parent"]} for n, b in rig.items()}
W = json.load(open(os.path.join(D, "rigs/standard/weights.game_engine.json")))["weights"]

keep_groups = ["body", "helper-l-eye", "helper-r-eye"]
faces = [[i for i, _ in f] for f, gg in zip(F, FG) if gg in keep_groups]
fuv = [[t for _, t in f] for f, gg in zip(F, FG) if gg in keep_groups]
fpart = [gg for gg in FG if gg in keep_groups]
json.dump({"verts": np.round(B, 6).tolist(), "uvs": VT, "faces": faces, "face_uv": fuv, "face_part": fpart,
           "bones": bones, "weights": W, "macro": base, "stature": stature(X),
           "license": "MakeHuman hm08 base mesh, targets, game_engine rig and weights: CC0 (MPFB 2.0.18 data)"}, open(OUT, "w"))
print("faces", len(faces), "verts", len(B))
