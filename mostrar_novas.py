"""Contact sheet of the new species next to B3 trees. blender -b -P mostrar_novas.py -- out.png name[,name...]"""

import sys
from math import radians
from pathlib import Path

import bpy as b
from mathutils import Vector as V

here = Path(__file__).resolve().parent
target, names = sys.argv[sys.argv.index("--") + 1 :][:2]
b.ops.wm.read_factory_settings(use_empty=True)
scene = b.context.scene
x = 0
top = 0
for name in names.split(","):
    path = next(p for p in (here / "novas" / f"{name}.glb", here / "ciclo" / f"{name}.glb") if p.exists())
    b.ops.import_scene.gltf(filepath=str(path))
    obj = b.context.selected_objects[0]
    w = max(obj.dimensions.x, obj.dimensions.y)
    obj.location.x = x + w / 2
    x += w * 1.08 + 0.2
    top = max(top, obj.dimensions.z)
b.ops.mesh.primitive_plane_add(size=400)
ground = b.data.materials.new("chao")
ground.diffuse_color = (0.2, 0.26, 0.1, 1)
ground.use_nodes = True
ground.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.2, 0.26, 0.1, 1)
b.context.object.data.materials.append(ground)
sun = b.data.objects.new("sol", b.data.lights.new("sol", "SUN"))
sun.data.energy = 4
sun.rotation_euler = (radians(48), radians(12), radians(30))
scene.collection.objects.link(sun)
world = b.data.worlds.new("ceu")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.72, 0.9, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.75
cam = b.data.objects.new("cam", b.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.type = "ORTHO"
W, H = 1800, 760
cam.data.ortho_scale = max(x, top * 1.12 * W / H)
aim = V((x / 2, 0, top * 0.5))
cam.location = aim + V((0, -60, 14))
cam.rotation_euler = (aim - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 16
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x, scene.render.resolution_y = W, H
scene.render.filepath = target
b.ops.render.render(write_still=True)
