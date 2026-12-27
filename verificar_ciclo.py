"""Round-trip the assets and measure motion of each animated leaf."""

import csv
from pathlib import Path

import bpy as b
from mathutils import Vector

folder = Path(__file__).resolve().parent / "ciclo"
texture = (folder / "Ciclo.png").read_bytes()
with open(folder / "catalogo.csv") as f:
    rows = list(csv.DictReader(f))
assert len(set(row["modelo"] for row in rows)) == 82


def load(path):
    b.ops.wm.read_factory_settings(use_empty=True)
    assert texture in path.read_bytes(), path
    importer = (
        b.ops.import_scene.gltf if path.suffix == ".glb" else b.ops.import_scene.fbx
    )
    importer(filepath=str(path))
    (obj,) = [o for o in b.context.scene.objects if o.type == "MESH"]
    assert obj.data.uv_layers and len(obj.data.materials) == 1
    return obj


for row in rows:
    name = row["modelo"]
    dims = Vector(float(row[k]) for k in ["largura_m", "profundidade_m", "altura_m"])
    for ext in ["glb", "fbx"]:
        path = folder / f"{name}.{ext}"
        print(path.name, flush=True)
        obj = load(path)
        mesh = obj.data
        mesh.calc_loop_triangles()
        assert len(mesh.loop_triangles) == int(row["triangulos"]) <= 10000
        assert all(f.area > 1e-11 for f in mesh.polygons), path
        assert (obj.dimensions - dims).length < 0.001
        assert obj.matrix_world.translation.length < 0.001
        assert abs(min((obj.matrix_world @ v.co).z for v in mesh.vertices)) < 0.001

clips = list(folder.glob("*_Animada.glb"))
assert len(clips) == 4
for path in clips:
    obj = load(path)
    heights = []
    for frame in range(1, 66):
        b.context.scene.frame_set(frame)
        heights.append(min((obj.matrix_world @ v.co).z for v in obj.data.vertices))
    print(path.name, heights[0], min(heights), heights[-1], flush=True)
    assert heights[0] > 3 and min(heights) > -0.01 and abs(heights[-1]) < 0.01
print("82 pairs + 4 animations OK")
