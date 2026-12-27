"""Example riverbank made with linked copies of the B3 native plants."""

from math import sin, tau
from pathlib import Path
from random import Random

import bpy as b
from mathutils import Vector

out = Path(__file__).resolve().parent / "nativas"
b.ops.wm.open_mainfile(filepath=str(out / "Nativas.blend"))
sc = b.context.scene
rng = Random(317)
originals = {o.name: o for o in sc.objects if o.get("taxon")}
for obj in originals.values():
    obj.hide_render = True
    obj.hide_set(True)
b.data.objects["Studio floor"].hide_render = True
b.data.objects["Studio floor"].hide_set(True)


def material(name, color, rough=0.8):
    mat = b.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.roughness = rough
    return mat


def shore(x):
    return 0.42 * sin(x * 1.4) + 0.16 * sin(2.3 * x) + 0.21 * x


def height(t):
    return min(0.46, t * 0.23) if t < 1.8 else 0.414 + (t - 1.8) * 0.11


ground = [
    material("Areia", (0.42, 0.29, 0.147)),
    material("Barro", (0.26, 0.16, 0.071)),
    material("Musgo", (0.13, 0.154, 0.043)),
]
points = []
faces = []
levels = [-1, 0, 0.32, 0.6, 1, 1.8, 3, 5, 8, 12]
for i in range(101):
    x = (i - 50) * 0.2
    for j, t in enumerate(levels):
        points.append((x, shore(x) + t, height(t)))
        k = len(points) - 1
        if i and j:
            faces.append((k - 11, k - 1, k, k - 10))
mesh = b.data.meshes.new("Barranco")
mesh.from_pydata(points, [], faces)
bank = b.data.objects.new("Margem", mesh)
sc.collection.objects.link(bank)
for m in ground:
    mesh.materials.append(m)
for f in mesh.polygons:
    f.material_index = 0 if f.index % 9 < 3 else 1 if f.index % 9 < 5 else 2
b.ops.mesh.primitive_plane_add(size=50)
water = b.context.object
water.name = "Rio"
mat = material("Água", (0.026, 0.20, 0.19), 0.19)
mat.use_nodes = True
mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (
    0.018,
    0.143,
    0.123,
    1,
)
mat.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.26
nodes = mat.node_tree.nodes
links = mat.node_tree.links
noise = nodes.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value = 4
links.new(nodes.new("ShaderNodeTexCoord").outputs["Object"], noise.inputs["Vector"])
bump = nodes.new("ShaderNodeBump")
bump.inputs["Strength"].default_value = 0.22
bump.inputs["Distance"].default_value = 0.035
links.new(noise.outputs["Fac"], bump.inputs["Height"])
links.new(bump.outputs["Normal"], nodes.get("Principled BSDF").inputs["Normal"])
water.data.materials.append(mat)


def place(key, x, t, size, form="Grupo"):
    obj = originals[key + "_" + form].copy()
    sc.collection.objects.link(obj)
    obj.hide_render = False
    obj.hide_set(False)
    obj.location = (x, shore(x) + t, 0.002 if key == "Ninfeia" else height(t) - 0.022)
    obj.rotation_euler.z = rng.random() * tau
    obj.scale = (size,) * 3


for i in range(88):
    x = rng.uniform(-6, 6)
    t = rng.uniform(2.3, 7.6)
    place(
        rng.choice(["PimentaMacaco", "CanelaVelho", "Heliconia"]),
        x,
        t,
        rng.uniform(1, 1.8),
    )
for i in range(105):
    x = rng.uniform(-5, 5)
    t = rng.uniform(0.48, 2.7)
    place(
        rng.choice(["GramaTapete", "CapimForquilha", "GramaTapete"]),
        x,
        t,
        rng.uniform(0.68, 1.3),
    )
for i, key in enumerate(["Chanana", "Salsa", "Vedelia", "Dormideira"]):
    for j in range(6):
        place(
            key,
            rng.uniform(-4, 4),
            rng.uniform(0.56, 1.85),
            rng.uniform(0.76, 1.15),
            "Adulta" if j % 2 else "Grupo",
        )
for x in [-3.2, -2.8, -1.9, 0.21, 1.6, 2.4, 3.2]:
    place("Junco", x, 0.16, 0.82)
for x in [-3.22, 1.94, 3.4]:
    place("Aninga", x, 0.29, 1)
for x, t, size in [
    (-1.35, -1.05, 0.8),
    (1, -1.7, 0.8),
    (2, -1.13, 0.52),
    (-3.6, -0.97, 0.68),
]:
    place("Ninfeia", x, t, size)
for x in [-2.55, 0.94, 3.53]:
    place("Heliconia", x, 1.5, 1)
pebble = material("Seixo", (0.24, 0.199, 0.14))
for i in range(84):
    x = rng.uniform(-5, 5)
    t = rng.uniform(0.03, 0.67)
    b.ops.mesh.primitive_ico_sphere_add(
        subdivisions=1,
        radius=rng.uniform(0.027, 0.146),
        location=(x, shore(x) + t, height(t)),
    )
    o = b.context.object
    o.scale = (1.45, 1, 0.67)
    o.data.materials.append(pebble)
sc.world.color = (0.37, 0.48, 0.58)
b.ops.object.light_add(type="SUN")
sun = b.context.object
sun.rotation_euler = (0.47, -0.69, -0.51)
sun.data.energy = 2.2
sun.data.angle = 0.16
cam = sc.camera
cam.data.type = "PERSP"
cam.data.lens = 44
cam.location = (1, -7.55, 3.33)
cam.rotation_euler = (
    (Vector((0, 0.53, 0.58)) - cam.location).to_track_quat("-Z", "Y").to_euler()
)
sc.render.filepath = "//Margem.png"
sc.render.resolution_x = 1536
sc.render.resolution_y = 864
sc.cycles.samples = 10
b.context.preferences.filepaths.save_version = 0
b.ops.wm.save_as_mainfile(filepath=str(out / "Margem.blend"), compress=True)
b.ops.render.render(write_still=True)
