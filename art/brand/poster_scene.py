# The picture of Supplies4Us, made from scratch: a crashed plane, one of its crew dead, another one risen, and somebody
# who came for the supplies. Run: blender -b -P poster_scene.py -- <folder with recon.fbx/.png> <output.png> [size] [samples]
import bpy, math, random, sys
from mathutils import Matrix, Vector, noise
A = sys.argv[sys.argv.index("--")+1:]
PARTS, OUT = A[0], A[1]; SIZE = int(A[2]) if len(A) > 2 else 700; SAMPLES = int(A[3]) if len(A) > 3 else 48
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

def person(name, j, skin, top, legs, shoes, hair, face, vest=None, eyes=None):
    """j: places of the joints. face: where the face looks."""
    p = {k: V(v) for k,v in j.items()}
    side = (p["shR"]-p["shL"]).normalized(); spine = p["neck"]-p["pelvis"]; front = side.cross(spine).normalized()*-1
    def ring(c, w, d, k=8): return [c+side*math.cos(a)*w+front*math.sin(a)*d for a in (2*math.pi*i/k for i in range(k))]
    mid = p.get("belly", p["pelvis"].lerp(p["neck"], .45)); chest = p["pelvis"].lerp(p["neck"], .78)+(mid-p["pelvis"].lerp(p["neck"], .45))*.5
    torso = [(p["pelvis"]-spine*.10,.15,.11),(p["pelvis"],.175,.125),(mid,.165,.12),(chest,.205,.135),(p["neck"]-spine*.06,.17,.10),(p["neck"],.075,.07)]
    loft(name+"_torso", [ring(*t) for t in torso], top)
    if vest:
        loft(name+"_vest", [ring(c,w+.022,d+.024) for c,w,d in torso[1:5]], vest[0])
        for t in (.30,.62):  # reflecting bands
            i = 1 if t < .5 else 2; a, b = torso[i], torso[i+1]; f = .55
            c = a[0].lerp(b[0], f); w = a[1]+(b[1]-a[1])*f+.027; d = a[2]+(b[2]-a[2])*f+.029; h = spine.normalized()*.028
            loft(name+"_band", [ring(c-h,w,d), ring(c+h,w,d)], vest[1])
    limb(name+"_neck", [p["neck"]-spine*.03, p["head"]], [.062,.058], skin)
    f = (V(face)-p["head"]).normalized(); s, u = frame(f, spine if abs(f.dot(spine.normalized())) < .9 else V((0,0,1)))
    m3 = Matrix((s,f,u)).transposed().to_4x4()
    blob(name+"_head", p["head"], (.088,.105,.125), skin, m3, 2)
    blob(name+"_jaw", p["head"]+f*.045-u*.065, (.06,.062,.055), skin, m3); blob(name+"_nose", p["head"]+f*.108-u*.012, (.016,.022,.026), skin, m3, 1)
    for x in (-.035,.035): blob(name+"_eye", p["head"]+f*.088+s*x+u*.018, (.011,.008,.009), eyes or mat("eye",(18,14,12)), m3, 1)
    if hair: blob(name+"_hair", p["head"]-f*.030+u*.036, (.097,.100,.106), hair, m3, 2, .30)
    for q in "LR":
        limb(name+"_arm"+q, [p["sh"+q], p["el"+q], p["ha"+q]], [.072,.055,.040], top)
        d = (p["ha"+q]-p["el"+q]).normalized(); blob(name+"_hand"+q, p["ha"+q]+d*.05, (.04,.04,.065), skin, d.to_track_quat("Z","Y").to_matrix().to_4x4())
        limb(name+"_leg"+q, [p["hi"+q], p["kn"+q], p["fo"+q]], [.098,.072,.052], legs)
        t = V(j.get("toe"+q, tuple(p["fo"+q]+front*.2-V((0,0,.03))))); d = t-p["fo"+q]
        limb(name+"_shoe"+q, [p["fo"+q]-d*.35-V((0,0,.02)), t], [.058,.05], shoes, .8)
    return p, side, front, spine.normalized()

SKIN, DEAD, ROT = mat("skin",(176,128,98),.7,.12), mat("dead",(150,138,122),.8,.15), mat("rot",(146,166,104),.8,.3,14)
HIVIZ, BAND = (mat("hiviz",(214,190,28),.7,.22,7), mat("band",(205,208,205),.4,.08)), None
BLUE, HAIR = mat("overall",(58,72,100),.95,.35), mat("hair",(40,28,20),.95,.3,30)
BOOT, BLOOD = mat("boot",(38,32,28),.8,.3), mat("blood",(62,8,6),.4,.35,12)

# ---- The one who came for supplies: on one knee before the crate, both hands in it ----
X, Y = -1.42, -4.15
P, side, front, up = person("player", {
    "pelvis": (X-.10,Y,.50), "neck": (X+.27,Y+.02,.985), "head": (X+.375,Y+.03,1.115), "belly": (X+.05,Y,.735),
    "shL": (X+.24,Y+.20,.93), "shR": (X+.24,Y-.18,.92), "elL": (X+.52,Y+.24,.74), "elR": (X+.50,Y-.22,.70), "haL": (X+.80,Y+.14,.66), "haR": (X+.76,Y-.10,.64),
    "hiL": (X-.08,Y+.10,.48), "hiR": (X-.08,Y-.10,.48), "knL": (X+.36,Y+.15,.50), "knR": (X+.10,Y-.14,.10), "foL": (X+.26,Y+.15,.09), "foR": (X-.36,Y-.13,.11),
    "toeL": (X+.46,Y+.16,.05), "toeR": (X-.44,Y-.13,.03)},
    SKIN, mat("jacket",(168,70,38),.9,.2), mat("jeans",(52,66,88),.9,.25), BOOT, HAIR, (X+1.0,Y+.05,.72))
c = P["pelvis"].lerp(P["neck"],.60)-front*.235; r = Matrix((side,front,up)).transposed().to_4x4()
PACK, STRAP = mat("pack",(78,88,56),.9,.22), mat("strap",(48,42,32),.9,.2)
cube("pack", c, (.34,.20,.44), PACK, r, .05); cube("pocket", c-front*.12-up*.08, (.24,.08,.20), PACK, r, .03); cube("flap", c+up*.21-front*.01, (.35,.23,.07), mat("flap",(66,75,48),.9,.2), r, .03)
limb("roll", [c+up*.29-side*.21, c+up*.29+side*.21], [.075,.075], mat("roll",(150,120,78),.95,.2))
for q in (-.11,.11): limb("strap", [c+up*.18+side*q, P["neck"]-up*.03+side*q*1.1+front*.04, P["pelvis"].lerp(P["neck"],.55)+side*q*1.2+front*.15], [.02,.022,.02], STRAP, .5)

# ---- The crate, open like a chest, with things in it ----
WOOD, WOOD2, IRON = mat("wood",(84,98,62),.85,.28,6), mat("wood2",(70,84,52),.85,.28,6), mat("iron",(52,54,50),.5,.3)
CX, CY, W, D, Hh = X+1.10, Y+.03, .92, .66, .52
R = Matrix.Rotation(math.radians(8),4,"Z"); base = Matrix.Translation((CX,CY,0)) @ R
def part(name, c, s, m, extra=None, bevel=.008):
    o = cube(name, (0,0,0), s, m, None, bevel); o.matrix_world = base @ Matrix.Translation(c) @ (extra or Matrix.Identity(4)); return o
for i in range(4):
    z = .07+i*.128; m = (WOOD,WOOD2)[i%2]
    for q in (-1,1): part("board", (0,q*D/2,z), (W,.03,.122), m); part("board", (q*W/2,0,z), (.03,D,.122), m)
for q in (-1,1):
    for t in (-1,1): part("post", (q*(W/2+.012),t*(D/2+.012),Hh/2), (.075,.075,Hh+.01), WOOD2)
    part("rail", (0,q*(D/2+.022),.05), (W,.02,.07), WOOD2); part("rail", (0,q*(D/2+.022),Hh-.03), (W,.02,.06), WOOD2)
part("floor", (0,0,.03), (W,D,.03), WOOD)
lid = Matrix.Translation((0,D/2+.02,Hh)) @ Matrix.Rotation(math.radians(-24),4,"X")
for i in range(4): part("lid", (0,0,0), (W+.04,.03,.137), (WOOD,WOOD2)[i%2], lid @ Matrix.Translation((0,0,.07+i*.142)))
for q in (-.32,.32): part("lidbar", (0,0,0), (.07,.03,.55), WOOD2, lid @ Matrix.Translation((q,-.03,.285)))
WHITE, GREEN = mat("white",(226,224,212),.6,.06), mat("cross",(34,122,84),.6,.1)
part("aid", (.20,.10,.50), (.30,.16,.26), WHITE, Matrix.Rotation(.15,4,"Z"), .02)
for s in ((.15,.012,.05),(.05,.012,.15)): part("cross", (0,0,0), s, GREEN, Matrix.Translation((.20,.10,.52)) @ Matrix.Rotation(.15,4,"Z") @ Matrix.Translation((0,-.085,0)), 0)
part("handle", (.20,.10,.655), (.12,.03,.05), GREEN, Matrix.Rotation(.15,4,"Z"))
for x,y,z,m in ((-.02,-.16,.44,mat("can1",(170,60,40),.4,.1)),(.34,-.15,.42,mat("can2",(196,160,70),.4,.1)),(.14,-.17,.40,mat("can3",(90,120,150),.4,.1))):
    q = base @ V((x,y,z)); limb("can", [q-V((0,0,.09)), q+V((0,0,.09))], [.058,.058], m, 1, 14); limb("canlid", [q+V((0,0,.09)), q+V((0,0,.1))], [.053,.053], mat("tin",(190,190,186),.3,.05), 1, 14)
limb("bottle", [base @ V((-.05,.14,.35)), base @ V((-.05,.14,.60)), base @ V((-.05,.14,.70))], [.05,.045,.018], mat("bottle",(70,130,170),.2,.08), 1, 12)

q = base @ V((W/2+.10,-.66,0)); LAMP = bpy.data.materials.new("lamp"); LAMP.use_nodes = True; e = LAMP.node_tree.nodes["Principled BSDF"]; e.inputs["Emission Color"].default_value = (1,.62,.22,1); e.inputs["Emission Strength"].default_value = 9
limb("lampfoot", [q+V((0,0,.02)), q+V((0,0,.09))], [.085,.075], IRON); limb("lampglass", [q+V((0,0,.09)), q+V((0,0,.23))], [.055,.055], LAMP); limb("lamptop", [q+V((0,0,.23)), q+V((0,0,.31))], [.08,.03], IRON)
limb("lampring", [q+V((-.07,0,.25)), q+V((-.05,0,.38)), q+V((.05,0,.38)), q+V((.07,0,.25))], [.008]*4, IRON)
l = bpy.data.lights.new("lamp","POINT"); l.energy = 34; l.color = (1,.62,.28); l.shadow_soft_size = .06; o = bpy.data.objects.new("lamp",l); o.location = q+V((-.10,-.22,.42)); S.collection.objects.link(o)

SHIRT, NAVY = mat("shirt",(226,226,220),.9,.12,8), mat("navy",(34,40,58),.95,.3)
def uniform(p, ahead, tie=None):
    """A tie, a collar, a belt, and epaulettes with golden stripes. ahead: roughly where the chest faces."""
    spine = p["neck"]-p["pelvis"]; side = (p["shR"]-p["shL"]).normalized(); f = side.cross(spine).normalized(); f = f if f.dot(ahead) > 0 else -f; s = spine.normalized()
    at = lambda t, d: p["pelvis"].lerp(p["neck"], t)+(p.get("belly", p["pelvis"].lerp(p["neck"],.45))-p["pelvis"].lerp(p["neck"],.45))*(1-abs(t-.45)*1.8)+f*d
    TIE = mat("tie",(34,66,150),.7,.15); a, b, c, e = at(.95,.105), at(.78,.150), at(.45,.142), at(.36,.140)
    limb("tie", tie or [a, b, c, e], [.024,.034,.046,.014], TIE, .35, 6); blob("knot", tuple(at(.965,.098)), (.028,.022,.028), TIE)
    for q in (-1,1): limb("collar", [at(1.0,.055)+side*q*.055, at(.93,.115)+side*q*.022], [.030,.020], SHIRT, .5)
    r = [(.178,.130),(.176,.128)]; loft("belt", [[at(t,0)+side*math.cos(k*math.pi/4)*w+f*math.sin(k*math.pi/4)*d for k in range(8)] for t,(w,d) in zip((.02,.09),r)], mat("black",(16,16,20),.8,.1))
    for a in "LR":
        c = p["sh"+a].lerp(p["neck"],.22); d = (p["sh"+a]-p["neck"]).normalized(); up_ = (p["neck"]-p["pelvis"]).normalized()
        o, u = frame(d, up_); m = Matrix((d,o,u)).transposed().to_4x4()
        cube("epaulette", c+u*.052, (.13,.062,.022), mat("black",(16,16,20),.8,.1), m)
        for k in (.012,.036): cube("stripe", c+u*.054+d*k, (.012,.066,.024), mat("gold",(220,170,50),.4,.1), m)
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
# ---- One of the crew lies on the back, the other one leans over ----
BX, BY = 1.47, -3.50
B = lambda x,y,z: (BX+x*math.cos(.46)-y*math.sin(.46), BY+x*math.sin(.46)+y*math.cos(.46), z)
uniform(person("body", {"pelvis": B(.05,0,.13), "neck": B(-.50,.02,.15), "head": B(-.68,.02,.13), "belly": B(-.2,.01,.16),
    "shL": B(-.44,-.20,.14), "shR": B(-.44,.22,.14), "elL": B(-.62,-.46,.07), "elR": B(-.70,.42,.08), "haL": B(-.42,-.66,.05), "haR": B(-.92,.30,.06),
    "hiL": B(.10,-.10,.12), "hiR": B(.10,.10,.12), "knL": B(.52,-.18,.17), "knR": B(.50,.16,.30), "foL": B(.92,-.20,.08), "foR": B(.80,.22,.08),
    "toeL": B(1.0,-.28,.20), "toeR": B(.98,.24,.10)}, DEAD, SHIRT, NAVY, BOOT, HAIR, B(-.72,-.35,1))[0], V((0,0,1)), [V(B(-.46,.0,.27)), V(B(-.37,-.09,.295)), V(B(-.29,-.185,.235)), V(B(-.24,-.245,.10))])
uniform(person("zombie", {"pelvis": B(-.05,.52,.36), "neck": B(-.12,.36,.92), "head": B(-.17,.24,1.075), "belly": B(-.07,.52,.64),
    "shL": B(-.33,.38,.84), "shR": B(.09,.34,.84), "elL": B(-.47,.16,.66), "elR": B(.16,.06,.66), "haL": B(-.30,.03,.86), "haR": B(-.06,-.03,.84),
    "hiL": B(-.15,.52,.34), "hiR": B(.06,.52,.34), "knL": B(-.36,.18,.12), "knR": B(.26,.16,.12), "foL": B(-.26,.66,.10), "foR": B(.18,.68,.10),
    "toeL": B(-.26,.82,.03), "toeR": B(.18,.84,.03)}, ROT, mat("shirt2",(196,190,172),.9,.3,8), NAVY, BOOT, mat("hair2",(44,38,30),.95,.35,30), B(-.42,-.62,.86), None, mat("paleeye",(240,236,200),.4,.05))[0], V((-.25,-1,.1)))
h = V(B(-.17,.24,1.075)); cap(tuple(h), V(B(-.42,-.62,.86))-h+V((0,0,.10)), (0.04,.1,1), 1.22)
cap((CX-.06,CY-1.0,.115), (-.10,-.80,.62), (.13,.60,.80), 1.5)
MEAT, BONE = mat("meat",(150,26,20),.35,.45,16), mat("bone",(214,200,168),.6,.1)
c = B(-.245,.045,.925)
for x,y,z,a,b,d in ((0,0,0,.085,.055,.045),(.07,-.01,-.02,.06,.045,.045),(-.06,-.02,-.045,.05,.045,.065)): blob("meat", (c[0]+x,c[1]+y,c[2]+z), (a,b,d), MEAT, None, 2, .35)
limb("bone", [V(c)+V((.10,-.02,-.02)), V(c)+V((.21,-.03,.03))], [.016,.022], BONE)
for x,z,l in ((-.09,-.11,.20),(.06,-.08,.24),(.11,-.07,.09)): limb("drip", [V(c)+V((x,-.03,z)), V(c)+V((x,-.03,z-l*.6)), V(c)+V((x,-.03,z-l))], [.013,.006,.011], BLOOD)
for x,z in ((-.09,-.40),(.06,-.44),(-.03,-.30)): blob("drop", tuple(V(c)+V((x,-.03,z))), (.012,.012,.02), BLOOD, None, 1)
blob("chin", B(-.205,.145,.965), (.05,.04,.05), BLOOD, None, 1, .3); blob("bib", B(-.225,.215,.85), (.045,.03,.05), BLOOD, None, 2, .4)
# Not more blood than the story needs.
blob("bloodpool", B(-.15,-.30,.012), (.46,.28,.012), BLOOD, None, 3, .5); blob("wound", B(-.17,-.03,.275), (.15,.10,.035), BLOOD, None, 2, .5)
blob("wound", B(-.15,-.03,.29), (.08,.05,.035), MEAT, None, 2, .5)

# ---- The plane ----
def wreck(name, x, y, heading):
    before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f"{PARTS}/{name}.fbx")
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .75
    t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{PARTS}/{name}.png"); m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
    for o in set(bpy.data.objects)-before:
        if o.type == "MESH":
            o.data.materials.clear(); o.data.materials.append(m); w = Matrix.Translation((x,y,0)) @ Matrix.Rotation(math.radians(heading+90),4,"Z"); o.matrix_world = w @ o.matrix_world
    return Matrix.Translation((x,y,0)) @ Matrix.Rotation(math.radians(heading),4,"Z")
plane = wreck("recon", .75, 2.2, 208); wing = wreck("recon_wing", -3.3, 1.3, 20)

# ---- Ground: earth, grass, a furrow behind the plane ----
def height(x,y): return .10*noise.noise(V((x*.35,y*.35,0)))+.035*noise.noise(V((x*1.7,y*1.7,3))) if y > -.5 else .02*noise.noise(V((x*1.7,y*1.7,3)))
n = 110; ext = 46
vs = [((i/n-.5)*ext, (j/n)*ext-9, height((i/n-.5)*ext,(j/n)*ext-9)-.02) for j in range(n+1) for i in range(n+1)]
mesh("earth", vs, [[j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i] for j in range(n) for i in range(n)], mat("earth",(66,60,38),1,.4,1.2), True)
def bare(x,y):
    a = V((x,y,0)); q = plane.inverted() @ a
    if abs(q.y) < .9 and -9 < q.x < 3.4: return .8
    if (a-V((CX-.12,CY-1.05,0))).length < .34: return .93
    if (a-V((CX-.3,CY,0))).length < .55 or (a-V((BX,BY+.2,0))).length < .5: return .6
    return 0
blades = [[],[],[]]; faces = [[],[],[]]
for _ in range(90000):
    y = -7+27*random.random()**1.7; x = random.uniform(-1,1)*(2.2+(y+8)*.62)
    if random.random() < bare(x,y): continue
    far = 1+max(0,y)*.06; h = random.uniform(.07,.24)*far*(.7+.8*(noise.noise(V((x*.6,y*.6,9)))+.5)); w = .009*far; a = random.uniform(0,6.28); l = random.uniform(-.09,.09)
    k = random.choices((0,1,2),(5,4,2))[0]; v = blades[k]; i = len(v); z = height(x,y)-.02
    v += [(x-math.cos(a)*w,y-math.sin(a)*w,z),(x+math.cos(a)*w,y+math.sin(a)*w,z),(x+l,y+random.uniform(-.09,.09),z+h)]; faces[k].append([i,i+1,i+2])
for k,c in enumerate(((92,104,44),(122,122,56),(150,132,74))): mesh("grass", blades[k], faces[k], mat(f"grass{k}",c,1,.2,2))
for _ in range(70):
    q = plane @ V((random.uniform(-7,4),random.gauss(0,1.3),0)); blob("clod", (q.x,q.y,height(q.x,q.y)), (random.uniform(.04,.13),)*2+(random.uniform(.03,.08),), mat("clod",(48,40,28),1,.3), None, 1, .5)
# Bare trees far away
BARK = mat("bark",(40,38,38),1,.2)
def tree(p, d, l, r, depth):
    e = p+d*l; limb("tree", [p, p.lerp(e,.5)+V((random.uniform(-.05,.05)*l,0,0)), e], [r, r*.8, r*.6], BARK, 1, 5)
    if depth:
        for _ in range(3): tree(p.lerp(e, random.uniform(.55,1)), (d+V((random.uniform(-.8,.8),random.uniform(-.5,.5),random.uniform(-.1,.5)))).normalized(), l*random.uniform(.5,.75), r*.55, depth-1)
for x,y in ((-9,15),(-6.2,19),(-12,20),(7.5,17),(10.5,14),(13,20),(4.4,22),(-2.5,24)): tree(V((x,y,0)), V((random.uniform(-.1,.1),0,1)), random.uniform(1.8,2.6), .16, 3)

# ---- Smoke and flames ----
def volume(name, color, density, scale, emission=None, threshold=(.42,.62)):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); o = n.nodes.new("ShaderNodeOutputMaterial"); v = n.nodes.new("ShaderNodeVolumePrincipled")
    v.inputs["Color"].default_value = (*color,1); c = n.nodes.new("ShaderNodeTexCoord"); t = n.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = scale; t.inputs["Detail"].default_value = 5; t.inputs["Distortion"].default_value = .6
    r = n.nodes.new("ShaderNodeMapRange"); r.inputs[1].default_value, r.inputs[2].default_value = threshold; r.inputs[3].default_value = 0; r.inputs[4].default_value = density
    n.links.new(c.outputs["Object"], t.inputs["Vector"]); n.links.new(t.outputs[0], r.inputs[0]); n.links.new(r.outputs[0], v.inputs["Density"])
    if emission: v.inputs["Emission Color"].default_value = (*emission[0],1); n.links.new(r.outputs[0], v.inputs["Emission Strength"]); r.inputs[4].default_value = emission[1]; v.inputs["Density"].default_value = 0; n.links.remove(v.inputs["Density"].links[0])
    n.links.new(v.outputs[0], o.inputs["Volume"]); return m
nose = plane @ V((2.7,0,.75))
def puff(c, r, density, color):
    """A soft ball of smoke with ragged edges."""
    m = bpy.data.materials.new("puff"); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); o = n.nodes.new("ShaderNodeOutputMaterial"); v = n.nodes.new("ShaderNodeVolumePrincipled")
    v.inputs["Color"].default_value = (*color,1); g = n.nodes.new("ShaderNodeNewGeometry"); d = n.nodes.new("ShaderNodeVectorMath"); d.operation = "DISTANCE"; d.inputs[1].default_value = c
    t = n.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 1.9/r**.7; t.inputs["Detail"].default_value = 7; t.inputs["Roughness"].default_value = .62
    n.links.new(g.outputs["Position"], d.inputs[0]); n.links.new(g.outputs["Position"], t.inputs["Vector"])
    def math_(op, a, b):
        q = n.nodes.new("ShaderNodeMath"); q.operation = op
        for k,x in enumerate((a,b)):
            if hasattr(x,"links"): n.links.new(x, q.inputs[k])
            else: q.inputs[k].default_value = x
        return q.outputs[0]
    e = math_("SUBTRACT", 1.0, math_("DIVIDE", d.outputs["Value"], r))              # 1 in the middle, 0 at the rim
    q = math_("SUBTRACT", math_("ADD", e, math_("MULTIPLY", math_("SUBTRACT", t.outputs[0], .5), 2.6)), .30)
    w = n.nodes.new("ShaderNodeClamp"); n.links.new(math_("MULTIPLY", q, 3.2), w.inputs[0])
    n.links.new(math_("MULTIPLY", w.outputs[0], density), v.inputs["Density"]); n.links.new(v.outputs[0], o.inputs["Volume"])
    blob("puff", c, (r,r,r), m, None, 3)
path = [nose+V((x,y,z)) for x,y,z in ((0,0,-.05),(.05,.05,.6),(.25,.15,1.5),(.65,.3,2.6),(1.25,.5,3.9),(2.1,.8,5.6),(3.3,1.2,7.6))]
for k in range(30):
    t = (k/29)**.8*(len(path)-1.001); i = int(t); c = path[i].lerp(path[i+1], t-i); f = t/(len(path)-1); rr = .20+1.35*f
    c = c+V((random.uniform(-.3,.3)*rr, random.uniform(-.25,.25)*rr, random.uniform(-.15,.15)*rr)); g = .012+.05*f
    puff(tuple(c), rr*random.uniform(.9,1.25), 11*(1-f)**1.6/rr**.6+.55, (g*1.05,g,g*.98))
FIRE = bpy.data.materials.new("fire"); FIRE.use_nodes = True
def fire_material():
    """Yellow where one looks into it, orange and thin at the rim, thinner towards the tips."""
    n = FIRE.node_tree; n.nodes.clear(); o = n.nodes.new("ShaderNodeOutputMaterial"); e = n.nodes.new("ShaderNodeEmission"); t = n.nodes.new("ShaderNodeBsdfTransparent"); m = n.nodes.new("ShaderNodeMixShader")
    f = n.nodes.new("ShaderNodeLayerWeight"); f.inputs[0].default_value = .5; c = n.nodes.new("ShaderNodeValToRGB"); k = c.color_ramp.elements
    k[0].position, k[0].color = .10, (1,.50,.03,1); k[1].position, k[1].color = .75, (.80,.035,.0,1); q = k.new(.42); q.color = (1,.15,.0,1)
    a = n.nodes.new("ShaderNodeAttribute"); a.attribute_name = "rise"; h = n.nodes.new("ShaderNodeMath"); h.operation = "MULTIPLY"; g = n.nodes.new("ShaderNodeMapRange"); g.inputs[1].default_value, g.inputs[2].default_value, g.inputs[3].default_value, g.inputs[4].default_value = .55, 1, 1, 0
    n.links.new(f.outputs["Facing"], c.inputs[0]); n.links.new(c.outputs[0], e.inputs[0]); e.inputs[1].default_value = .62; n.links.new(f.outputs["Facing"], g.inputs[0])
    n.links.new(g.outputs[0], h.inputs[0]); n.links.new(a.outputs["Fac"], h.inputs[1]); n.links.new(h.outputs[0], m.inputs[0]); n.links.new(t.outputs[0], m.inputs[1]); n.links.new(e.outputs[0], m.inputs[2]); n.links.new(m.outputs[0], o.inputs[0])
fire_material()
def tongue(c, h, w, lean, phase):
    rings, rise = [], []
    for i in range(15):
        t = i/14; q = w*(math.sin(math.pi*min(1,t*.95+.16))**.8*(1-t)**.55+.004)
        o = V((lean*t*t*h+.10*h*math.sin(t*7+phase)*t, .05*h*math.cos(t*6+phase)*t, t*h))
        rings.append([V(c)+o+V((math.cos(a)*q*(1+.18*math.sin(2*a+phase+t*5)), math.sin(a)*q, 0)) for a in (6.283*j/14 for j in range(14))]); rise += [min(1,1.25-t*.95)*min(1,t*5+.25)]*14
    o = loft("flame", rings, FIRE); at = o.data.attributes.new("rise","FLOAT","POINT")
    for i,x in enumerate(rise): at.data[i].value = x
def flame(c, s):
    for k in range(7):
        a = k*2.4; d = .20*s*(k/6)**.6; tongue((c[0]+math.cos(a)*d, c[1]+math.sin(a)*d*.6, c[2]), s*random.uniform(.45,1.0)*(1.25-k*.09), s*random.uniform(.10,.17), .22, k*1.7+c[0])
    l = bpy.data.lights.new("f","POINT"); l.energy = 95*s; l.color = (1,.40,.10); l.shadow_soft_size = .3; o = bpy.data.objects.new("f",l); o.location = V(c)+V((0,-.75,s*.9)); S.collection.objects.link(o)
root = plane @ V((.7,-.85,1.35))
for d,s in (((0,0,-.05),1.55),((.38,.1,-.08),1.1),((-.40,.05,-.1),.95)): flame(tuple(root+V(d)), s)
t = wing @ V((-1.6,0,.3)); flame(tuple(t), .9); flame(tuple(nose+V((.10,-.35,-.62))), .7)

# The moon and some stars
MOON = bpy.data.materials.new("moon"); MOON.use_nodes = True; e = MOON.node_tree.nodes["Principled BSDF"]; e.inputs["Emission Color"].default_value = (.80,.88,1,1); e.inputs["Emission Strength"].default_value = 1.6; e.inputs["Base Color"].default_value = (0,0,0,1)
blob("moon", (13.5,48,21.5), (1.7,1.7,1.7), MOON, None, 3)
for _ in range(90): blob("star", (random.uniform(-30,30),50,random.uniform(10,34)), (random.choice((.05,.07,.10)),)*3, MOON, None, 1)
# ---- Light and air: night, the fire behind ----
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; n = w.node_tree; g = n.nodes.new("ShaderNodeTexCoord"); sep = n.nodes.new("ShaderNodeSeparateXYZ"); r = n.nodes.new("ShaderNodeValToRGB")
n.links.new(g.outputs["Generated"], sep.inputs[0]); n.links.new(sep.outputs[2], r.inputs[0]); e = r.color_ramp.elements
e[0].position, e[0].color = .0, (*srgb(74,96,124),1); e[1].position, e[1].color = .42, (*srgb(16,24,46),1); n.links.new(r.outputs[0], n.nodes["Background"].inputs[0]); n.nodes["Background"].inputs[1].default_value = .55
sun = bpy.data.lights.new("sun","SUN"); sun.energy = .55; sun.angle = .03; sun.color = (.55,.72,1); so = bpy.data.objects.new("sun",sun)
rim = bpy.data.lights.new("rim","AREA"); rim.energy = 34; rim.size = 2; rim.color = (1,.78,.50); ro = bpy.data.objects.new("rim",rim); ro.location = (.3,-5.6,1.9); ro.rotation_euler = (V((1.3,-2.8,.9))-V(ro.location)).to_track_quat("-Z","Y").to_euler(); S.collection.objects.link(ro)
so = so; so.rotation_euler = (math.radians(58),0,math.radians(-52)); S.collection.objects.link(so)
fog = cube("fog", (0,20,4), (70,40,9), None or volume("fog",(.55,.66,.80),.012,.12,None,(.2,.8))); 
cam = bpy.data.cameras.new("c"); cam.lens = 40; co = bpy.data.objects.new("c",cam); S.collection.objects.link(co); S.camera = co
co.location = (.05,-8.6,1.85); co.rotation_euler = (V((.05,0,.96))-V(co.location)).to_track_quat("-Z","Y").to_euler()
cam.dof.use_dof = True; cam.dof.focus_distance = 4.6; cam.dof.aperture_fstop = 4
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True; S.cycles.volume_step_rate = 2 if SIZE < 900 else 1; S.cycles.max_bounces = 5; S.cycles.transparent_max_bounces = 40; S.cycles.volume_bounces = 0
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - High Contrast"; S.view_settings.exposure = 1.15
S.render.resolution_x, S.render.resolution_y = SIZE, SIZE*27//32; S.render.filepath = OUT; bpy.ops.render.render(write_still=True)
