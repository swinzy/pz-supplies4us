# The parts of the icon. Run: blender -b -P icon_shapes.py -- <output folder>
import bpy, math, random, sys
from mathutils import Matrix, Vector, noise
OUT = sys.argv[sys.argv.index("--")+1]
random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
V = Vector
def srgb(r,g,b): return tuple(((c/255+.055)/1.055)**2.4 if c > 10 else c/255/12.92 for c in (r,g,b))

MATS = {}
def mat(name, color, rough=.9, var=.38, scale=9):
    """A colour with stains."""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; b = n.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = .2
    t = n.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = scale; t.inputs["Detail"].default_value = 6
    c = n.nodes.new("ShaderNodeTexCoord"); n.links.new(c.outputs["Object"], t.inputs["Vector"])
    r = n.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    col = srgb(*color); e[0].position, e[1].position = .35, .65
    e[0].color = (*[x*(1-var) for x in col],1); e[1].color = (*[min(1,x*(1+var)) for x in col],1)
    n.links.new(t.outputs[0], r.inputs[0]); n.links.new(r.outputs[0], b.inputs["Base Color"]); MATS[name] = m
    return m
def mesh(name, verts, faces, m, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    o = bpy.data.objects.new(name, me); me.materials.append(m); S.collection.objects.link(o)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return o
def loft(name, rings, m, smooth=False):
    k = len(rings[0]); v = [p for r in rings for p in r]
    f = [[i*k+j, i*k+(j+1)%k, (i+1)*k+(j+1)%k, (i+1)*k+j] for i in range(len(rings)-1) for j in range(k)]
    f += [list(range(k))[::-1], [(len(rings)-1)*k+j for j in range(k)]]
    o = mesh(name, v, f, m, smooth)
    return o
def frame(d, up=V((0,0,1))):
    d = d.normalized(); s = d.cross(up)
    if s.length < .05: s = d.cross(V((0,1,0)))
    s.normalize(); return s, s.cross(d).normalized()
def limb(name, points, radii, m, flat=1.0, k=6):
    """A bent tube through the joints."""
    pts, rad = [], []
    for i in range(len(points)-1):  # rounded joints
        for t in (0,.12,.5,.88):
            pts.append(points[i].lerp(points[i+1], t)); rad.append(radii[i]+(radii[i+1]-radii[i])*t)
    pts.append(points[-1]); rad.append(radii[-1])
    for _ in range(1): pts = [pts[0]]+[(pts[i-1]+pts[i]*2+pts[i+1])/4 for i in range(1,len(pts)-1)]+[pts[-1]]
    rings = []
    for i,p in enumerate(pts):
        s, u = frame(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)])
        rings.append([p+s*math.cos(a)*rad[i]+u*math.sin(a)*rad[i]*flat for a in (2*math.pi*j/k for j in range(k))])
    return loft(name, rings, m)
def blob(name, c, r, m, rot=None, sub=1, rough=0):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1); o = bpy.context.object; o.name = name
    for v in o.data.vertices: v.co *= 1+rough*noise.noise(v.co*2.3+V(c))
    o.matrix_world = Matrix.Translation(c) @ (rot or Matrix.Identity(4)) @ Matrix.Diagonal((*r,1)); o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = name in ('puff',)
    return o
def cube(name, c, s, m, rot=None, bevel=.0):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = name; o.scale = s
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.matrix_world = Matrix.Translation(c) @ (rot or Matrix.Identity(4)); o.data.materials.append(m)
    if bevel:
        b = o.modifiers.new("b","BEVEL"); b.width = bevel; b.segments = 2
    return o

def cap(c, f, u, k=1.0):
    """A pilot's cap: white top, black band and peak, golden badge. c: middle of the head, f: where it faces, u: up."""
    f = V(f).normalized(); s_ = f.cross(V(u)).normalized(); u = s_.cross(f); c = V(c)+u*.055*k
    def ring(h, w, l, ahead=0, tilt=0, n=12): return [c+u*(h+tilt*math.sin(a))*k+f*ahead*k+s_*math.cos(a)*w*k+f*math.sin(a)*l*k for a in (2*math.pi*i/n for i in range(n))]
    TOP, BLACK, GOLD = mat("captop",(238,238,232),.8,.08,8), mat("capband",(14,14,18),.45,.1), mat("gold",(220,170,50),.4,.1)
    loft("capband", [ring(0,.104,.120), ring(.052,.108,.126,0,.006)], BLACK)
    loft("captop", [ring(.050,.110,.128,0,.006), ring(.098,.160,.166,.0,.034), ring(.122,.140,.146,.0,.034), ring(.126,.05,.05,0,.01)], TOP)
    n = 9; rim = [c+(-u*.022+f*.095)*k+s_*math.cos(a)*.108*k+f*math.sin(a)*.105*k for a in (math.pi*i/(n-1) for i in range(n))]; root_ = [c+u*.010*k+s_*math.cos(a)*.102*k+f*(.06+math.sin(a)*.062)*k for a in (math.pi*i/(n-1) for i in range(n))]
    v = root_+rim+[p-u*.012*k for p in rim]; mesh("peak", v, [[i,i+1,n+i+1,n+i] for i in range(n-1)]+[[n+i,n+i+1,2*n+i+1,2*n+i] for i in range(n-1)], BLACK)
    m = Matrix((s_,f,u)).transposed().to_4x4(); b = c+(u*.052+f*.138)*k
    blob("badge", tuple(b), (.034*k,.020*k,.038*k), GOLD, m, 1)
    for q in (-1,1): blob("wing", tuple(b+(s_*q*.056-f*.010+u*.010)*k), (.046*k,.014*k,.017*k), GOLD, m, 1)

def light(energy, rot, color):
    l = bpy.data.lights.new("l","SUN"); l.energy = energy; l.color = color; l.angle = .1; o = bpy.data.objects.new("l",l); o.rotation_euler = rot; S.collection.objects.link(o)
light(3.4,(.75,0,.55),(1,.93,.82)); light(.9,(1.2,0,-1.0),(.6,.75,1))
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.5,.6,.8,1); w.node_tree.nodes["Background"].inputs[1].default_value = .5
c = bpy.data.cameras.new("c"); c.type = "ORTHO"; co = bpy.data.objects.new("c",c); S.collection.objects.link(co); S.camera = co
S.render.engine = "CYCLES"; S.cycles.samples = 48; S.render.film_transparent = True; S.render.resolution_x = S.render.resolution_y = 512; S.view_settings.view_transform = "Standard"
def shot(name, target, direction, scale):
    r = V(direction).to_track_quat("Z","Y").to_matrix().to_4x4(); co.matrix_world = Matrix.Translation(V(target)+V(direction).normalized()*30) @ r; c.ortho_scale = scale; S.render.filepath = f"{OUT}/{name}.png"; bpy.ops.render.render(write_still=True)
cap((0,0,0),(-.30,-1,.16),(0,.16,1),1.0); shot("cap",(0,0,.105),(.10,-1,.20),.40)
