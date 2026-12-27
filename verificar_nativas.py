"""Check both formats. Optional argument: extracted JBRJ Darwin Core directory."""

import csv
import sys
from pathlib import Path

import bpy as b
from mathutils import Vector

folder = Path(__file__).resolve().parent / "nativas"
with open(folder / "catalogo.csv") as f:
    rows = list(csv.DictReader(f))
assert len({row["modelo"] for row in rows}) == 36
species = {row["FB"]: row["especie"] for row in rows}
assert len(species) == 12
args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
if args:

    def records(table):
        with open(Path(args[0]) / (table + ".txt")) as f:
            yield from csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)

    native = {
        r["id"]
        for r in records("distribution")
        if r["locationID"] == "BR-MA" and r["establishmentMeans"] == "Nativa"
    }
    accepted = {
        r["id"]: r["genus"] + " " + r["specificEpithet"]
        for r in records("taxon")
        if r["id"] in species and r["taxonomicStatus"] == "NOME_ACEITO"
    }
    assert species == accepted and species.keys() <= native
    print("12 native taxa confirmed", flush=True)
atlas = (folder / "Nativas.png").read_bytes()
for row in rows:
    for ext in ("fbx", "glb"):
        path = folder / (row["modelo"] + "." + ext)
        assert atlas in path.read_bytes(), path
        b.ops.wm.read_factory_settings(use_empty=True)
        importer = b.ops.import_scene.fbx if ext == "fbx" else b.ops.import_scene.gltf
        importer(filepath=str(path))
        (obj,) = [o for o in b.context.scene.objects if o.type == "MESH"]
        mesh = obj.data
        mesh.calc_loop_triangles()
        assert len(mesh.loop_triangles) == int(row["triangulos"]), path
        assert all(f.area > 1e-12 for f in mesh.polygons), path
        assert mesh.uv_layers and len(mesh.materials) == 1
        assert (
            obj.dimensions
            - Vector(float(row[k]) for k in ["largura_m", "profundidade_m", "altura_m"])
        ).length < 0.001, path
        assert obj.matrix_world.translation.length < 0.001
        assert abs(min((obj.matrix_world @ v.co).z for v in mesh.vertices)) < 0.001, (
            path
        )
print("72 exports OK")
