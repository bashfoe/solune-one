"""Solune One - low-poly blocking (design concept, not a real product).

Two Blender scenes:
  MAIN  S1-S4 (Hero, Solo, The Turn, Room) as ONE continuous camera move, 22 s, no cuts.
        Rendered with a transparent background; the page and render.sh supply the colour.
  S5    Inside, a deliberate cut: one ear cup coming apart along its axis (horizontal, desktop).
  S5M   the same, vertical, for phones in portrait.
Proportions, colours and details follow the concept images in assets/reference/.

Build and save the .blend:
    blender -b --factory-startup -P blender/build_scenes.py
Also render PNG frames (1920x1080, 24 fps) to .render/<scene>/:
    blender -b --factory-startup -P blender/build_scenes.py -- --render [main s5]
Collision check of the continuous move, frame by frame (exit code 1 on a hit):
    blender -b --factory-startup -P blender/build_scenes.py -- --check
Clean stills of the model as form references (assets/reference/blocking_*.png):
    blender -b --factory-startup -P blender/build_scenes.py -- --refs
Quick look (20 half-size stills per scene to .render/test/):
    blender -b --factory-startup -P blender/build_scenes.py -- --stills

blender/render.sh turns the PNG frames into the MP4 templates and the WebP sequences.
Units are metres. Front is -Y, up is +Z. Timings follow docs/storyboard.md.
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 24
LIGHT_BG, DARK_BG, MARIGOLD = "F5F5F7", "101012", "F2A20C"  # must match src/style.css
CUP_X, CUP_R = 0.055, 0.046  # cup centre from the middle, shell radius (proportions: assets/reference/)
# The joint, as on real headphones: a slim fork holds each cup at its two sides and swivels with it
# (the quarter turn). After the turn the fork pivots lie on the line through both cups, and band and
# forks fold around the cups about that line. The band itself turns flat about the knob line, and its
# two slider legs retract. Clearances are checked frame by frame with --check.
KNOB_R, STRAP_W, FOOT = 0.007, 0.014, 0.002  # knob radius, half width of the band, thickness of a rubber pad
FORK_R = 0.0515  # fork ring around the cup, just outside everything the cup sweeps
JOINT_Z = FORK_R + 0.002 + KNOB_R  # knob line above the cup axis
LEG, LEG_IN = 0.048, 0.002  # slider legs: pulled out in Solo, pushed in for Room
BOW_H = 0.030  # height of the bow itself; with the legs in, this is the depth of the base
FLOOR = JOINT_Z + STRAP_W + FOOT + 0.0005  # table top below the cup axis once the band lies flat as the base
CREAM, ORANGE, PAD = "E9E4DA", "D9731E", "B9B2A8"  # reference colours: shell, knit cushion, band lining
LENS = 38  # mm; visible width at distance d is about 0.95 d, the phone-safe middle 45 % about 0.43 d
rad = math.radians


def lin(hex_):
    """sRGB hex -> linear RGBA, so the rendered colour equals the CSS colour."""
    c = [int(hex_[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1.0]


def node(tree, type_):
    return next(n for n in tree.nodes if n.type == type_)  # by type: names are localized


class Build:
    """One Blender scene: its own copy of the model, materials, lights and camera."""

    def __init__(self, sid, seconds, bg, transparent=False, frames=None):
        self.sid, self.frames = sid, frames or round(seconds * FPS)
        self.seconds = seconds
        sc = self.scene = bpy.data.scenes.new(sid.upper())
        sc.render.fps = FPS
        sc.frame_start, sc.frame_end = 1, self.frames
        sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
        sc.render.film_transparent = transparent
        sc.render.image_settings.file_format = "PNG"
        sc.render.image_settings.color_mode = "RGBA" if transparent else "RGB"
        sc.render.filepath = os.path.join(ROOT, ".render", sid, "")
        try:
            sc.render.engine = "BLENDER_EEVEE"
        except TypeError:
            sc.render.engine = "BLENDER_EEVEE_NEXT"
        sc.eevee.taa_render_samples = 16
        try:
            sc.view_settings.view_transform = "Standard"  # no tone curve: background stays exact
        except TypeError as e:
            print("view transform:", e)
        self.mats = {}
        self._world(bg)

    # -- helpers -----------------------------------------------------------
    def f(self, t):
        """Seconds -> frame number (0 s = frame 1, full duration = last frame)."""
        return 1 + t / self.seconds * (self.frames - 1)

    def key(self, ob, path, t, value=None, index=-1):
        if value is not None:
            if index >= 0:
                getattr(ob, path)[index] = value
            else:
                setattr(ob, path, value)
        ob.keyframe_insert(path, frame=self.f(t), index=index)

    def link(self, ob, parent=None):
        self.scene.collection.objects.link(ob)
        ob.parent = parent
        return ob

    def empty(self, name, parent=None, loc=(0, 0, 0)):
        ob = bpy.data.objects.new(f"{self.sid}_{name}", None)
        ob.location = loc
        ob.empty_display_size = 0.02
        return self.link(ob, parent)

    def mat(self, name, grey=None, hex_=None, rough=0.75):
        if name not in self.mats:
            m = bpy.data.materials.new(f"{self.sid}_{name}")
            if not m.node_tree:
                m.use_nodes = True
            b = node(m.node_tree, "BSDF_PRINCIPLED")
            b.inputs["Base Color"].default_value = lin(hex_) if hex_ else (grey, grey, grey, 1)
            b.inputs["Roughness"].default_value = rough
            if hex_:
                b.inputs["Emission Color"].default_value = lin(hex_)
                b.inputs["Emission Strength"].default_value = 0.0
            self.mats[name] = m
        return self.mats[name]

    def mesh(self, name, bm_or_data, mat, parent=None, loc=(0, 0, 0), smooth=False):
        me = bpy.data.meshes.new(f"{self.sid}_{name}")
        if isinstance(bm_or_data, bmesh.types.BMesh):
            bm_or_data.to_mesh(me)
            bm_or_data.free()
        else:
            me.from_pydata(bm_or_data[0], [], bm_or_data[1])
        me.materials.append(mat)
        if smooth:
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        ob = bpy.data.objects.new(f"{self.sid}_{name}", me)
        ob.location = loc
        return self.link(ob, parent)

    def disc(self, name, r, depth, mat, parent=None, loc=(0, 0, 0), axis="Y", seg=16, r2=None):
        """Low-poly cylinder (or cone) along the given axis."""
        bm = bmesh.new()
        m = Matrix.Rotation(rad(90), 4, "X") if axis == "Y" else Matrix()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r,
                              radius2=r if r2 is None else r2, depth=depth, matrix=m)
        return self.mesh(name, bm, mat, parent, loc)

    def ring(self, name, R, r, mat, parent=None, loc=(0, 0, 0), arc=2 * math.pi, seg=16, sub=6, ry=None, smooth=True):
        """Torus around the Y axis; arc < 2 pi gives an open bow in the XZ plane (the headband)."""
        ry = r if ry is None else ry
        closed = arc >= 2 * math.pi - 1e-6
        n = seg if closed else seg + 1
        verts = [((R + r * math.cos(v)) * math.cos(u), ry * math.sin(v), (R + r * math.cos(v)) * math.sin(u))
                 for i in range(n) for u in [arc * i / seg]
                 for j in range(sub) for v in [2 * math.pi * j / sub]]
        faces = [(i * sub + j, i * sub + (j + 1) % sub, k * sub + (j + 1) % sub, k * sub + j)
                 for i in range(seg) for k in [(i + 1) % n] for j in range(sub)]
        return self.mesh(name, (verts, faces), mat, parent, loc, smooth=smooth)

    def dome(self, name, r, depth, mat, parent=None, loc=(0, 0, 0)):
        """Lens shape around the Y axis: a sphere flattened to the given depth."""
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=r,
                                  matrix=Matrix.Diagonal((1, depth / (2 * r), 1, 1)) @ Matrix.Rotation(rad(90), 4, "X"))
        return self.mesh(name, bm, mat, parent, loc, smooth=True)

    def box(self, name, size, mat, parent=None, loc=(0, 0, 0)):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((*size, 1)))
        return self.mesh(name, bm, mat, parent, loc)

    def _world(self, hex_):
        """Camera sees the flat background colour; lighting comes from a separate grey."""
        w = bpy.data.worlds.new(self.sid.upper())
        if not w.node_tree:
            w.use_nodes = True
        nt = w.node_tree
        seen = node(nt, "BACKGROUND")
        out = node(nt, "OUTPUT_WORLD")
        seen.inputs["Color"].default_value = lin(hex_)
        ambient = nt.nodes.new("ShaderNodeBackground")
        mix = nt.nodes.new("ShaderNodeMixShader")
        path = nt.nodes.new("ShaderNodeLightPath")
        nt.links.new(path.outputs["Is Camera Ray"], mix.inputs[0])
        nt.links.new(ambient.outputs[0], mix.inputs[1])
        nt.links.new(seen.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
        self.scene.world = w
        self.bg, self.ambient = seen.inputs["Color"], ambient.inputs["Strength"]
        ambient.inputs["Color"].default_value = (1, 1, 1, 1)
        self.ambient.default_value = 0.35 if hex_ == LIGHT_BG else 0.03

    def light(self, name, kind, energy, loc, rot, **kw):
        d = bpy.data.lights.new(f"{self.sid}_{name}", kind)
        d.energy = energy
        for k, v in kw.items():
            setattr(d, k, v)
        ob = bpy.data.objects.new(f"{self.sid}_{name}", d)
        ob.location, ob.rotation_euler = loc, [rad(a) for a in rot]
        return self.link(ob)

    def camera(self, target_z, dist, az=0, elev=0):
        """Rig empty at the target; azimuth = rig Z, elevation = rig -X, dolly = camera -Y."""
        self.rig = self.empty("CameraRig", loc=(0, 0, target_z))
        cd = bpy.data.cameras.new(f"{self.sid}_Camera")
        cd.lens, cd.clip_start, cd.clip_end = LENS, 0.01, 50
        self.cam = self.link(bpy.data.objects.new(f"{self.sid}_Camera", cd), self.rig)
        self.cam.rotation_euler = (rad(90), 0, 0)
        self.scene.camera = self.cam
        self.cam_key(0, dist, az, elev)

    def cam_key(self, t, dist=None, az=None, elev=None, target_z=None):
        if dist is not None:
            self.key(self.cam, "location", t, -dist, 1)
        if az is not None:
            self.key(self.rig, "rotation_euler", t, rad(az), 2)
        if elev is not None:
            self.key(self.rig, "rotation_euler", t, -rad(elev), 0)
        if target_z is not None:
            self.key(self.rig, "location", t, target_z, 2)

    # -- the product -------------------------------------------------------
    def cup(self, name, parent):
        """One ear cup. Inner side (cushion, Solo driver) faces local -Y, the speaker grille faces +Y (outside).
        Returns pivot and layers."""
        pivot = self.empty(name, parent)
        dark = self.mat("Driver", 0.05)
        alu = self.mat("Aluminium", 0.45, rough=0.35)
        layers = [  # inner -> outer; each entry is one layer of the exploded view
            [self.ring(f"{name}_Cushion", 0.027, 0.013, self.mat("Cushion", hex_=ORANGE, rough=0.9), pivot, (0, -0.024, 0), seg=28, sub=10, ry=0.012)],
            [self.disc(f"{name}_DriverSolo", 0.028, 0.007, dark, pivot, (0, -0.012, 0), seg=24),
             self.dome(f"{name}_DriverSoloCone", 0.012, 0.010, self.mat("Cone", 0.12, rough=0.4), pivot, (0, -0.015, 0))],
            [self.ring(f"{name}_Shell", 0.028, 0.018, self.mat("Shell", hex_=CREAM, rough=0.45), pivot, seg=32, sub=12, ry=0.017),
             self.disc(f"{name}_ShellBack", 0.030, 0.002, self.mat("Shell", hex_=CREAM, rough=0.45), pivot, (0, -0.007, 0), seg=24)],
            [self.box(f"{name}_Battery", (0.036, 0.007, 0.050), self.mat("Battery", 0.5, rough=0.3), pivot, (0, -0.002, 0)),
             self.box(f"{name}_BatteryTab", (0.036, 0.0072, 0.006), self.mat("Marigold", hex_=MARIGOLD, rough=0.6), pivot, (0, -0.002, 0.022))],
            [self.disc(f"{name}_DriverRoom", 0.032, 0.007, dark, pivot, (0, 0.007, 0), seg=24),
             self.dome(f"{name}_DriverRoomCone", 0.014, 0.010, self.mat("Cone", 0.12, rough=0.4), pivot, (0, 0.010, 0))],
            # the speaker grille: perforated aluminium (holes not modelled), slightly domed, thin marigold rim
            [self.dome(f"{name}_Grille", 0.0375, 0.010, alu, pivot, (0, 0.014, 0)),
             self.ring(f"{name}_GrilleRing", 0.0380, 0.0016, self.mat("Marigold", hex_=MARIGOLD, rough=0.6), pivot, (0, 0.0145, 0), seg=32)],
        ]
        return pivot, layers

    def strap(self, name, parent):
        """Headband bow: wide brushed aluminium strap with a fabric lining."""
        alu = self.mat("Aluminium", 0.45, rough=0.35)
        hold = self.empty(name, parent)
        hold.scale.z = BOW_H / CUP_X
        self.ring(f"{name}_Shell", CUP_X, 0.0022, alu, hold, arc=math.pi, seg=24, sub=4, ry=STRAP_W, smooth=False)
        self.ring(f"{name}_Pad", CUP_X - 0.004, 0.0025, self.mat("Pad", hex_=PAD, rough=0.9), hold, arc=math.pi, seg=24, sub=6, ry=STRAP_W - 0.0015)
        return hold

    def knob(self, name, parent, loc, axis="X"):
        """Joint knob: a short aluminium cylinder."""
        alu = self.mat("Aluminium", 0.45, rough=0.35)
        k = self.disc(name, KNOB_R, 0.016, alu, parent, loc, axis="Y", seg=24)
        if axis == "X":
            k.rotation_euler.z = rad(90)
        return k

    def fork(self, name, parent):
        """Slim fork over the top of a cup, in the cup's rim plane (local XZ), with a pivot pin at each side."""
        alu = self.mat("Aluminium", 0.45, rough=0.35)
        parts = [self.ring(f"{name}_Ring", FORK_R, 0.0015, alu, parent, arc=math.pi, seg=24, sub=6, ry=0.003)]
        gap = FORK_R - CUP_R - 0.0005
        for sx in (-1, 1):
            pin = self.disc(f"{name}_Pin{sx}", 0.003, gap, alu, parent, (sx * (FORK_R - gap / 2), 0, 0), axis="Y")
            pin.rotation_euler.z = rad(90)
            parts.append(pin)
        return parts

    def product(self):
        """Full headphone, cups resting close together as in the reference images."""
        self.root = self.empty("Solune")
        self.cups, self.forks, self.legs = [], [], []
        alu = self.mat("Aluminium", 0.45, rough=0.35)
        rubber = self.mat("Rubber", 0.40, rough=0.9)  # grey like the lining, so the pads do not show in Solo
        self.yoke = self.empty("Yoke", self.root)  # folds about the line through both cups
        self.band = self.empty("Band", self.yoke, (0, 0, JOINT_Z))  # turns flat about the line through both knobs
        self.bow = self.empty("BowSlide", self.band, (0, 0, LEG))  # rides on the two slider legs
        self.strap("Bow", self.bow)
        # flat rubber pads, flush on the band edge that ends up on the table (the back edge in Solo)
        self.box("Pad_M", (0.016, FOOT, 0.0016), rubber, self.bow, (0, STRAP_W + FOOT / 2, BOW_H))  # no taller than the band is thick
        for side, name in ((-1, "Cup_L"), (1, "Cup_R")):
            pivot, _ = self.cup(name, self.root)
            pivot.location.x = side * CUP_X
            pivot.rotation_euler.z = -side * rad(90)  # Solo: grilles face outward
            self.cups.append((side, pivot))
            swivel = self.empty(f"Fork_{name[-1]}", self.yoke, (side * CUP_X, 0, 0))  # swivels with its cup
            swivel.rotation_euler.z = -side * rad(90)
            self.fork(f"Fork_{name[-1]}", swivel)
            self.forks.append((side, swivel))
            self.knob(f"Knob_{name[-1]}", self.band, (side * (CUP_X + 0.004), 0, 0))
            leg = self.box(f"Leg_{name[-1]}", (0.0044, 2 * STRAP_W, 1), alu, self.band, (side * CUP_X, 0, LEG / 2))
            leg.scale.z = LEG
            self.legs.append(leg)
            self.box(f"Pad_{name[-1]}", (0.0044, FOOT, 0.008), rubber, self.band, (side * CUP_X, STRAP_W + FOOT / 2, 0.003))

    def table(self):
        return self.disc("Table", 3.0, 0.02, self.mat("Table", 0.035, rough=0.5), loc=(0, 0, -FLOOR - 0.01), axis="Z", seg=48)

    def pulse(self, *times):
        """Soft glow on the Marigold grille rings around the given seconds."""
        e = node(self.mats["Marigold"].node_tree, "BSDF_PRINCIPLED").inputs["Emission Strength"]
        for t in times:
            for dt, v in ((-0.35, 0.0), (0, 1.6), (0.45, 0.0)):
                e.default_value = v
                e.keyframe_insert("default_value", frame=self.f(max(0, min(self.seconds, t + dt))))

    def light_setup(self, dark):
        if dark:
            self.spot = self.light("Spot", "SPOT", 35, (0.15, -0.25, 0.75), (20, 10, 0), spot_size=rad(75), spot_blend=0.6, shadow_soft_size=0.08)
            self.light("Fill", "AREA", 3, (-0.5, -0.7, 0.3), (70, 0, -35), size=0.6)
        else:
            self.sun = self.light("Sun", "SUN", 1.2, (0, 0, 1), (50, 0, -30), angle=rad(12))
            self.light("Fill", "AREA", 3, (0.5, -0.8, 0.2), (78, 0, 30), size=0.8)


# -- scenes ----------------------------------------------------------------
# Chapter boundaries of the continuous move, in seconds. A boundary frame is the last frame of one
# part and the first frame of the next (render.sh cuts the parts and exports these frames).
T_SOLO, T_TURN, T_ROOM, T_END = 5, 9, 17, 22
S5_START, S5_STEP, S5_MOVE = 0.3, 0.5, 1.5  # Inside: first part leaves, delay per part, travel time


def journey():
    """S1-S4 in one take. One camera, one model, eased keys, no cuts."""
    b = Build("main", T_END, LIGHT_BG, transparent=True, frames=T_END * FPS + 1)
    b.product()
    lift = 0.30  # the product floats this far above the table until it is set down
    b.root.location.z = lift
    table = b.table()
    glass = b.mat("Prop", 0.10, rough=0.3)
    z = -FLOOR
    props = [table]
    for i, (x, y) in enumerate(((-0.24, -0.10), (0.30, 0.06), (-0.36, 0.20))):
        props.append(b.disc(f"Glass_{i}", 0.030, 0.09, glass, loc=(x, y, z + 0.045), axis="Z", r2=0.036))
    props.append(b.disc("Bowl", 0.05, 0.05, glass, loc=(0.20, -0.22, z + 0.025), axis="Z", r2=0.09))
    props.append(b.disc("Plate", 0.11, 0.008, glass, loc=(-0.14, -0.30, z + 0.004), axis="Z", seg=24))
    put = b.disc("Glass_SetDown", 0.030, 0.09, glass, loc=(0.42, -0.16, z + 0.045), axis="Z", r2=0.036)

    # light: day until the turn, then one warm pool on the table (page background changes 10-12 s)
    b.light_setup(dark=True)
    sun = b.light("Day", "SUN", 1.2, (0, 0, 1), (50, 0, -30), angle=rad(12))
    b.key(sun, "rotation_euler", 0, rad(-40), 2)  # S1: light wanders left to right
    b.key(sun, "rotation_euler", T_SOLO, rad(40), 2)
    for t, amb, day in ((T_TURN + 1, 0.35, 1.2), (T_TURN + 3, 0.03, 0.0)):
        b.ambient.default_value = amb
        b.ambient.keyframe_insert("default_value", frame=b.f(t))
        b.key(sun.data, "energy", t, day)
    b.ambient.default_value = 0.35
    b.key(b.spot.data, "energy", T_TURN + 3, 0)
    b.key(b.spot.data, "energy", T_TURN + 5.5, 35)
    for ob in props:  # the table and what stands on it exist only once the background is dark
        b.key(ob, "hide_render", T_TURN + 2.95, True)
        b.key(ob, "hide_render", T_TURN + 3, False)
    b.key(put, "hide_render", T_ROOM + 2.35, True)  # S4: a glass is set down at second 3
    b.key(put, "hide_render", T_ROOM + 2.4, False)
    b.key(put, "location", T_ROOM + 2.4, z + 0.045 + 0.12, 2)
    b.key(put, "location", T_ROOM + 3.0, z + 0.045, 2)

    for side, pivot in b.cups:
        # S2, second 2: cushions give once
        for t, x in ((T_SOLO + 1.7, CUP_X), (T_SOLO + 2.0, CUP_X + 0.002), (T_SOLO + 2.4, CUP_X)):
            b.key(pivot, "location", t, side * x, 0)
    # S3, 0-2.5 s: each cup turns 90 degrees in its fork's swivel, in opposite directions: the grilles
    # go from facing sideways to facing the front
    for side, ob in b.cups + b.forks:
        b.key(ob, "rotation_euler", T_TURN, -side * rad(90), 2)
        b.key(ob, "rotation_euler", T_TURN + 2.5, -side * rad(180), 2)
    # S3, 2.5-3.0 s: both slider legs retract, the tall bow becomes a flat one
    for t, leg_len in ((T_TURN + 2.5, LEG), (T_TURN + 3.0, LEG_IN)):
        b.key(b.bow, "location", t, leg_len, 2)
        for leg in b.legs:
            b.key(leg, "location", t, leg_len / 2, 2)
            b.key(leg, "scale", t, leg_len, 2)
    # S3, 3.0-4.9 s: band and forks fold back and down behind the cups until the band is below them ...
    b.key(b.yoke, "rotation_euler", T_TURN + 3.0, 0, 0)
    b.key(b.yoke, "rotation_euler", T_TURN + 4.9, -rad(180), 0)
    # ... 4.9-5.5 s: and the band turns flat about the knob line, bow to the back: the base, centred
    # under both cups, knobs at the front corners, grilles free
    b.key(b.band, "rotation_euler", T_TURN + 4.9, 0, 0)
    b.key(b.band, "rotation_euler", T_TURN + 5.5, rad(90), 0)
    b.props = props + [put]
    # S3, 5.5-7.2 s: the whole object lowers onto the table
    b.key(b.root, "location", T_TURN + 5.5, lift, 2)
    b.key(b.root, "location", T_TURN + 7.2, 0, 2)
    b.pulse(T_TURN + 7.55, T_ROOM + 1.5, T_ROOM + 3.5)

    # one camera: push in (S1), orbit out to 55 degrees (S2), sweep back to 25 while the product
    # turns and folds, sink with it (S3), pull back over the table (S4)
    b.camera(lift + 0.046, 0.52)
    b.cam_key(T_SOLO, dist=0.46, az=0, elev=0)
    b.cam_key(T_TURN, dist=0.58, az=55, elev=8, target_z=lift + 0.046)
    b.cam_key(T_TURN + 2.5, dist=0.64, az=40, elev=6)
    b.cam_key(T_TURN + 5.5, dist=0.66, az=25, elev=10, target_z=lift)
    b.cam_key(T_TURN + 7.2, target_z=0)
    b.cam_key(T_ROOM, dist=0.66, az=25, elev=15)
    b.cam_key(T_END, dist=1.0, az=10, elev=30)
    return b


def s5(sid="s5", upright=False, bg=LIGHT_BG):
    """Inside: one cup comes apart along its own axis, outermost part first, and stays apart.
    s5   the axis lies horizontal as when worn, camera 30 degrees from the front (desktop)
    s5m  the same parts along the vertical axis, cushion up (phone, portrait)
    The fork, the joint knob and a piece of the slider leg stay on the shell as the anchor.
    Outer -> inner: grille, Room driver, battery, shell, Solo driver, cushion."""
    b = Build(sid, 6, bg)
    pivot, layers = b.cup("Cup", None)
    pivot.rotation_euler = (-rad(90), 0, 0) if upright else (0, 0, -rad(90))  # grille down / grille to the right
    alu = b.mat("Aluminium", 0.45, rough=0.35)
    layers[2] += b.fork("Fork", pivot) + [  # the anchor: fork, knob and a piece of the slider leg
        b.knob("Knob", pivot, (0, 0.004, JOINT_Z), axis="Y"),
        b.box("Leg", (2 * STRAP_W, 0.0044, 0.045), alu, pivot, (0, 0, JOINT_Z + 0.0225))]
    b.light_setup(dark=False)
    gap = 0.042 if upright else 0.12
    last = len(layers) - 1
    for i, parts in enumerate(layers):
        off = (i - last / 2) * gap
        k = last - i  # the grille leaves first
        for ob in parts:
            y = ob.location.y
            b.key(ob, "location", S5_START + k * S5_STEP, y, 1)
            b.key(ob, "location", S5_START + k * S5_STEP + S5_MOVE, y + off, 1)
    if upright:
        b.camera(0.004, 0.80, az=35, elev=20)
        b.cam_key(6, az=45)
    else:
        b.camera(0.010, 1.75, az=50, elev=4)
        b.cam.data.lens = 100  # long lens: all six parts keep nearly the same size  # 40 degrees off the cup axis; still camera: the text cards point at the parts
        from bpy_extras.object_utils import world_to_camera_view as view
        bpy.context.window.scene = b.scene  # animation is only evaluated for the window's scene
        b.scene.frame_set(b.frames)
        bpy.context.view_layer.update()
        anchors = []
        for k, parts in enumerate(reversed(layers)):  # outer -> inner, the order of the cards
            c = parts[0].matrix_world.translation
            x, y, _ = view(b.scene, b.cam, c)
            top = view(b.scene, b.cam, c + Vector((0, 0, parts[0].dimensions.z / 2)))[1]
            anchors.append({"x": round(x, 4), "y": round(1 - y, 4), "r": round(top - y, 4),
                            "at": round((S5_START + k * S5_STEP + S5_MOVE) / 6, 3)})
        if sid == "s5":
            json.dump(anchors, open(os.path.join(ROOT, "src", "s5-anchors.json"), "w"), indent=1)
    return b


REF_BG = "F2F1EE"


def refs():
    """Clean stills of the blocking model as form references: assets/reference/blocking_*.png."""
    def tint(b, mat, grey):
        node(b.mats[mat].node_tree, "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (grey, grey, grey, 1)

    def still(b, name, frame=1):
        sc = b.scene
        bpy.context.window.scene = sc
        # soft light from the camera's side, brighter aluminium: a clean form reference
        b.sun.rotation_euler.z, b.sun.data.energy, b.sun.data.angle = rad(35), 1.0, rad(45)
        b.ambient.default_value = 0.42
        tint(b, "Aluminium", 0.50)
        sc.eevee.taa_render_samples = 64
        sc.frame_set(frame)
        sc.render.filepath = os.path.join(ROOT, "assets", "reference", f"blocking_{name}.png")
        bpy.ops.render.render(write_still=True, scene=sc.name)
        print(f"@@ still {sc.render.filepath}")

    for name in ("solo", "room"):
        b = Build(f"ref_{name}", 1, REF_BG, frames=1)
        b.product()
        b.light_setup(dark=False)
        if name == "room":  # the end pose of the fold, set directly
            for side, ob in b.cups + b.forks:
                ob.rotation_euler.z = -side * rad(180)
            b.bow.location.z = LEG_IN
            for leg in b.legs:
                leg.location.z, leg.scale.z = LEG_IN / 2, LEG_IN
            b.yoke.rotation_euler.x, b.band.rotation_euler.x = -rad(180), rad(90)
            # darker pads so they read in the still
            tint(b, "Rubber", 0.03)
        b.camera(0.046 if name == "solo" else -0.012, 0.42 if name == "solo" else 0.36, az=30, elev=8)
        still(b, name)
    b = s5("ref_exploded", bg=REF_BG)
    b.cam.animation_data_clear()
    b.cam.location.y = -1.62  # closer than on the page, where the text cards need room
    still(b, "exploded", b.frames)


def check(b):
    """Frame by frame: do band, left cup, right cup or the table and its props cut into each other?"""
    from mathutils.bvhtree import BVHTree
    sc = b.scene
    bpy.context.window.scene = sc
    groups = {"band": b.yoke.children_recursive, "cup L": b.cups[0][1].children_recursive,
              "cup R": b.cups[1][1].children_recursive, "table": b.props}
    names = list(groups)
    hits = {}
    for fr in range(1, b.frames + 1):
        sc.frame_set(fr)
        bpy.context.view_layer.update()
        trees = {n: [BVHTree.FromPolygons([ob.matrix_world @ v.co for v in ob.data.vertices],
                                          [p.vertices[:] for p in ob.data.polygons])
                     for ob in obs if ob.type == "MESH" and not ob.hide_render] for n, obs in groups.items()}
        for i, a in enumerate(names):
            for c in names[i + 1:]:
                if any(x.overlap(y) for x in trees[a] for y in trees[c]):
                    hits.setdefault(f"{a} / {c}", []).append(fr)
    # phone-safe: the product stays inside the middle 45 % of the frame width (the phone crop)
    from bpy_extras.object_utils import world_to_camera_view as view
    product = [ob for n in names[:3] for ob in groups[n] if ob.type == "MESH"]
    worst = down = (1, 0)
    for fr in range(1, b.frames + 1, 2):  # the frames the website uses
        sc.frame_set(fr)
        bpy.context.view_layer.update()
        pts = [view(sc, b.cam, ob.matrix_world @ v.co) for ob in product for v in ob.data.vertices]
        xs, ys = [q.x for q in pts], [q.y for q in pts]
        worst = min(worst, (min(min(xs) - 0.275, 0.725 - max(xs), min(ys), 1 - max(ys)), fr))
        if b.sid == "main" and (T_TURN + 5.5) * FPS <= fr <= T_ROOM * FPS:  # "Set it down"
            down = min(down, (min(min(xs) - 0.275, 0.725 - max(xs)), fr))
    print(f"@@ phone-safe {b.sid}: smallest margin {worst[0] * 100:.1f} % of the frame at frame {worst[1]}")
    if down[1]:
        print(f"@@ phone-safe set-down: smallest side margin {down[0] * 100:.1f} % of the frame ({down[0] / 0.45 * 390:.0f} px of 390) at frame {down[1]}")
    if worst[0] < 0.01:
        hits["phone-safe area"] = [worst[1]]
    for pair, frs in hits.items():
        print(f"@@ COLLISION {pair}: {len(frs)} frames, {frs[0]}-{frs[-1]}")
    print(f"@@ collision check {b.sid}: {b.frames} frames, {'clean' if not hits else 'FAILED'}")
    if hits:
        sys.exit(1)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    bpy.ops.wm.read_factory_settings(use_empty=True)  # headless build of our own file only
    builds = {b.sid: b for b in (journey(), s5(), s5("s5m", upright=True))}
    path = os.path.join(ROOT, "blender", "solune_blocking.blend")
    bpy.context.window.scene = builds["main"].scene  # the file opens on the key scene
    bpy.ops.wm.save_as_mainfile(filepath=path)
    print(f"@@ saved {path}: {len(bpy.data.objects)} objects, {len(bpy.data.materials)} materials, "
          f"{sum(len(m.polygons) for m in bpy.data.meshes)} faces")
    only = [a for a in args if a in builds] or list(builds)
    if "--refs" in args:
        refs()
        return
    if "--check" in args:
        check(builds["main"])
    if "--stills" in args:
        for sid in only:
            b, sc = builds[sid], builds[sid].scene
            bpy.context.window.scene = sc  # animation is only evaluated for the window's scene
            sc.render.resolution_percentage = 50
            for k, fr in enumerate(round(1 + i * (b.frames - 1) / 19) for i in range(20)):
                sc.frame_set(fr)
                sc.render.filepath = os.path.join(ROOT, ".render", "test", f"{sid}_{k}_{fr:04d}.png")
                bpy.ops.render.render(write_still=True, scene=sc.name)
    elif "--render" in args:
        for sid in only:
            bpy.context.window.scene = builds[sid].scene
            bpy.ops.render.render(animation=True, scene=builds[sid].scene.name)
            print(f"@@ rendered {sid}: {builds[sid].frames} frames")


if __name__ == "__main__":  # build_final.py imports this file
    main()
