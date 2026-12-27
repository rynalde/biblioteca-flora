"""Render the twelve trios at a consistent scale within each species."""

import csv
from pathlib import Path

import bpy as b
from mathutils import Vector as V

out = Path(__file__).resolve().parent / "nativas"
b.ops.wm.open_mainfile(filepath=str(out / "Nativas.blend"))
sc = b.context.scene
cam = sc.camera
sc.cycles.samples = 5
sc.render.resolution_x = 1240
sc.render.resolution_y = 490
with open(out / "catalogo.csv") as f:
    plants = [sc.objects[row["modelo"]] for row in csv.DictReader(f)]
for o in plants:
    o.hide_render = True
for i in range(12):
    trio = plants[3 * i : 3 * i + 3]
    tilt = 0.74 if i in [0, 1, 3, 4, 5, 11] else 0.29
    width = sum(o.dimensions.x for o in trio)
    height = max(o.dimensions.z + o.dimensions.y * tilt for o in trio)
    zoom = min(10.2 / width, 3.86 / height)
    left = -(width * zoom + 1.35) / 2
    for o in trio:
        o.hide_render = False
        lo, hi = V(o.bound_box[0]), V(o.bound_box[6])
        o.location = (left - lo.x * zoom, -(hi.y + lo.y) * 0.5 * zoom, 0)
        left += (hi.x - lo.x) * zoom + 0.675
        o.scale = (zoom,) * 3
    center = V((0, 0, max(o.bound_box[6][2] for o in trio) * zoom * 0.47))
    cam.location = center + V((0, -30, tilt * 30))
    cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = 12.4
    sc.render.filepath = str(out / (trio[0].name.split("_")[0] + ".png"))
    b.ops.render.render(write_still=True)
    for o in trio:
        o.hide_render = True
