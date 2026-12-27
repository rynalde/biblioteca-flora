"""Check geometry and the palette after importing each export into Blender."""

from math import isfinite
from pathlib import Path

import bpy as b
from mathutils import Vector

base = Path(__file__).resolve().parent
variants = {
    "Arariba": ["Jovem", "Duplo", "Florido"],
    "Babacu": ["Jovem", "Curvo", "Frutos"],
    "Bananeira": ["Jovem", "Alta", "Touceira"],
}
models = [base / name for name in variants]
models.extend(
    base / "variants" / f"{name}_{label}"
    for name, labels in variants.items()
    for label in labels
)
for model in models:
    name = model.name
    reference = None
    for ext in ["glb", "fbx"]:
        b.ops.wm.read_factory_settings(use_empty=True)
        path = model.with_suffix("." + ext)
        assert (
            model.parent
            / ("Arariba.png" if name.startswith("Arariba") else "Palette.png")
        ).read_bytes() in path.read_bytes(), path
        importer = b.ops.import_scene.gltf if ext == "glb" else b.ops.import_scene.fbx
        importer(filepath=str(path))
        (obj,) = [o for o in b.context.scene.objects if o.type == "MESH"]
        mesh = obj.data
        assert len(mesh.uv_layers) and len(mesh.materials) == 1
        assert all(isfinite(c) for v in mesh.vertices for c in v.co)
        assert all(f.area > 1e-10 for f in mesh.polygons)
        assert obj.matrix_world.translation.length < 0.001
        assert abs(min((obj.matrix_world @ v.co).z for v in mesh.vertices)) < 0.001
        mesh.calc_loop_triangles()
        count = len(mesh.loop_triangles)
        dims = Vector(obj.dimensions)
        if reference:
            assert count == reference[0] and (dims - reference[1]).length < 0.001
        reference = count, dims
        print(path.name, count, "triangles", tuple(round(d, 3) for d in dims))
