import bpy, sys, os, traceback
try:
    bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")
except Exception as e: print("enable", e)
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
def make(h):
    m = TargetService.get_default_macro_info_dict()
    m.update(gender=1.0, age=0.5, muscle=0.6, weight=0.5, height=h)
    m["race"] = {"asian": 0.85, "caucasian": 0.15, "african": 0.0}
    b = HumanService.create_human(macro_detail_dict=m, feet_on_ground=True, scale=0.1)
    dg = bpy.context.evaluated_depsgraph_get(); e = b.evaluated_get(dg)
    zs = [ (b.matrix_world @ v.co).z for v in e.data.vertices ]
    return b, max(zs) - min(zs)
for h in (0.5,):
    b, H = make(h); print("H", h, H, len(b.data.vertices), [g.name for g in b.vertex_groups][:5])
rig = HumanService.add_builtin_rig(b, "game_engine")
print("rig", rig.name, len(rig.data.bones))
bpy.ops.wm.save_as_mainfile(filepath=r"D:\BIM TWIN RESEARCH\PAPER_LLM_EXCLUSION_ZONES_AutCon2027\05_code\partG\t1.blend")
print("DONE")
