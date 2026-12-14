"""Materials (Cycles/EEVEE node shaders) with an RGB that is also used for the Revit materials."""
import bpy

def _p(m):
    m.use_nodes = True
    return m.node_tree.nodes["Principled BSDF"], m.node_tree

def _bump(nt, bsdf, scale, strength, detail=4.0):
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail
    b = nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = strength; b.inputs["Distance"].default_value = 0.0005
    nt.links.new(n.outputs["Fac"], b.inputs["Height"]); nt.links.new(b.outputs["Normal"], bsdf.inputs["Normal"])

def mat(name, rgb, rough=0.6, metal=0.0, sheen=0.0, bump=None, emis=0.0, coat=0.0, ss=0.0, trans=0.0, alpha=1.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    b, nt = _p(m)
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if sheen: b.inputs["Sheen Weight"].default_value = sheen; b.inputs["Sheen Roughness"].default_value = 0.5
    if coat: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.08
    if emis: b.inputs["Emission Color"].default_value = (*rgb, 1); b.inputs["Emission Strength"].default_value = emis
    if ss:
        b.inputs["Subsurface Weight"].default_value = ss; b.inputs["Subsurface Radius"].default_value = (1.0, 0.45, 0.28)
        b.inputs["Subsurface Scale"].default_value = 0.012
    if trans: b.inputs["Transmission Weight"].default_value = trans; b.inputs["IOR"].default_value = 1.5
    if alpha < 1: b.inputs["Alpha"].default_value = alpha
    if bump: _bump(nt, b, *bump)
    m.diffuse_color = (*rgb, 1)
    m["revit_rgb"] = [int(round(255 * (c ** (1 / 2.2)))) for c in rgb]
    return m

def vest_mat(name, rgb, sheen=0.2, emis=0.10):
    """Hi-vis vest: fluorescent cloth with two horizontal and two vertical reflective tapes and a zip line,
    drawn from the rest-pose position attribute so the tapes stay put in every pose."""
    m = mat(name, rgb, rough=0.75, sheen=sheen, emis=emis, bump=(900.0, 0.12))
    b, nt = _p(m)
    attr = nt.nodes.new("ShaderNodeAttribute"); attr.attribute_name = "rest"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(attr.outputs["Vector"], sep.inputs[0])
    def band(src, lo, hi):
        a = nt.nodes.new("ShaderNodeMath"); a.operation = "GREATER_THAN"; a.inputs[1].default_value = lo; nt.links.new(src, a.inputs[0])
        c = nt.nodes.new("ShaderNodeMath"); c.operation = "LESS_THAN"; c.inputs[1].default_value = hi; nt.links.new(src, c.inputs[0])
        m_ = nt.nodes.new("ShaderNodeMath"); m_.operation = "MULTIPLY"; nt.links.new(a.outputs[0], m_.inputs[0]); nt.links.new(c.outputs[0], m_.inputs[1])
        return m_.outputs[0]
    def orr(x, y):
        m_ = nt.nodes.new("ShaderNodeMath"); m_.operation = "MAXIMUM"; nt.links.new(x, m_.inputs[0]); nt.links.new(y, m_.inputs[1]); return m_.outputs[0]
    absx = nt.nodes.new("ShaderNodeMath"); absx.operation = "ABSOLUTE"; nt.links.new(sep.outputs["X"], absx.inputs[0])
    tape = orr(orr(band(sep.outputs["Z"], 1.005, 1.055), band(sep.outputs["Z"], 1.125, 1.175)), band(absx.outputs[0], 0.072, 0.110))
    silver = nt.nodes.new("ShaderNodeBsdfPrincipled")
    silver.inputs["Base Color"].default_value = (0.50, 0.51, 0.53, 1); silver.inputs["Metallic"].default_value = 0.35
    silver.inputs["Roughness"].default_value = 0.45
    mix = nt.nodes.new("ShaderNodeMixShader")
    out = nt.nodes["Material Output"]
    nt.links.new(tape, mix.inputs[0]); nt.links.new(b.outputs[0], mix.inputs[1]); nt.links.new(silver.outputs[0], mix.inputs[2])
    # zip line at the front centre
    zipm = band(absx.outputs[0], -1.0, 0.004)
    front = nt.nodes.new("ShaderNodeMath"); front.operation = "LESS_THAN"; front.inputs[1].default_value = 0.0
    nt.links.new(sep.outputs["Y"], front.inputs[0])
    zm = nt.nodes.new("ShaderNodeMath"); zm.operation = "MULTIPLY"; nt.links.new(zipm, zm.inputs[0]); nt.links.new(front.outputs[0], zm.inputs[1])
    dark = nt.nodes.new("ShaderNodeBsdfPrincipled"); dark.inputs["Base Color"].default_value = (0.03, 0.03, 0.03, 1); dark.inputs["Roughness"].default_value = 0.5
    mix2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(zm.outputs[0], mix2.inputs[0]); nt.links.new(mix.outputs[0], mix2.inputs[1]); nt.links.new(dark.outputs[0], mix2.inputs[2])
    nt.links.new(mix2.outputs[0], out.inputs["Surface"])
    return m
TAPES = {"h1": (1.005, 1.055), "h2": (1.125, 1.175), "v": (0.072, 0.110)}

def eye_mat(name, centre):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    b, nt = _p(m)
    attr = nt.nodes.new("ShaderNodeAttribute"); attr.attribute_name = "rest"
    sub = nt.nodes.new("ShaderNodeVectorMath"); sub.operation = "SUBTRACT"; sub.inputs[1].default_value = centre
    nt.links.new(attr.outputs["Vector"], sub.inputs[0])
    nrm = nt.nodes.new("ShaderNodeVectorMath"); nrm.operation = "NORMALIZE"; nt.links.new(sub.outputs[0], nrm.inputs[0])
    dot = nt.nodes.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"; dot.inputs[1].default_value = (0, -1, 0)
    nt.links.new(nrm.outputs[0], dot.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); cr = ramp.color_ramp
    cr.elements[0].position = 0.90; cr.elements[0].color = (0.80, 0.77, 0.72, 1)
    e = cr.elements.new(0.925); e.color = (0.10, 0.055, 0.03, 1)
    e = cr.elements.new(0.975); e.color = (0.06, 0.035, 0.02, 1)
    cr.elements[-1].position = 0.982; cr.elements[-1].color = (0.005, 0.005, 0.005, 1)
    nt.links.new(dot.outputs["Value"], ramp.inputs[0]); nt.links.new(ramp.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.05; b.inputs["Coat Weight"].default_value = 1.0
    m.diffuse_color = (0.8, 0.77, 0.72, 1); m["revit_rgb"] = [230, 226, 218]
    return m

def materials(role):
    M = {
        "skin": mat("WK_Skin", (0.40, 0.235, 0.15), rough=0.5, ss=0.10, bump=(260.0, 0.06)),
        "hair": mat("WK_Hair", (0.018, 0.014, 0.012), rough=0.55, sheen=0.3),
        "jacket": mat("WK_Jacket_Navy", (0.018, 0.024, 0.045), rough=0.85, sheen=0.35, bump=(700.0, 0.10)),
        "trousers": mat("WK_Trousers_Navy", (0.022, 0.027, 0.048), rough=0.88, sheen=0.3, bump=(650.0, 0.12)),
        "glove": mat("WK_Glove_Grey", (0.40, 0.40, 0.38), rough=0.95, sheen=0.4, bump=(1400.0, 0.25)),
        "boot": mat("WK_Boot_Tan", (0.42, 0.25, 0.11), rough=0.78, sheen=0.25, bump=(500.0, 0.08)),
        "sole": mat("WK_Sole_Rubber", (0.045, 0.032, 0.024), rough=0.7),
        "helmet": mat("WK_Helmet_White", (0.82, 0.82, 0.80), rough=0.28, coat=0.6),
        "strap": mat("WK_Strap_Black", (0.02, 0.02, 0.02), rough=0.6),
        "frame": mat("WK_Frame_Black", (0.015, 0.015, 0.015), rough=0.3),
        "lens_clear": mat("WK_Lens_Clear", (0.92, 0.95, 0.96), rough=0.02, trans=1.0),
        "lens_dark": mat("WK_Lens_Dark", (0.012, 0.012, 0.014), rough=0.04, metal=0.4, coat=1.0),
        "baton_handle": mat("WK_Baton_Handle", (0.015, 0.015, 0.015), rough=0.4),
        "baton_light": mat("WK_Baton_Light", (1.0, 0.07, 0.0), rough=0.25, emis=1.3, trans=0.15),
        "print": mat("WK_Print_Black", (0.015, 0.015, 0.018), rough=0.5),
    }
    if role == 3:
        M["vest"] = vest_mat("WK_Vest_Orange", (1.0, 0.06, 0.0), sheen=0.0, emis=0.22)
    else:
        M["vest"] = vest_mat("WK_Vest_YellowGreen", (0.50, 1.0, 0.0))
    return M
