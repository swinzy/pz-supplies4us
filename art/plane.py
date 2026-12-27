# Rough model of a crashed transport plane, made from scratch. Units are metres; one map square is about one metre.
# Run: blender -b -P plane.py -- <output folder>
import bpy, math, random, sys
from mathutils import Vector, Matrix, noise

OUT = sys.argv[sys.argv.index("--") + 1]
random.seed(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

OLIVE, BELLY, GLASS = (0.17, 0.19, 0.12), (0.30, 0.31, 0.28), (0.02, 0.03, 0.04)
METAL, RUBBER, YELLOW = (0.33, 0.33, 0.32), (0.02, 0.02, 0.02), (0.6, 0.42, 0.04)
SOOT, INSIDE = (0.012, 0.011, 0.010), (0.10, 0.115, 0.07)


def material(name, vertex_colors=True, color=(1, 1, 1), rough=0.75):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = rough
    if vertex_colors:
        a = m.node_tree.nodes.new("ShaderNodeVertexColor")
        a.layer_name = "Col"
        m.node_tree.links.new(a.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        bsdf.inputs["Base Color"].default_value = (*color, 1)
    return m


PAINT = material("paint")


TEARS = {}


class Part:
    """Collects faces with a colour each, then becomes one mesh."""

    def __init__(self, name):
        self.name, self.v, self.f, self.c = name, [], [], []

    def add(self, verts, faces, color, outward=True):
        n = len(self.v)
        verts = [Vector(p) for p in verts]
        self.v += verts
        middle = sum(verts, Vector()) / len(verts)
        for i, f in enumerate(faces):
            if outward:
                # Every face has to look away from the middle of its piece.
                normal = sum((verts[a].cross(verts[b]) for a, b in zip(f, f[1:] + f[:1])), Vector())
                if normal.dot(sum((verts[k] for k in f), Vector()) / len(f) - middle) < 0: f = f[::-1]
            self.f.append([n + k for k in f])
            self.c.append(color[i] if isinstance(color, list) else color)

    def loft(self, rings, color, caps=(False, False)):
        k = len(rings[0])
        verts = [p for r in rings for p in r]
        faces, cols = [], []
        for i in range(len(rings) - 1):
            for j in range(k):
                faces.append([i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j])
                cols.append(color(i, j) if callable(color) else color)
        base = color(0, 0) if callable(color) else color
        if caps[0]:
            faces.append(list(range(k))[::-1]); cols.append(base)
        if caps[1]:
            faces.append([(len(rings) - 1) * k + j for j in range(k)]); cols.append(cols[k * (len(rings) - 2)])
        self.add(verts, faces, cols)

    def build(self, tears, burn=1.4, cuts=2):
        """tears: points where it broke; the paint is burnt around them."""
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(self.v, [], self.f)
        me.update()
        # Dents: small ones everywhere, deep ones where it broke.
        for v in me.vertices:
            p = v.co.copy()
            d = min(((p - Vector(t[:3])).length for t in tears), default=9)
            v.co = p + noise.noise_vector(p * 1.3) * (0.03 + 0.13 * max(0, 1 - d / 2.2))
        layer = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
        place = me.attributes.new("P0", "FLOAT_VECTOR", "POINT")
        for v in me.vertices: place.data[v.index].vector = v.co
        for poly in me.polygons:
            for li in poly.loop_indices: layer.data[li].color = (*self.c[poly.index], 1)
        TEARS[self.name] = [tuple(t[:3]) + (t[3] if len(t) > 3 else 0,) for t in tears]
        ob = bpy.data.objects.new(self.name, me)
        scene.collection.objects.link(ob)
        me.materials.append(PAINT)
        me.materials.append(bpy.data.materials.get("inside") or material("inside", False, INSIDE, 0.95))
        return ob


SIDES = 18


def ring(x, r, z=0.0, ry=None, tear=0.0, seed=0):
    out = []
    for j in range(SIDES):
        a = 2 * math.pi * j / SIDES
        jag = tear * (random.random() - 0.35) if tear else 0
        out.append((x + jag, (ry or r) * math.sin(a), z + r * math.cos(a)))
    return out


def skin(rows):
    """Darker below, like most military transports."""
    def color(i, j):
        up = math.cos(2 * math.pi * (j + 0.5) / SIDES)
        return BELLY if up < -0.35 else OLIVE
    return color


def finish(ob, thickness=0.06):
    s = ob.modifiers.new("s", "SOLIDIFY")
    s.thickness = thickness
    s.offset = -1
    s.material_offset = 1
    s.material_offset_rim = 1
    return ob


def aerofoil(cx, chord, y, z, thick):
    prof = [(0.5, 0.0), (0.38, 0.5), (0.1, 0.62), (-0.2, 0.42), (-0.5, 0.0), (-0.2, -0.3), (0.1, -0.38), (0.38, -0.32)]
    return [(cx + px * chord, y, z + pz * thick) for px, pz in prof]


def box(part, c, s, color, rot=None):
    m = rot or Matrix.Identity(3)
    v = [Vector(c) + m @ Vector((sx * s[0] / 2, sy * s[1] / 2, sz * s[2] / 2)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    part.add(v, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]], color)


def window(part, x, a, r, z, w=0.3, h=0.32):
    """A pane that lies on the skin at angle a from the top."""
    n = Vector((0, math.sin(a), math.cos(a))); t = Vector((0, math.cos(a), -math.sin(a)))
    c = Vector((x, 0, z)) + n * (r + 0.012)
    v = [c + Vector((dx * w / 2, 0, 0)) + t * (dy * h / 2) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    part.add(v, [[0, 1, 2, 3]], GLASS)


R = 1.45


def make_front():
    p = Part("front")
    # Torn at the back, blunt nose with a radar bump in front.
    spec = [(-3.5, R, 0, 1.5), (-3.0, R, 0, .5), (-2.5, R, 0, .15), (-1.9, R, 0, 0), (-1.2, R, 0, 0), (-.5, R, 0, 0), (0.2, R, 0, 0), (.8, R, 0, 0), (1.4, R, 0, 0), (2.2, R * .97, -.02, 0), (2.9, R * .86, -.13, 0),
            (3.35, R * .66, -.36, 0), (4.0, R * .50, -.45, 0), (4.45, R * .33, -.52, 0), (4.7, R * .12, -.55, 0)]
    rings = [ring(x, r, z, None, t) for x, r, z, t in spec]
    col = skin(rings)

    def c(i, j):
        up = (j + 0.5) / SIDES * 2 * math.pi
        a = min(up, 2 * math.pi - up)
        if i == 10 and a < 1.3: return GLASS          # cockpit glass
        if i == 9 and 0.65 < a < 1.3: return GLASS
        if i >= 12: return RUBBER                       # radar nose
        return col(i, j)
    p.loft(rings, c, (False, True))
    for x in (-1.9, -0.7, 0.5):
        for s in (1, -1): window(p, x, s * 1.25, R, 0)
    # Frames between the cockpit panes.
    # Wing box on the roof, where the wings broke off.
    p.loft([aerofoil(-1.7, c, y, z, t) for y, z, c, t in ((-1.25, R - .28, 1.7, .22), (-.9, R - .02, 1.95, .3), (0, R + .05, 2.1, .3), (.9, R - .02, 1.95, .3), (1.25, R - .28, 1.7, .22))], OLIVE, (True, True))
    for s in (1, -1):
        for k in range(4): box(p, (-2.5 + k * 0.5, s * (1.35 + random.random() * .2), R - .3), (0.07, 0.45, 0.12), METAL, Matrix.Rotation(random.uniform(-.5, .5), 3, "X"))
    # Yellow warning line where the propellers turn.
    p.loft([ring(-0.12, R + .012), ring(0.02, R + .012)], YELLOW)
    ob = finish(p.build([(-3.4, 0, 1.2), (-3.4, 0, -1.2), (-3.4, 1.4, 0), (-3.4, -1.4, 0), (-1.7, 1.4, 1.5), (-1.7, -1.4, 1.5)], 1.5))
    return ob


def make_tail():
    p = Part("tail")
    spec = [(2.7, R, 0, 1.6), (2.1, R, 0, .5), (1.6, R, 0, .15), (1.2, R, 0, 0), (0.6, R * .985, .03, 0), (0.1, R * .95, .08, 0), (-0.4, R * .90, .16, 0), (-1.6, R * .74, .40, 0), (-2.8, R * .53, .70, 0), (-3.9, R * .32, .98, 0), (-4.6, R * .12, 1.15, 0)]
    rings = [ring(x, r, z, None, t)[::-1] for x, r, z, t in spec]
    p.loft(rings, lambda i, j: skin(rings)(i, SIDES - 1 - j - 1), (False, True))
    for s in (1, -1): window(p, 1.2, s * 1.25, R, 0)
    # Tall fin: the part everybody recognises. Swept front edge, upright back edge, rudder line.
    def fin(z, front, back, t):
        c, m = front - back, (front + back) / 2
        return [(q[0], q[2] * 1.0, z) for q in aerofoil(m, c, 0, 0, t)]
    levels = [(0.95, -0.6, -4.45, .34), (1.7, -1.75, -4.5, .30), (3.0, -2.45, -4.6, .24), (4.3, -3.1, -4.7, .18), (4.6, -3.45, -4.65, .10)]
    p.loft([fin(*l) for l in levels], lambda i, j: METAL if j in (3, 4) and i < 3 else OLIVE, (True, True))
    # Tailplanes: one whole, one broken off half way.
    def plane(side, stations):
        rr = []
        for y, front, back, t, jag in stations:
            sec = aerofoil((front + back) / 2, front - back, side * y, 1.05 + y * .03, t)
            rr.append([(q[0], q[1] + side * jag * (random.random() - .5), q[2]) for q in sec])
        p.loft(rr if side > 0 else [r[::-1] for r in rr], lambda i, j: OLIVE, (True, True))
    plane(1, [(0.2, -2.4, -4.4, .26, 0), (2.0, -2.9, -4.45, .20, 0), (3.6, -3.35, -4.5, .13, 0), (3.8, -3.6, -4.4, .06, 0)])
    plane(-1, [(0.2, -2.4, -4.4, .26, 0), (1.1, -2.65, -4.42, .23, 0), (1.7, -2.8, -4.4, .2, .7)])
    ob = finish(p.build([(2.6, 0, 1.2), (2.6, 0, -1.2), (2.6, 1.4, 0), (2.6, -1.4, 0), (-3.6, -1.8, 1.1, -.4)], 1.5))
    return ob


def make_wing(name, length, engines, side):
    p = Part(name)
    rr = []
    for i in range(7):
        t = i / 6
        y = length * t
        chord = 2.3 - 0.9 * t
        jag = .8 if i == 0 else 0
        sec = aerofoil(-0.12 * t, chord, side * y, 0, .42 - .24 * t)
        rr.append([(q[0], q[1] + side * jag * (random.random() - .3), q[2]) for q in sec])
    end = aerofoil(-0.2, 0.9, side * (length + .25), 0.02, .08)
    rr.append(end)
    order = rr if side > 0 else [r[::-1] for r in rr]
    p.loft(order, lambda i, j: (METAL if (j == 3 if side > 0 else j == 4) else OLIVE), (True, True))
    for y in engines:
        y *= side
        # Engine pod below and ahead of the wing, spinner, four blades, two of them bent.
        def pod(x, r, z): return [(x, y + r * math.sin(2 * math.pi * k / 12), z + r * math.cos(2 * math.pi * k / 12)) for k in range(12)]
        p.loft([pod(-.9, .10, -.05), pod(-.3, .34, -.12), (pod(.7, .42, -.14)), pod(1.6, .40, -.12), pod(1.95, .30, -.10)], OLIVE, (True, True))
        p.loft([pod(1.95, .20, -.10), pod(2.15, .17, -.10), pod(2.35, .04, -.10)], METAL, (True, True))
        for b in range(4):
            if (b + round(y)) % 4 == 3: continue
            stump = (b + round(y)) % 4 == 2
            a = b * math.pi / 2 + .5
            d = Vector((0, math.sin(a), math.cos(a))); w = Vector((.35, math.cos(a), -math.sin(a))).normalized() * .13
            o = Vector((2.1, y, -.10)); bend = -.75 if b in (1, 2) else -.08
            pts = [o + d * .15, o + d * .62, o + d * 1.0 + Vector((bend * .35, 0, 0)), o + d * 1.28 + Vector((bend, 0, 0))]
            th = Vector((.03, 0, 0)); cols = [RUBBER, RUBBER, YELLOW]
            if stump: pts = pts[:2]
            p.loft([[q - w - th, q + w - th, q + w + th, q - w + th] for q in pts], lambda i, j: cols[i], (True, True))
    return p.build([(0, 0, 0, .4)], 1.5)


front, tail = make_front(), make_tail()
wing_a = make_wing("wing_a", 6.2, [1.9, 4.2], 1)
wing_b = make_wing("wing_b", 4.0, [1.6], -1)

