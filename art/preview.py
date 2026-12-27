# Renders the exported parts as the game shows them. Run: blender -b -P preview.py -- <folder>
import bpy, math, sys
from mathutils import Matrix, Vector
D = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
def mat(name, tex=None, color=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = 1; b.inputs["Specular IOR Level"].default_value = 0
    if tex:
        t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(tex); m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
    else: b.inputs["Base Color"].default_value = (*color, 1)
    return m
for n, x, y, a in (("front", 5, 0, 9), ("tail", -5, 0, -14), ("wing_a", 1, 6, -70), ("wing_b", 0, -5, 115), ("recon", 9.5, -8.5, 25), ("recon_wing", 6.5, -11.2, 140)):
    before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f"{D}/{n}.fbx")
    for o in set(bpy.data.objects) - before:
        if o.type != "MESH": continue
        vs = [o.matrix_world @ v.co for v in o.data.vertices]
        o.data.materials.clear(); o.data.materials.append(mat(n, f"{D}/{n}.png"))
        # Forward is -Y after the import; the scene flies along X.
        o.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(90 - a), 4, "Z") @ o.matrix_world
bpy.ops.mesh.primitive_plane_add(size=90); bpy.context.object.data.materials.append(mat("g", None, (.13, .075, .022)))
bpy.ops.mesh.primitive_cylinder_add(radius=.22, depth=1.75, location=(-1, -7.5, .87)); bpy.context.object.data.materials.append(mat("p", None, (.4, .1, .06)))
l = bpy.data.lights.new("s", "SUN"); l.energy = 2.4; o = bpy.data.objects.new("s", l); o.rotation_euler = (.5, .1, .3); s.collection.objects.link(o)
w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .45
c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = 27; co = bpy.data.objects.new("c", c); s.collection.objects.link(co); s.camera = co
s.render.engine = "CYCLES"; s.cycles.samples = 32; s.cycles.use_denoising = False; s.view_settings.view_transform = "Standard"; s.render.resolution_x, s.render.resolution_y = 1400, 900
for name, yaw in (("a", -45), ("b", 45)):
    r = Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(60), 4, "X")
    co.matrix_world = Matrix.Translation(r @ Vector((0, 0, 60)) + Vector((0, 0, .8))) @ r; s.render.filepath = f"{D}/../view_{name}.png"; bpy.ops.render.render(write_still=True)
