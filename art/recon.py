# A small single-engined plane with its wing on top, crashed on its nose. Uses the tools of plane.py.
import math, random
from mathutils import Matrix, Vector
import plane
from plane import GLASS, METAL, RUBBER, YELLOW, Part, aerofoil, box, finish, ring, SIDES

GREY, LIGHT = (0.24, 0.25, 0.25), (0.36, 0.37, 0.36)
random.seed(23)


def make_body():
    p = Part("recon")
    spec = [(-3.7, .10, .42), (-3.1, .16, .36), (-2.3, .26, .24), (-1.5, .38, .12), (-.8, .52, .04), (-.2, .62, .02), (.4, .66, 0), (1.0, .66, 0),
            (1.45, .56, -.08), (1.9, .46, -.16), (2.4, .43, -.18), (2.8, .36, -.18), (2.95, .2, -.18)]
    rings = [ring(x, r * 1.12, z, r) for x, r, z in spec]

    def color(i, j):
        a = (j + .5) / SIDES * 2 * math.pi
        a = min(a, 2 * math.pi - a)
        if i == 7 and a < 1.35: return GLASS            # windscreen
        if i in (4, 5, 6) and .75 < a < 1.45: return GLASS
        return LIGHT if a > 1.95 else GREY
    p.loft(rings, color, (True, True))
    # A thin orange-yellow band around the tail, as on many planes that want to be seen.
    p.loft([ring(-2.45, .262, .262, .235), ring(-2.15, .305, .225, .275)], YELLOW)
    fin = lambda z, front, back, t: [(q[0], q[2], z) for q in aerofoil((front + back) / 2, front - back, 0, 0, t)]
    p.loft([fin(*l) for l in ((.42, -2.5, -3.8, .12), (.9, -2.95, -3.9, .10), (1.6, -3.35, -4.0, .07), (1.72, -3.5, -3.95, .03))], lambda i, j: METAL if j in (3, 4) else GREY, (True, True))
    for s, length in ((1, 1.5), (-1, .7)):
        rr = [aerofoil(-3.35 - .1 * t, .85 - .25 * t, s * (.1 + length * t), .40 + .03 * t, .1 - .05 * t) for t in (0, .5, 1)]
        p.loft(rr if s > 0 else [r[::-1] for r in rr], GREY, (True, True))
    # The middle of the wing, with a stub on one side and what is left of the struts.
    rr = [aerofoil(.35, 1.45, y, z, .2) for y, z in ((-1.5, .82), (-.8, .80), (0, .80), (.65, .80))]
    rr[0] = [(q[0] + random.uniform(-.15, .15), q[1] + random.uniform(-.35, .25), q[2]) for q in rr[0]]
    rr[-1] = [(q[0], q[1] + random.uniform(-.1, .35), q[2]) for q in rr[-1]]
    p.loft(rr, GREY, (True, True))
    box(p, (.45, -1.0, .35), (.12, .05, 1.0), METAL, Matrix.Rotation(-.75, 3, "X"))
    # Spinner and two blades that bent when they hit the ground.
    cone = lambda x, r: [(x, r * math.sin(2 * math.pi * k / 10), -.18 + r * math.cos(2 * math.pi * k / 10)) for k in range(10)]
    p.loft([cone(2.95, .15), cone(3.1, .12), cone(3.25, .03)], METAL, (True, True))
    for a, bend in ((.5, -.5), (.5 + math.pi, -.15)):
        d, w, o, th = Vector((0, math.sin(a), math.cos(a))), Vector((.3, math.cos(a), -math.sin(a))).normalized() * .09, Vector((3.05, 0, -.18)), Vector((.02, 0, 0))
        pts = [o + d * .1, o + d * .5, o + d * .8 + Vector((bend * .4, 0, 0)), o + d * 1.0 + Vector((bend, 0, 0))]
        p.loft([[q - w - th, q + w - th, q + w + th, q - w + th] for q in pts], lambda i, j: (RUBBER, RUBBER, YELLOW)[i], (True, True))
    # One wheel is still there, pushed up to the side.
    hub, axis = Vector((.7, .95, -.55)), Vector((.2, 1, .5)).normalized()
    u = axis.orthogonal().normalized(); v = axis.cross(u)
    wheel = lambda off, r: [hub + axis * off + (u * math.sin(2 * math.pi * k / 12) + v * math.cos(2 * math.pi * k / 12)) * r for k in range(12)]
    p.loft([wheel(-.09, .15), wheel(-.07, .24), wheel(.07, .24), wheel(.09, .15)], RUBBER, (True, True))
    box(p, (.6, .62, -.42), (.08, .7, .07), METAL, Matrix.Rotation(-.25, 3, "X"))
    return p.build([(2.7, 0, .2, -.15), (2.4, .5, -.2, -.2), (.35, .75, .85, -.4), (.35, -1.5, .85, -.45)], 1.2)


def make_wing():
    p = Part("recon_wing")
    rr = []
    for i in range(6):
        t = i / 5
        jag = .5 if i == 0 else 0
        rr.append([(q[0], q[1] + jag * (random.random() - .3), q[2] - .5 * max(0, .35 - t)) for q in aerofoil(-.05 * t, 1.45 - .4 * t, 3.9 * t, 0, .22 - .1 * t)])
    rr.append(aerofoil(-.1, .7, 4.05, .02, .05))
    p.loft(rr, lambda i, j: METAL if j == 3 and i < 3 else YELLOW if i == 4 else GREY, (True, True))
    box(p, (0, 1.1, -.18), (.12, 1.3, .05), METAL, Matrix.Rotation(.2, 3, "X"))
    return p.build([(0, 0, 0, -.2)], 1.2)


body, wing = make_body(), make_wing()
