# "Rhapsody in Blue": five glowing staff lines sweep over still water; chrome notes ride them.
import bpy, math, random, sys
from mathutils import Vector

random.seed(5)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.engine = "CYCLES"
S.cycles.device = "GPU"
q = bpy.context.preferences.addons["cycles"].preferences
q.compute_device_type = "METAL"
q.get_devices()
for d in q.devices:
    d.use = d.type == "METAL"
a = sys.argv[sys.argv.index("--") + 1 :]
S.render.filepath = a[0]
k = float(a[1])
S.cycles.samples = int(a[2])
S.render.resolution_x = int(1600 * k)
S.render.resolution_y = int(1200 * k)
S.cycles.use_denoising = len(a) > 3
S.view_settings.view_transform = "Standard"
S.cycles.max_bounces = 5
S.cycles.sample_clamp_indirect = 2
S.cycles.caustics_reflective = False


def mat(n, **kw):
    m = bpy.data.materials.new(n)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    for q, v in kw.items():
        q = {
            "col": "Base Color",
            "met": "Metallic",
            "rough": "Roughness",
            "em": "Emission Color",
            "es": "Emission Strength",
        }[q]
        b.inputs[q].default_value = v
    return m


# sky: deep violet to blue with a glow at the horizon
W = bpy.data.worlds.new("w")
S.world = W
W.use_nodes = True
T = W.node_tree
N = T.nodes
tc = N.new("ShaderNodeTexCoord")
sx = N.new("ShaderNodeSeparateXYZ")
cr = N.new("ShaderNodeValToRGB")
T.links.new(tc.outputs["Generated"], sx.inputs[0])
T.links.new(sx.outputs["Z"], cr.inputs[0])
T.links.new(cr.outputs[0], N["Background"].inputs[0])
e = cr.color_ramp.elements
e[0].position = 0
e[0].color = (0.95, 0.42, 0.30, 1)
e[1].position = 1
e[1].color = (0.006, 0.006, 0.035, 1)
for p, c in ((0.035, (0.55, 0.20, 0.42, 1)), (0.12, (0.13, 0.09, 0.40, 1)), (0.34, (0.025, 0.03, 0.17, 1))):
    q = e.new(p)
    q.color = c
# water
bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 200, 0))
w = bpy.context.object
m = mat("water", col=(0.004, 0.008, 0.04, 1), met=0.0, rough=0.03)
nt = m.node_tree
no = nt.nodes.new("ShaderNodeTexNoise")
no.inputs["Scale"].default_value = 1.1
no.inputs["Detail"].default_value = 3
mp = nt.nodes.new("ShaderNodeMapping")
mp.inputs["Scale"].default_value = (0.35, 1.6, 1)
g = nt.nodes.new("ShaderNodeNewGeometry")
bu = nt.nodes.new("ShaderNodeBump")
bu.inputs["Strength"].default_value = 0.10
bu.inputs["Distance"].default_value = 0.12
nt.links.new(g.outputs["Position"], mp.inputs[0])
nt.links.new(mp.outputs[0], no.inputs["Vector"])
nt.links.new(no.outputs[0], bu.inputs["Height"])
nt.links.new(bu.outputs[0], nt.nodes["Principled BSDF"].inputs["Normal"])
w.data.materials.append(m)
# the staff: a ribbon path, five tubes across its width
Q = [
    Vector(q)
    for q in (
        (-705, 2100, 1.5),
        (-332, 1000, 1.8),
        (-137, 420, 2),
        (-53, 170, 2),
        (-20, 70, 2.2),
        (-6, 38, 3.0),
        (3.5, 26, 4.6),
        (7.6, 18.5, 4.4),
        (4.4, 12.2, 2.5),
        (-0.6, 9.2, 2.5),
        (-4.6, 6.4, 4.7),
        (-6.4, 2.4, 9.2),
        (-8, -3, 16),
    )
]


def P(t):  # Catmull-Rom through Q: in from the horizon, round the sphere, up and out at the near left
    x = min(max(3 + t * (len(Q) - 6), 0), len(Q) - 3.0001)
    i = int(x)
    f = x - i
    p0, p1, p2, p3 = Q[i : i + 4]
    return 0.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f**3)


def frame(t):
    d = (P(t + 0.002) - P(t - 0.002)).normalized()
    roll = 0.6 * math.sin(7 * max(t, -0.05) + 0.6)
    side = d.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(d).normalized()
    return (up * math.cos(roll) + side * math.sin(roll)), d


cols = [(0.03, 0.42, 1, 1), (0.10, 0.62, 1, 1), (0.42, 0.72, 1, 1), (0.72, 0.42, 1, 1), (1, 0.26, 0.62, 1)]
gap = 0.42


def at(t, l):
    u, d = frame(t)
    return P(t) + u * (l - 2) * gap


for l in range(5):
    c = bpy.data.curves.new("s", "CURVE")
    c.dimensions = "3D"
    c.bevel_depth = 0.032
    c.bevel_resolution = 4
    s = c.splines.new("POLY")
    n = 1400
    s.points.add(n - 1)
    for i in range(n):
        s.points[i].co = (*at(-0.42 + 1.412 * i / (n - 1), l), 1)
        s.points[i].radius = 1 + max(0, (P(-0.42 + 1.412 * i / (n - 1)).y - 30) / 90) * 0.35
    o = bpy.data.objects.new("s", c)
    S.collection.objects.link(o)
    c.materials.append(mat("l%d" % l, col=cols[l], em=cols[l], es=1.15))
chrome = mat("chrome", col=(0.86, 0.89, 1, 1), met=1, rough=0.09, em=(0.55, 0.65, 1, 1), es=0.2)
gold = mat("gold", col=(1, 0.72, 0.32, 1), met=1, rough=0.11, em=(1, 0.50, 0.08, 1), es=0.34)


def tube(a, b, r, m):
    c = bpy.data.curves.new("t", "CURVE")
    c.dimensions = "3D"
    c.bevel_depth = r
    c.bevel_resolution = 5
    c.use_fill_caps = True
    s = c.splines.new("POLY")
    s.points.add(1)
    s.points[0].co = (*a, 1)
    s.points[1].co = (*b, 1)
    o = bpy.data.objects.new("t", c)
    S.collection.objects.link(o)
    c.materials.append(m)


def bar(a, b, m):
    d = (b - a).normalized()
    n = d.cross(Vector((0, 0, 1))).normalized() * 0.05
    h = Vector((0, 0, 0.09))
    a = a - d * 0.035
    b = b + d * 0.035
    me = bpy.data.meshes.new("b")
    me.from_pydata(
        [p + i * n + j * h for p in (a, b) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
        [],
        [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
    )
    o = bpy.data.objects.new("b", me)
    S.collection.objects.link(o)
    me.materials.append(m)
    v = o.modifiers.new("v", "BEVEL")
    v.width = 0.018
    v.segments = 3


def head(t, l, m):
    u, d = frame(t)
    p = at(t, l)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1, location=p)
    o = bpy.context.object
    f = u.cross(d).normalized()
    from_ = __import__("mathutils").Matrix((d, u, f)).transposed()
    o.rotation_euler = (from_ @ __import__("mathutils").Matrix.Rotation(0.38, 3, "Z")).to_euler()
    o.scale = (0.40, 0.28, 0.25)
    bpy.ops.object.shade_smooth()
    o.data.materials.append(m)
    e = p + d * 0.355 + u * 1.75
    tube(p + d * 0.355, e, 0.045, m)
    return e


notes = [
    (0.30, 1),
    (0.35, 3),
    (0.545, 2),
    (0.585, 0),
    (0.63, 2.5),
    (0.665, 1),
    (0.705, 3),
    (0.74, 1.5),
    (0.785, 2.5),
    (0.825, 1.5),
]
prev = None
for i, (t, l) in enumerate(notes):
    m = gold if i % 4 == 1 else chrome
    e_ = head(t, l, m)
    if i % 4 == 3 or i in (5, 9):
        for q in (0.05, 0.36):
            bar(prev - Vector((0, 0, q)), e_ - Vector((0, 0, q)), m)
    prev = e_
# the sun half set, and a planet of chrome over the water
bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=2.3, location=(3.2, 18.6, 3.3))
o = bpy.context.object
bpy.ops.object.shade_smooth()
o.data.materials.append(mat("ball", col=(0.93, 0.94, 1, 1), met=1, rough=0.01))
star = mat("star", col=(1, 1, 1, 1), em=(0.8, 0.88, 1, 1), es=1.6)
me = bpy.data.meshes.new("st")
vs = []
fs = []
for i in range(520):
    th = random.uniform(-0.8, 0.8)
    ph = random.uniform(0.13, 0.9)
    R = 280
    c = Vector((R * math.sin(th) * math.cos(ph), R * math.cos(th) * math.cos(ph), R * math.sin(ph)))
    r = random.choice((0.11, 0.14, 0.18, 0.3))
    b = len(vs)
    s = Vector((1, 0, 0)).cross(c).normalized() * r
    h = Vector((r, 0, 0))
    vs += [c + h, c + s, c - h, c - s]
    fs.append((b, b + 1, b + 2, b + 3))
me.from_pydata(vs, [], fs)
o = bpy.data.objects.new("st", me)
S.collection.objects.link(o)
me.materials.append(star)
L = bpy.data.lights.new("k", "AREA")
L.energy = 900
L.shape = "DISK"
L.size = 8
L.color = (0.6, 0.75, 1)
o = bpy.data.objects.new("k", L)
o.location = (-9, -2, 13)
o.rotation_euler = (math.radians(35), 0, math.radians(-30))
S.collection.objects.link(o)
c = bpy.data.cameras.new("c")
c.lens = 30
o = bpy.data.objects.new("c", c)
o.location = (0, -7, 3.0)
o.rotation_euler = (math.radians(92.5), 0, 0)
S.collection.objects.link(o)
S.camera = o
bpy.ops.render.render(write_still=True)
