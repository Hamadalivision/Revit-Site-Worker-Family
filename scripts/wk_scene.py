"""Studio scene for renders: white cyclorama, soft key/fill/rim lights, cameras."""
import bpy, math
from mathutils import Vector

def studio(samples=64, res=(900, 1200), gpu=False):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.samples = samples; sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception: pass
    if gpu:
        try:
            prefs = bpy.context.preferences.addons["cycles"].preferences
            for t in ("OPTIX", "CUDA"):
                try:
                    prefs.compute_device_type = t; prefs.get_devices()
                    for d in prefs.devices: d.use = True
                    sc.cycles.device = "GPU"; break
                except Exception: continue
        except Exception as e: print("gpu", e)
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100
    try: sc.view_settings.view_transform = "Khronos PBR Neutral"
    except Exception: sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"; sc.view_settings.exposure = -0.45
    sc.cycles.max_bounces = 6
    w = bpy.data.worlds.get("W") or bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes.get("Background"); bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = 0.35
    # floor: shadow catcher keeps the pure white background with a soft contact shadow
    if "Floor" not in bpy.data.objects:
        bpy.ops.mesh.primitive_plane_add(size=40); f = bpy.context.object; f.name = "Floor"; f.is_shadow_catcher = True
    sc.render.film_transparent = True
    def light(name, typ, loc, energy, size, rot=None):
        L = bpy.data.objects.get(name)
        if not L:
            L = bpy.data.objects.new(name, bpy.data.lights.new(name, typ)); sc.collection.objects.link(L)
        L.location = loc; L.data.energy = energy
        if typ == "AREA": L.data.size = size
        d = Vector((0, 0, 1.0)) - Vector(loc)
        L.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    light("Key", "AREA", (-3.0, -4.0, 4.0), 700, 3.0)
    light("Fill", "AREA", (4.0, -3.0, 2.0), 220, 4.0)
    light("Rim", "AREA", (1.5, 4.5, 3.5), 450, 2.5)
    light("Top", "AREA", (0, 0, 6.0), 200, 4.0)
    cam = bpy.data.objects.get("Cam")
    if not cam:
        cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam)
    sc.camera = cam
    return cam

def shoot(cam, path, yaw_deg, target=(0, 0, 0.88), dist=6.0, height=1.1, lens=85, ortho=None):
    """yaw 0 = camera in front of the worker (worker faces -Y)."""
    a = math.radians(yaw_deg)
    cam.location = (target[0] + dist * math.sin(a), target[1] - dist * math.cos(a), height)
    d = Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if ortho: cam.data.type = "ORTHO"; cam.data.ortho_scale = ortho
    else: cam.data.type = "PERSP"; cam.data.lens = lens
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
