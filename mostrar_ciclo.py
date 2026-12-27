"""Render twelve comparison sheets from the saved collection."""

from pathlib import Path

import bpy as b
from mathutils import Vector as V

out = Path(__file__).resolve().parent / "ciclo"
b.ops.wm.open_mainfile(filepath=str(out / "Ciclo.blend"))
scene = b.context.scene
cam = scene.camera
scene.cycles.samples = 5
items = {o.name: o for o in scene.objects if o.get("categoria")}
for o in items.values():
    o.animation_data_clear()
    o.hide_render = True


def plate(label, names, width, height, angle=0.13, zoom=None):
    scene.render.resolution_x = 1440
    scene.render.resolution_y = height
    for i, name in enumerate(names):
        obj = items[name]
        obj.hide_render = False
        obj.rotation_euler = (0, 0, 0)
        obj.scale = (1, 1, 1)
        lo, hi = V(obj.bound_box[0]), V(obj.bound_box[6])
        scale = (
            min(
                0.89 * width / len(names) / (hi.x - lo.x),
                0.84 * width * height / 1440 / (hi.z - lo.z + angle * (hi.y - lo.y)),
            )
            if zoom is None
            else zoom[i]
        )
        if label.endswith("-vida"):
            scale = min(
                scale, [0.92, 1.52, 2.45, 4.12, 4.24, 4.32, 4.38, 4.32, 3.94][i] / hi.z
            )
        obj.scale = (scale,) * 3
        obj.location = (
            V((width * ((i + 0.5) / len(names) - 0.5), 0, 0))
            - V(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)) * scale
        )
    target = V((0, 0, width * height / 1440 * 0.42))
    cam.location = target + V((0, -32, angle * 32))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = width
    scene.render.filepath = str(out / (label + ".png"))
    b.ops.render.render(write_still=True)
    for name in names:
        items[name].hide_render = True


for s in ["Babacu", "Coqueiro", "Arariba", "Bananeira"]:
    # Renders use display scales, original dimensions are in catalogo.csv.
    plate(
        s + "-frutos",
        [
            s + "_" + n
            for n in (
                ["Verde", "Maduro", "Metade", "CachoMaduro"]
                if s in ["Babacu", "Coqueiro"]
                else ["Flor", "Verde", "Maduro", "CachoMaduro"]
            )
        ],
        10,
        580,
        0.19,
    )
    plate(
        s + "-vida",
        [
            s + "_" + n
            for n in [
                "Broto",
                "Muda",
                "Jovem",
                "Adulto",
                "Floracao",
                "FrutosVerdes",
                "FrutosMaduros",
                "Senescente",
                "Seco",
            ]
        ],
        18,
        475,
        0.08,
    )
    plate(
        s + "-folhas",
        [
            s + "_Folha_" + n
            for n in ["Nova", "Verde", "Amarela", "Seca", "Caindo", "Caida"]
        ],
        13,
        340,
        0.83,
    )
