"""Solune One - final model, materials and light (design concept, not a real product).

Rig, pivots, proportions, timings and the camera move come unchanged from build_scenes.py: this file
only swaps the low-poly parts for final ones (class Final overrides the part builders of Build) and
renders with Cycles on a transparent background. No logo, no text, no glow (the page does that).

    B="/Applications/Blender 5.2.app/Contents/MacOS/Blender"
    $B -b --factory-startup -P blender/build_final.py                    build, save blender/solune_final.blend
    $B -b --factory-startup -P blender/build_final.py -- --check         collision check of the final parts
    $B -b --factory-startup -P blender/build_final.py -- --test          4 stills to docs/screenshots/final_test_N.png
    $B -b --factory-startup -P blender/build_final.py -- --render main s5 s5m [--every 2] [--samples 192] [--noise 0.02]
    $B -b --factory-startup -P blender/build_final.py -- --render main --shadow     shadow pass (shadow catcher only)
    $B -b --factory-startup -P blender/build_final.py -- --bento         3 close-ups for the Specs tiles
Frames go to .render/final/<scene>/NNNN.png (shadow: main_shadow). Finished frames are skipped, so
every render call can be stopped and started again. blender/render_final.sh runs the whole film.
"""
import json
import math
import os
import sys
import time
from itertools import takewhile

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_scenes as bs  # noqa: E402
from build_scenes import (BOW_H, CREAM, CUP_X, FLOOR, FORK_R, KNOB_R, LEG, MARIGOLD,  # noqa: E402
                          ORANGE, PAD, ROOT, STRAP_W, T_SOLO, T_TURN, lin, node, rad)

HDRI = os.path.join(ROOT, "blender", "hdri", "studio_small_09_4k.exr")
OUT = os.path.join(ROOT, ".render", "final")
TAU = 2 * math.pi


def arg(name, default):
    a = sys.argv
    return type(default)(a[a.index(name) + 1]) if name in a else default


# -- materials (shared by all scenes) ----------------------------------------
_mats, _meshes = {}, {}


def _new(name, **inputs):
    m = bpy.data.materials.new(name)
    if not m.node_tree:
        m.use_nodes = True
    b = node(m.node_tree, "BSDF_PRINCIPLED")
    for k, v in inputs.items():
        b.inputs[k].default_value = v
    return m.node_tree, b


def _bump(nt, b, height, strength, distance=0.0002):
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = strength, distance
    nt.links.new(height, bump.inputs["Height"])
    nt.links.new(bump.outputs[0], b.inputs["Normal"])
    return bump


def _alu(name, radial):
    """Brushed aluminium. radial: brush marks run around the object's Y axis (grille, knobs, and
    lengthwise on the bows, which arc around Y); otherwise straight along the object's Z (slider legs)."""
    nt, b = _new(name, **{"Base Color": (0.90, 0.905, 0.91, 1), "Metallic": 1.0, "Roughness": 0.30, "Anisotropic": 0.7})
    N, L = nt.nodes.new, nt.links.new
    co = N("ShaderNodeTexCoord").outputs["Object"]
    noise = N("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = 1.0, 3.0
    fine, slow = 2600.0, 9.0  # across the marks about 0.4 mm, along them nearly constant
    if radial:
        tan = N("ShaderNodeTangent")
        tan.direction_type, tan.axis = "RADIAL", "Y"
        L(tan.outputs[0], b.inputs["Tangent"])
        flat = N("ShaderNodeVectorMath"); flat.operation = "MULTIPLY"; flat.inputs[1].default_value = (1, 0, 1)
        L(co, flat.inputs[0])
        unit = N("ShaderNodeVectorMath"); unit.operation = "NORMALIZE"; L(flat.outputs[0], unit.inputs[0])
        around = N("ShaderNodeVectorMath"); around.operation = "MULTIPLY"; around.inputs[1].default_value = (slow,) * 3
        L(unit.outputs[0], around.inputs[0])
        along = N("ShaderNodeVectorMath"); along.operation = "MULTIPLY"; along.inputs[1].default_value = (0, fine, 0)
        L(co, along.inputs[0])
        vec = N("ShaderNodeVectorMath"); vec.operation = "ADD"
        L(around.outputs[0], vec.inputs[0]); L(along.outputs[0], vec.inputs[1])
        r = N("ShaderNodeVectorMath"); r.operation = "LENGTH"; L(flat.outputs[0], r.inputs[0])
        w = N("ShaderNodeMath"); w.operation = "MULTIPLY"; w.inputs[1].default_value = fine
        L(r.outputs["Value"], w.inputs[0])
        noise.noise_dimensions = "4D"  # angle as (cos, sin): no seam
        L(vec.outputs[0], noise.inputs["Vector"]); L(w.outputs[0], noise.inputs["W"])
    else:
        z = N("ShaderNodeCombineXYZ"); z.inputs[2].default_value = 1
        tr = N("ShaderNodeVectorTransform"); tr.vector_type, tr.convert_from, tr.convert_to = "VECTOR", "OBJECT", "WORLD"
        L(z.outputs[0], tr.inputs[0]); L(tr.outputs[0], b.inputs["Tangent"])
        mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (fine, fine, slow)
        L(co, mp.inputs[0]); L(mp.outputs[0], noise.inputs["Vector"])
    _bump(nt, b, noise.outputs[0], 0.04)
    rough = N("ShaderNodeMath"); rough.operation = "MULTIPLY_ADD"
    rough.inputs[1].default_value, rough.inputs[2].default_value = 0.08, 0.27
    L(noise.outputs[0], rough.inputs[0]); L(rough.outputs[0], b.inputs["Roughness"])
    return nt


def _fabric(name, hex_, cell, strength, sheen, grey=None):
    """Knit / woven cloth: small raised cells as bump, darker between them."""
    col = lin(hex_) if hex_ else (grey, grey, grey, 1)
    nt, b = _new(name, **{"Base Color": col, "Roughness": 0.9, "Sheen Weight": sheen, "Sheen Roughness": 0.5,
                          "Sheen Tint": [min(1, c * 1.6 + 0.05) for c in col[:3]] + [1]})
    N, L = nt.nodes.new, nt.links.new
    vor = N("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 1 / cell
    L(N("ShaderNodeTexCoord").outputs["Object"], vor.inputs["Vector"])
    _bump(nt, b, vor.outputs["Distance"], strength, 0.0004).invert = True
    val = N("ShaderNodeMath"); val.operation = "MULTIPLY_ADD"
    val.inputs[1].default_value, val.inputs[2].default_value = -0.45, 1.08
    L(vor.outputs["Distance"], val.inputs[0])
    hsv = N("ShaderNodeHueSaturation"); hsv.inputs["Color"].default_value = col
    L(val.outputs[0], hsv.inputs["Value"]); L(hsv.outputs[0], b.inputs["Base Color"])
    return nt


MATS = {
    "Aluminium": lambda n: _alu(n, True),
    "AluZ": lambda n: _alu(n, False),
    "Shell": lambda n: _new(n, **{"Base Color": lin(CREAM), "Roughness": 0.45, "Coat Weight": 0.3, "Coat Roughness": 0.2})[0],
    "Marigold": lambda n: _new(n, **{"Base Color": lin(MARIGOLD), "Metallic": 1.0, "Roughness": 0.3})[0],
    "Cushion": lambda n: _fabric(n, ORANGE, 0.0006, 0.45, 0.6),
    "Pad": lambda n: _fabric(n, PAD, 0.0004, 0.25, 0.3),
    "Fleece": lambda n: _fabric(n, None, 0.0005, 0.3, 0.2, grey=0.012),
    "Rubber": lambda n: _new(n, **{"Base Color": (0.035, 0.035, 0.037, 1), "Roughness": 0.8})[0],
    "Basket": lambda n: _new(n, **{"Base Color": (0.46, 0.47, 0.49, 1), "Metallic": 1.0, "Roughness": 0.36})[0],  # stamped steel frame
    "Membrane": lambda n: _new(n, **{"Base Color": (0.03, 0.03, 0.033, 1), "Roughness": 0.42, "Coat Weight": 0.3, "Coat Roughness": 0.3})[0],
    "Battery": lambda n: _new(n, **{"Base Color": (0.045, 0.047, 0.052, 1), "Roughness": 0.42, "Coat Weight": 0.25, "Coat Roughness": 0.35})[0],  # shrink-wrapped cell
    "PCB": lambda n: _new(n, **{"Base Color": (0.012, 0.05, 0.03, 1), "Roughness": 0.5, "Coat Weight": 0.4})[0],
    "Chip": lambda n: _new(n, **{"Base Color": (0.7, 0.71, 0.73, 1), "Metallic": 1.0, "Roughness": 0.3})[0],
    "Plug": lambda n: _new(n, **{"Base Color": lin(CREAM), "Roughness": 0.5})[0],
    "Tape": lambda n: _new(n, **{"Base Color": lin("C98A1A"), "Roughness": 0.35})[0],
}


def M(name):
    if name not in _mats:
        MATS[name](f"Solune_{name}")
        _mats[name] = bpy.data.materials[f"Solune_{name}"]
    return _mats[name]


# -- geometry helpers --------------------------------------------------------
def fillet(pts, n=4):
    """Closed polygon of (r, y, corner radius) -> polygon with rounded corners."""
    out = []
    for i, (r, y, cr) in enumerate(pts):
        p = Vector((r, y))
        if not cr:
            out.append(p)
            continue
        d1, d2 = Vector(pts[i - 1][:2]) - p, Vector(pts[(i + 1) % len(pts)][:2]) - p
        t = min(cr / math.tan(d1.angle(d2) / 2), d1.length * 0.45, d2.length * 0.45)
        a, c = p + d1.normalized() * t, p + d2.normalized() * t
        out += [(1 - s) ** 2 * a + 2 * s * (1 - s) * p + s * s * c for s in (k / n for k in range(n + 1))]
    return out


def rrect(n0, n1, y0, y1, cr):
    return fillet([(n0, y0, cr), (n1, y0, cr), (n1, y1, cr), (n0, y1, cr)])


def lathe_bm(profile, seg=128, closed=True):
    """Profile of (r, y) turned around the Y axis; points on the axis become poles."""
    bm = bmesh.new()
    rings = []
    for r, y in profile:
        if r < 1e-7:
            rings.append([bm.verts.new((0, y, 0))])
        else:
            rings.append([bm.verts.new((r * math.cos(TAU * k / seg), y, r * math.sin(TAU * k / seg))) for k in range(seg)])
    for i in range(len(rings) if closed else len(rings) - 1):
        a, b = rings[i], rings[(i + 1) % len(rings)]
        for k in range(seg):
            j = (k + 1) % seg
            if len(a) > 1 and len(b) > 1:
                bm.faces.new((a[k], a[j], b[j], b[k]))
            elif len(a) > 1:
                bm.faces.new((a[k], a[j], b[0]))
            elif len(b) > 1:
                bm.faces.new((a[0], b[j], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def sweep_bm(centre, section, us):
    """Section of (offset along the normal, y) swept along centre(u) -> (point, normal) in the XZ plane."""
    bm = bmesh.new()
    loops = []
    for u in us:
        (px, pz), (nx, nz) = centre(u)
        loops.append([bm.verts.new((px + nx * n, y, pz + nz * n)) for n, y in section])
    k = len(section)
    for a, b in zip(loops, loops[1:]):
        for j in range(k):
            bm.faces.new((a[j], a[(j + 1) % k], b[(j + 1) % k], b[j]))
    bm.faces.new(loops[0])
    bm.faces.new(loops[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def ellipse(a, b):
    def centre(u):
        n = Vector((b * math.cos(u), a * math.sin(u))).normalized()
        return (a * math.cos(u), b * math.sin(u)), (n.x, n.y)
    return centre


GR, GSAG, GTHICK = 0.0373, 0.004, 0.0006  # grille: radius, height of the dome, sheet thickness


def grille_top(r):
    return 0.0142 + GSAG * (1 - (r / GR) ** 2)


def grille_mesh():
    """The speaker grille with real holes: about 1 mm holes on concentric rings 2 mm apart, smooth rim."""
    if "grille" in _meshes:
        return _meshes["grille"]
    n = 24
    top = [(GR * i / n, grille_top(GR * i / n)) for i in range(n + 1)]
    sheet = bpy.data.meshes.new("Solune_GrilleSheet")
    bm = lathe_bm(top + [(r, y - GTHICK) for r, y in reversed(top)], seg=128)
    bm.to_mesh(sheet); bm.free()
    bm = bmesh.new()
    holes = [(0.0, 0.0)]
    for k in range(1, 18):
        cnt = round(TAU * k)
        holes += [(0.002 * k * math.cos(a), 0.002 * k * math.sin(a)) for a in (TAU * (i + 0.5 * (k % 2)) / cnt for i in range(cnt))]
    for x, z in holes:
        bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.0005, radius2=0.0005, depth=0.012,
                              matrix=Matrix.Translation((x, 0.016, z)) @ Matrix.Rotation(rad(90), 4, "X"))
    drill = bpy.data.meshes.new("Solune_GrilleDrill")
    bm.to_mesh(drill); bm.free()
    col = bpy.context.scene.collection
    a, c = bpy.data.objects.new("tmp_sheet", sheet), bpy.data.objects.new("tmp_drill", drill)
    col.objects.link(a); col.objects.link(c)
    mod = a.modifiers.new("holes", "BOOLEAN")
    mod.operation, mod.object = "DIFFERENCE", c
    try:
        mod.solver = "MANIFOLD"
    except TypeError:
        mod.solver = "EXACT"
    me = bpy.data.meshes.new_from_object(a.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.name = "Solune_Grille"
    for ob in (a, c):
        bpy.data.objects.remove(ob)
    # exact normals of the dome on both faces, so the cut-up sheet shades as one smooth surface
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    normals = []
    for p in me.polygons:
        flat = abs(p.normal.y) > 0.7
        for vi in p.vertices:
            v = me.vertices[vi].co
            g = Vector((2 * GSAG * v.x / GR ** 2, 1, 2 * GSAG * v.z / GR ** 2)).normalized()
            normals.append((g if p.normal.y > 0 else -g) if flat else p.normal.copy())
    me.normals_split_custom_set(normals)
    print(f"@@ grille: {len(holes)} holes, {len(me.vertices)} vertices")
    _meshes["grille"] = me
    return me


# -- the final build ---------------------------------------------------------
Blocking = bs.Build  # main() swaps bs.Build for Final, so keep the original


class Final(Blocking):
    """Build with final parts. Everything the scenes key (pivots, legs, layers) keeps its name and place."""

    def __init__(self, sid, seconds, bg, transparent=False, frames=None):
        super().__init__(sid, seconds, bg, True, frames)
        sc = self.scene
        sc.render.engine = "CYCLES"
        c = sc.cycles
        c.device = "GPU"
        c.samples, c.use_adaptive_sampling, c.adaptive_threshold = 256, True, 0.01
        c.use_denoising, c.denoiser = True, "OPENIMAGEDENOISE"
        c.max_bounces, c.caustics_reflective, c.caustics_refractive = 8, False, False
        sc.render.film_transparent = True
        sc.render.image_settings.color_mode = "RGBA"
        sc.render.use_persistent_data = True
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = arg("--look", "AgX - Medium High Contrast")
        sc.view_settings.exposure = arg("--exposure", 0.0)

    def _world(self, hex_):
        """Studio HDRI for reflections and base light; the film is transparent, the camera never sees it."""
        w = bpy.data.worlds.new(self.sid.upper())
        if not w.node_tree:
            w.use_nodes = True
        nt = w.node_tree
        back = node(nt, "BACKGROUND")
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(HDRI, check_existing=True)
        self.hdri_map = nt.nodes.new("ShaderNodeMapping")
        nt.links.new(nt.nodes.new("ShaderNodeTexCoord").outputs["Generated"], self.hdri_map.inputs[0])
        nt.links.new(self.hdri_map.outputs[0], env.inputs[0])
        lift = nt.nodes.new("ShaderNodeMix")  # a grey floor under the HDRI: brushed metal never mirrors pure black
        lift.data_type, lift.blend_type = "RGBA", "ADD"
        lift.inputs["Factor"].default_value = 1.0
        g = arg("--floor", 0.1)
        lift.inputs["B"].default_value = (g, g, g, 1)
        cap = nt.nodes.new("ShaderNodeVectorMath")  # the HDRI's softboxes are capped, or a grille facing one burns out
        cap.operation = "MINIMUM"
        cap.inputs[1].default_value = (arg("--cap", 3.0),) * 3
        nt.links.new(env.outputs[0], cap.inputs[0])
        nt.links.new(cap.outputs[0], lift.inputs["A"])
        nt.links.new(lift.outputs["Result"], back.inputs["Color"])
        back.inputs["Strength"].default_value = arg("--hdri", 0.35)
        self.hdri_map.inputs["Rotation"].default_value[2] = rad(arg("--hdri-rot", 20.0))
        self.scene.world = w
        unused = nt.nodes.new("ShaderNodeBackground")  # the blocking keys ambient and background: keys land here
        self.bg, self.ambient = unused.inputs["Color"], unused.inputs["Strength"]

    def mat(self, name, grey=None, hex_=None, rough=0.75):
        return M(name) if name in MATS else super().mat(name, grey, hex_, rough)

    def pulse(self, *times):
        pass  # no glow in the render: the page pulses the rings in CSS

    def light(self, name, kind, energy, loc, rot, **kw):
        """Lights the blocking scenes ask for are made but not linked: the studio rig replaces them."""
        d = bpy.data.lights.new(f"{self.sid}_unused_{name}", kind)
        return bpy.data.objects.new(d.name, d)

    def light_setup(self, dark):
        """One studio rig for light and dark pages: big soft key from the upper left, hard rim from
        behind, weak fill from the right. It rides with the product when that is set down."""
        self.spot = self.light("Spot", "SPOT", 0, None, None)
        self.sun = self.light("Sun", "SUN", 0, None, None)
        rig = self.empty("LightRig", getattr(self, "root", None))
        k = arg("--light", 0.22)
        for name, energy, loc, size in (("Key", 34 * k, (-0.55, -0.60, 0.62), 1.6),
                                        ("Rim", arg("--rim", 22.0) * k, (0.30, 0.62, 0.42), 0.20),
                                        ("RimLeft", 9 * k, (-0.50, 0.50, 0.15), 0.25),
                                        ("Fill", arg("--fill", 12.0) * k, (0.80, -0.40, 0.10), 1.3),
                                        ("Top", 14 * k, (0.10, 0.05, 0.85), 1.5),
                                        ("Streak", arg("--streak", 6.0) * k, (0.45, -0.85, 0.35), 0.22)):  # a small box: streaks on the brushed faces
            ob = Blocking.light(self, name, "AREA", energy, loc, (0, 0, 0), size=size)
            ob.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
            ob.parent = rig
            ob.data.color = (1.0, 0.95, 0.88) if name == "Key" else (1, 1, 1)  # a warm key keeps the chalk white creamy

    # -- parts ---------------------------------------------------------------
    def done(self, ob):
        ob.modifiers.new("normals", "WEIGHTED_NORMAL").keep_sharp = False
        return ob

    def lathe(self, name, profile, mat, parent, y0=0.0, seg=128, closed=True):
        """Profile in the cup's coordinates; the object sits at y0 like its blocking part did."""
        return self.done(self.mesh(name, lathe_bm([(r, y - y0) for r, y in profile], seg, closed), M(mat), parent, (0, y0, 0), smooth=True))

    def box(self, name, size, mat, parent=None, loc=(0, 0, 0)):
        """Rounded box. The slider legs have unit height and are scaled by their keys."""
        sx, sy, sz = size
        leg = sz == 1
        sz = LEG if leg else sz
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((sx, sy, sz, 1)))
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(0.0007, 0.3 * min(sx, sy, sz)), segments=3, profile=0.5, affect="EDGES")
        if leg:
            bmesh.ops.scale(bm, vec=(1, 1, 1 / LEG), verts=bm.verts[:])
        if mat == M("Aluminium") and max(sx, sy) < sz or leg:
            mat = M("AluZ")  # brushed lengthwise
        return self.done(self.mesh(name, bm, mat, parent, loc, smooth=True))

    def driver(self, name, parent, R, front, face, y0):
        """Speaker driver: metal basket with magnet, dark membrane with surround and dust cap.
        front: y of the front plane; face: -1 plays towards the ear (-Y), +1 outwards."""
        def y(s):
            return front - face * s
        basket = [(0, 0.0070, 0), (0.40 * R, 0.0070, 0.0006), (0.40 * R, 0.0048, 0.0003), (0.70 * R, 0.0040, 0.0004),
                  (0.93 * R, 0.0018, 0.0004), (R, 0.0018, 0.0004), (R, 0, 0.0004), (0.80 * R, 0, 0.0002),
                  (0.80 * R, 0.0012, 0), (0, 0.0012, 0)]
        cone = [(0.80, 0.0004), (0.78, -0.0004), (0.75, -0.0009), (0.71, -0.0010), (0.67, -0.0006), (0.65, 0.0001),
                (0.60, 0.0003), (0.31, 0.0011), (0.28, 0.0007), (0.24, -0.0003), (0.17, -0.0010), (0.09, -0.0013), (0, -0.0014)]
        ya, yb = sorted((y(0.0005), y(0.0013)))  # voice-coil ring where cone and dust cap meet, behind the front plane
        return [self.lathe(name, [(p.x, y(p.y)) for p in fillet(basket)], "Basket", parent, y0, seg=96),
                self.lathe(f"{name}Cone", [(r * R, y(s)) for r, s in cone], "Membrane", parent, y0, seg=96, closed=False),
                self.lathe(f"{name}Coil", rrect(0.275 * R, 0.33 * R, ya, yb, 0.00015), "Marigold", parent, y0, seg=96)]

    def cup(self, name, parent):
        """One ear cup, final parts. Same axis, envelope and layer order as the blocking cup:
        inner side (cushion, Solo driver) faces local -Y, the speaker grille faces +Y."""
        pivot = self.empty(name, parent)
        # cushion: a plump knit ring with shallow folds on the inner edge
        bm = bmesh.new()
        seg, sub = 160, 32
        rows = []
        for i in range(seg):
            th = TAU * i / seg
            fold = (0.5 + 0.5 * math.sin(17 * th + 1.5 * math.sin(3 * th))) ** 2
            row = []
            for j in range(sub):
                ct, st = math.cos(TAU * j / sub), math.sin(TAU * j / sub)
                d = 0.00045 * max(0, -ct) ** 2 * fold
                r = 0.027 + (0.0128 - d) * ct
                row.append(bm.verts.new((r * math.cos(th), (0.0118 - 0.3 * d) * st, r * math.sin(th))))
            rows.append(row)
        for i in range(seg):
            for j in range(sub):
                a, b = rows[i], rows[(i + 1) % seg]
                bm.faces.new((a[j], a[(j + 1) % sub], b[(j + 1) % sub], b[j]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        cushion = self.done(self.mesh(f"{name}_Cushion", bm, M("Cushion"), pivot, (0, -0.024, 0), smooth=True))
        E = [(0.028 + 0.018 * math.cos(rad(t)), 0.017 * math.sin(rad(t)), 0) for t in range(46, -55, -4)]
        shell = fillet([(0.0398, 0.0128, 0.0006)] + E + [  # bulbous outside, then the ear side ...
            (0.0380, -0.0141, 0.0008), (0.0300, -0.0141, 0.0005), (0.0300, -0.0080, 0.0004), (0.0130, -0.0080, 0.0004),
            (0.0130, -0.0060, 0.0004), (0.0345, -0.0060, 0.0006), (0.0345, 0.0122, 0), (0.0352, 0.0128, 0),  # ... the cavity ...
            (0.0389, 0.0128, 0), (0.0389, 0.0122, 0), (0.03915, 0.0122, 0), (0.03915, 0.0128, 0)])  # ... and the parting groove
        ring = rrect(0.0371, 0.0387, 0.0127, 0.0147, 0.0004)
        fleece = [(GR * 0.94 * i / 12, grille_top(GR * 0.94 * i / 12) - 0.0018) for i in range(13)]
        grille = self.done(self.link(bpy.data.objects.new(f"{self.sid}_{name}_Grille", grille_mesh()), pivot))
        grille.data.materials.clear()
        grille.data.materials.append(M("Aluminium"))
        layers = [  # inner -> outer; each entry is one layer of the exploded view, main part first
            [cushion, self.lathe(f"{name}_CushionScrim", [(0, -0.0172), (0.0140, -0.0172), (0.0175, -0.0160), (0.0200, -0.0135)], "Fleece", pivot, -0.024, closed=False)],
            self.driver(f"{name}_DriverSolo", pivot, 0.028, -0.0155, -1, -0.012),
            [self.lathe(f"{name}_Shell", shell, "Shell", pivot)],
            # battery: wrapped cell, tape band, protection board with two parts and the plug. Same 36 x 7 x 50 mm envelope
            [self.box(f"{name}_Battery", (0.036, 0.0066, 0.043), M("Battery"), pivot, (0, -0.002, -0.0035)),
             self.box(f"{name}_BatteryTab", (0.0362, 0.0068, 0.005), M("Tape"), pivot, (0, -0.002, 0.0125)),
             self.box(f"{name}_BatteryPCB", (0.030, 0.0016, 0.0056), M("PCB"), pivot, (0, -0.002, 0.0212)),
             self.box(f"{name}_BatteryPlug", (0.006, 0.0036, 0.004), M("Plug"), pivot, (0.009, -0.002, 0.0216)),
             self.box(f"{name}_BatteryChipA", (0.004, 0.003, 0.003), M("Chip"), pivot, (-0.010, -0.002, 0.0212)),
             self.box(f"{name}_BatteryChipB", (0.004, 0.003, 0.003), M("Chip"), pivot, (-0.003, -0.002, 0.0212))],
            self.driver(f"{name}_DriverRoom", pivot, 0.032, 0.0105, 1, 0.007),
            [grille, self.lathe(f"{name}_GrilleRing", ring, "Marigold", pivot, 0.0145),
             self.lathe(f"{name}_GrilleFleece", fleece, "Fleece", pivot, 0.014, closed=False)],
        ]
        return pivot, layers

    def strap(self, name, parent):
        """Headband bow: brushed aluminium band, soft cream lining on the inside."""
        hold = self.empty(name, parent)
        bow = ellipse(CUP_X, BOW_H)
        us = [math.pi * i / 72 for i in range(73)]
        self.done(self.mesh(f"{name}_Shell", sweep_bm(bow, rrect(-0.0010, 0.0012, -STRAP_W, STRAP_W, 0.0008), us), M("Aluminium"), hold, smooth=True))
        self.done(self.mesh(f"{name}_Pad", sweep_bm(bow, rrect(-0.0045, -0.0008, -0.0125, 0.0125, 0.0016), us[3:-3]), M("Pad"), hold, smooth=True))
        return hold

    def knob(self, name, parent, loc, axis="X"):
        """Joint knob: turned aluminium, fine chamfer."""
        prof = fillet([(0, -0.008, 0), (KNOB_R, -0.008, 0.0008), (KNOB_R, 0.008, 0.0008), (0, 0.008, 0)], n=3)
        k = self.done(self.mesh(name, lathe_bm(prof, 64), M("Aluminium"), parent, loc, smooth=True))
        if axis == "X":
            k.rotation_euler.z = rad(90)
        return k

    def fork(self, name, parent):
        """Slim fork over the top of a cup with a round pivot boss at each side."""
        us = [math.pi * i / 64 for i in range(65)]
        parts = [self.done(self.mesh(f"{name}_Ring", sweep_bm(ellipse(FORK_R, FORK_R), rrect(-0.0013, 0.0013, -0.0028, 0.0028, 0.001), us),
                                     M("Aluminium"), parent, smooth=True))]
        pin = fillet([(0, -0.0025, 0), (0.0022, -0.0025, 0.0003), (0.0022, 0.0006, 0), (0.0034, 0.0006, 0.0003),
                      (0.0034, 0.0040, 0.0007), (0, 0.0040, 0)], n=3)
        for sx in (-1, 1):
            p = self.done(self.mesh(f"{name}_Pin{sx}", lathe_bm(pin, 48), M("Aluminium"), parent, (sx * 0.049, 0, 0), smooth=True))
            p.rotation_euler.z = -sx * rad(90)  # the boss points outwards
            parts.append(p)
        return parts


def final_main():
    """The continuous move with the final product. Table and props stay as collision partners but do
    not render; a shadow catcher at table height is rendered as its own pass (--shadow)."""
    b = bs.journey()
    sc = b.scene
    props = bpy.data.collections.new("main_Props")
    props.hide_render = True
    catch = bpy.data.collections.new("main_Catcher")
    catch.hide_render = True
    for col in (props, catch):
        sc.collection.children.link(col)
    for ob in b.props:
        sc.collection.objects.unlink(ob)
        props.objects.link(ob)
    plane = Blocking.disc(b, "ShadowCatcher", 1.5, 0.001, Blocking.mat(b, "Catcher", 0.5), loc=(0, 0, -FLOOR - 0.0005), axis="Z", seg=64)
    plane.is_shadow_catcher = True
    sc.collection.objects.unlink(plane)
    catch.objects.link(plane)
    b.catcher = catch
    # S1: the light wanders once from left to right - here the studio reflections turn a little
    rot = b.hdri_map.inputs["Rotation"]
    for t, deg in ((0, -22), (T_SOLO, 22)):
        rot.default_value[2] = rad(arg("--hdri-rot", 20.0) + deg)
        rot.keyframe_insert("default_value", index=2, frame=b.f(t))
    return b


def ring_anchors(b):
    """Where the two marigold rings sit in the frame when the product has been set down (end of
    The Turn): the page pulses them there in CSS. x, y, rx, ry as fractions of the frame."""
    from bpy_extras.object_utils import world_to_camera_view as view
    sc = b.scene
    bpy.context.window.scene = sc
    sc.frame_set(round(b.f(T_TURN + 7.55)))
    bpy.context.view_layer.update()
    out = []
    for _, pivot in sorted(b.cups, key=lambda c: -c[0]):  # left in the picture first (the cups face the camera)
        c, px, pz = (view(sc, b.cam, pivot.matrix_world @ Vector(v)) for v in ((0, 0.0137, 0), (0.0379, 0.0137, 0), (0, 0.0137, 0.0379)))
        out.append({"x": round(c.x, 4), "y": round(1 - c.y, 4), "rx": round(abs(px.x - c.x), 4), "ry": round(abs(pz.y - c.y), 4)})
    json.dump(out, open(os.path.join(ROOT, "src", "ring-anchors.json"), "w"), indent=1)
    sc.frame_set(1)


def bento(b, samples, noise):
    """Three close-ups for the Specs tiles: .render/final/bento/<name>.png, transparent, 1344x752."""
    sc = b.scene
    bpy.context.window.scene = sc
    sc.frame_set(1)
    cd = bpy.data.cameras.new("bento")
    cam = b.link(bpy.data.objects.new("bento", cd))
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = 1344, 752
    sc.cycles.samples, sc.cycles.adaptive_threshold = samples, noise
    z = b.root.location.z
    for name, target, az, el, dist, lens in (("grille", (0.045, 0, z + 0.012), 62, 6, 0.62, 85),
                                             ("front", (0, 0, z + 0.046), 0, 2, 0.95, 85),
                                             ("cushion", (-0.035, 0, z + 0.005), 38, 4, 0.42, 85)):
        d = Vector((math.sin(rad(az)) * math.cos(rad(el)), -math.cos(rad(az)) * math.cos(rad(el)), math.sin(rad(el))))
        cam.location, cam.rotation_euler, cd.lens = Vector(target) + d * dist, (-d).to_track_quat("-Z", "Y").to_euler(), lens
        sc.render.filepath = os.path.join(OUT, "bento", f"{name}.png")
        bpy.ops.render.render(write_still=True, scene=sc.name)
        print(f"@@ bento {name}", flush=True)


def colours(b, samples, noise):
    """The two colourways for the Colours section: .render/final/colours/<name>.png, transparent, 2400x1800."""
    sc = b.scene
    bpy.context.window.scene = sc
    sc.frame_set(1)
    cd = bpy.data.cameras.new("colours")
    cam = b.link(bpy.data.objects.new("colours", cd))
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = 2400, 1800
    sc.cycles.samples, sc.cycles.adaptive_threshold = samples, noise
    z = b.root.location.z
    d = Vector((math.sin(rad(24)) * math.cos(rad(4)), -math.cos(rad(24)) * math.cos(rad(4)), math.sin(rad(4))))
    cam.location, cam.rotation_euler, cd.lens = Vector((0, 0, z + 0.03)) + d * 1.0, (-d).to_track_quat("-Z", "Y").to_euler(), 85
    bsdf = next(n for n in M("Shell").node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    for name, col in (("chalk", None), ("graphite", (0.036, 0.036, 0.04, 1))):
        if col:
            bsdf.inputs["Base Color"].default_value = col
        sc.render.filepath = os.path.join(OUT, "colours", f"{name}.png")
        bpy.ops.render.render(write_still=True, scene=sc.name)
        print(f"@@ colours {name}", flush=True)


def spin(b, samples, noise, steps=72):
    """Turntable of both colourways for the Colours section: .render/final/spin/<name>/NNNN.png, transparent,
    1120x1200, same framing as colours(). The product turns about its own axis, the lights stay. Resumable."""
    sc = b.scene
    bpy.context.window.scene = sc
    sc.frame_set(1)
    cd = bpy.data.cameras.new("spin")
    cam = b.link(bpy.data.objects.new("spin", cd))
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = 1120, 1200
    cd.sensor_fit, cd.sensor_width = "HORIZONTAL", 36 * 1400 / 2400  # the crop colours() takes from its 2400 px frame
    sc.cycles.samples, sc.cycles.adaptive_threshold = samples, noise
    z = b.root.location.z
    d = Vector((math.sin(rad(24)) * math.cos(rad(4)), -math.cos(rad(24)) * math.cos(rad(4)), math.sin(rad(4))))
    cam.location, cam.rotation_euler, cd.lens = Vector((0, 0, z + 0.03)) + d * 1.0, (-d).to_track_quat("-Z", "Y").to_euler(), 85
    rig = bpy.data.objects[f"{b.sid}_LightRig"]
    bsdf = next(n for n in M("Shell").node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    for name, col in (("chalk", None), ("graphite", (0.036, 0.036, 0.04, 1))):
        if col:
            bsdf.inputs["Base Color"].default_value = col
        out = os.path.join(OUT, "spin", name)
        os.makedirs(out, exist_ok=True)
        for i in range(steps):
            path = os.path.join(out, f"{i + 1:04d}.png")
            if os.path.exists(path):
                continue
            b.root.rotation_euler.z, rig.rotation_euler.z = math.tau * i / steps, -math.tau * i / steps
            sc.render.filepath = os.path.join(out, f"tmp_{i + 1:04d}.png")
            bpy.ops.render.render(write_still=True, scene=sc.name)
            os.replace(sc.render.filepath, path)
            print(f"@@ spin {name} {i + 1:04d}", flush=True)
    b.root.rotation_euler.z = rig.rotation_euler.z = 0


def render(b, frames, out, samples, noise):
    sc = b.scene
    bpy.context.window.scene = sc
    sc.cycles.samples, sc.cycles.adaptive_threshold = samples, noise
    sc.render.resolution_percentage = arg("--scale", 100)
    os.makedirs(out, exist_ok=True)
    for fr in frames:
        path = os.path.join(out, f"{fr:04d}.png")
        if os.path.exists(path):
            continue
        t = time.time()
        sc.frame_set(fr)
        sc.render.filepath = os.path.join(out, f"tmp_{fr:04d}.png")  # a stopped job leaves no half-written frame
        bpy.ops.render.render(write_still=True, scene=sc.name)
        os.replace(sc.render.filepath, path)
        print(f"@@ {os.path.basename(out)} {fr:04d} {time.time() - t:.1f} s", flush=True)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    bpy.ops.wm.read_factory_settings(use_empty=True)
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "METAL"
        print(f"@@ cycles device {d.type} {d.name}: {'on' if d.use else 'off'}")
    bs.Build = Final  # journey() and s5() now build with the final parts
    builds = {b.sid: b for b in (final_main(), bs.s5(), bs.s5("s5m", upright=True))}
    path = os.path.join(ROOT, "blender", "solune_final.blend")
    bpy.context.window.scene = builds["main"].scene
    if not {"--test", "--render", "--bento", "--colours", "--spin"} & set(args):  # render jobs may run side by side: they do not write the file
        bpy.ops.wm.save_as_mainfile(filepath=path)
        for img in bpy.data.images:
            if img.filepath:
                img.filepath = bpy.path.relpath(img.filepath)  # the folder moves between machines
        bpy.ops.wm.save_mainfile()
        print(f"@@ saved {path}: {len(bpy.data.objects)} objects, {len(bpy.data.materials)} materials, "
              f"{sum(len(m.polygons) for m in bpy.data.meshes)} faces")
        ring_anchors(builds["main"])
    samples, noise = arg("--samples", 256), arg("--noise", 0.01)
    if "--check" in args:
        bs.check(builds["main"])
    if "--bento" in args:
        bento(builds["main"], samples, noise)
    if "--colours" in args:
        colours(builds["main"], samples, noise)
    if "--spin" in args:
        spin(builds["main"], samples, noise, arg("--steps", 72))
    if "--test" in args:  # k2, k3, hero, Inside with all parts apart
        only = [int(a) for a in takewhile(str.isdigit, args[args.index("--test") + 1:])] or [1, 2, 3, 4]
        for n, (sid, fr) in enumerate((("main", 217), ("main", 409), ("main", 1), ("s5", 120)), 1):
            if n in only:
                tmp = os.path.join(OUT, "test", str(n))
                if os.path.exists(os.path.join(tmp, f"{fr:04d}.png")):
                    os.remove(os.path.join(tmp, f"{fr:04d}.png"))
                render(builds[sid], [fr], tmp, samples, noise)
                os.replace(os.path.join(tmp, f"{fr:04d}.png"), os.path.join(ROOT, "docs", "screenshots", f"final_test_{n}.png"))
    if "--render" in args:
        every = arg("--every", 1)
        out = arg("--out", OUT)  # e.g. .render/final4k together with --scale 200
        for sid in [a for a in args if a in builds]:
            b = builds[sid]
            frames = range(1, b.frames + 1, every)
            if "--shadow" in args:  # only the table shadow: the product casts it but the camera does not see it
                b.catcher.hide_render = False
                for ob in b.root.children_recursive:
                    ob.visible_camera = False
                first = round(b.f(T_TURN + 5.0))  # before that the table is far below the frame
                first += (first + 1) % 2  # odd, like the frames the website uses
                render(b, [f for f in range(first, b.frames + 1, every)], os.path.join(out, f"{sid}_shadow"), samples, noise)
            else:
                render(b, frames, os.path.join(out, sid), samples, noise)


main()
