# Bakes the parts of plane.py to one texture each and writes them for the game.
# Run: blender -b -P export.py -- <output folder>
import bpy, math, os, sys
from mathutils import Matrix, Vector
OUT = sys.argv[sys.argv.index("--") + 1]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import plane, recon, weather

SIZE = 1024

# How each part lies: turn, pitch, roll, and the height of its origin. Along the X axis is forward for the game.
LIE = {"front": (0, 5, 6, 1.3), "tail": (0, -3, -7, 1.25), "wing_a": (-90, 0, -4, .8), "wing_b": (90, 3, 5, .8), "recon": (0, 7, -9, .78), "recon_wing": (-90, 0, -5, .42)}
# Engines and broken wing roots, where fires and smoke go.
SPOTS = {"front": {"rootLeft": (-1.7, 1.0, 1.4), "rootRight": (-1.7, -1.0, 1.4)}, "wing_a": {"inner": (1.3, 1.9, .1), "outer": (1.3, 4.2, .1), "root": (0, .5, .1)},
         "wing_b": {"engine": (1.2, -1.6, .1), "root": (0, -.4, .1)}, "recon": {"engine": (2.4, 0, .1), "root": (.35, .7, .85)}, "recon_wing": {"root": (0, .3, .05)}, "tail": {}}
scene = bpy.context.scene
scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = 8
for ob in (plane.front, plane.tail, plane.wing_a, plane.wing_b, recon.body, recon.wing):
    bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    for m in list(ob.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    turn, pitch, roll, z = LIE[ob.name]
    r = lambda d, a: Matrix.Rotation(math.radians(d), 4, a)
    ob.data.transform(Matrix.Translation((0, 0, z)) @ r(pitch, "Y") @ r(roll, "X") @ r(turn, "Z") if "wing" in ob.name else Matrix.Translation((0, 0, z)) @ r(pitch, "Y") @ r(roll, "X"))
    # What would be below the ground is pressed flat: the game draws the ground over it.
    for v in ob.data.vertices: v.co.z = max(v.co.z, .03 + .02 * (v.co.z < -.1))
    lie = Matrix.Translation((0, 0, z)) @ r(pitch, "Y") @ r(roll, "X") @ (r(turn, "Z") if "wing" in ob.name else r(0, "Z"))
    vs = [v.co for v in ob.data.vertices]
    mid = (max(v.x for v in vs) + min(v.x for v in vs)) / 2
    # The game drives towards what is -Y here.
    ob.data.transform(r(-90, "Z") @ Matrix.Translation((-mid, 0, 0)))
    for spot, co in SPOTS[ob.name].items():
        q = r(-90, "Z") @ Matrix.Translation((-mid, 0, 0)) @ lie @ Vector(co)
        print(f"EXPORT spot {ob.name}.{spot}: along = {-q.y:.2f}, across = {-q.x:.2f}, up = {q.z:.2f}")
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.004)
    bpy.ops.object.mode_set(mode="OBJECT")
    # The other parts are in the same place and would throw shadows.
    for other in bpy.data.objects: other.hide_render = other is not ob
    maps = {}
    for kind in ("P0", "Col", "AO"):
        img = bpy.data.images.new(ob.name + kind, SIZE, SIZE, float_buffer=True); img.colorspace_settings.name = "Non-Color"
        for m in ob.data.materials:
            nt = m.node_tree; nt.nodes.clear()
            out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
            if kind == "Col" and m.name == "inside": em.inputs[0].default_value = (*plane.INSIDE, 1)
            else:
                at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = kind if kind != "AO" else "Col"
                nt.links.new(at.outputs["Vector" if kind == "P0" else "Color"], em.inputs[0])
            nt.links.new(em.outputs[0], out.inputs[0])
            n = nt.nodes.new("ShaderNodeTexImage"); n.image = img; nt.nodes.active = n
        scene.cycles.samples = 48 if kind == "AO" else 1
        bpy.ops.object.bake(type="AO" if kind == "AO" else "EMIT", margin=6)
        a = np.empty(SIZE * SIZE * 4, "f4"); img.pixels.foreach_get(a); maps[kind] = a.reshape(SIZE, SIZE, 4)[:, :, :3]
    rgb = weather.paint(maps["P0"], maps["Col"], maps["AO"][:, :, 0], plane.TEARS[ob.name], ob.name, plane)
    img = bpy.data.images.new(ob.name, SIZE, SIZE)
    img.pixels.foreach_set(np.dstack([rgb, np.ones((SIZE, SIZE))]).astype("f4").ravel())
    img.filepath_raw = f"{OUT}/{ob.name}.png"; img.file_format = "PNG"; img.save()
    # The game takes only the first mesh of a file, and every material becomes a mesh.
    for p in ob.data.polygons: p.material_index = 0
    while len(ob.data.materials) > 1: ob.data.materials.pop(index=1)
    for a in list(ob.data.color_attributes): ob.data.color_attributes.remove(a)
    ob.data.attributes.remove(ob.data.attributes['P0'])
    bpy.ops.export_scene.fbx(filepath=f"{OUT}/{ob.name}.fbx", use_selection=True, object_types={"MESH"}, axis_forward="Z", axis_up="Y",
                             bake_space_transform=True, apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)
    vs = [v.co for v in ob.data.vertices]
    print("EXPORT", ob.name, "tris", len(ob.data.polygons), [(round(min(v[i] for v in vs), 2), round(max(v[i] for v in vs), 2)) for i in range(3)])
