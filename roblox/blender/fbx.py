"""Cópias em .fbx para o Import 3D do Studio: 1 unidade = 1 stud, pé em Z = 0, textura embutida. Grava roblox/fbx/<planta>.fbx.

blender -b --factory-startup -P roblox/blender/fbx.py -- [planta ...]
"""
import bpy, shutil, sys, tempfile
from pathlib import Path
from mathutils import Matrix, Vector

METRO = 3.57
RAIZ = Path(__file__).resolve().parents[2]
pasta = RAIZ / "roblox/fbx"
pasta.mkdir(parents=True, exist_ok=True)
pedidas = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
# O .fbx guarda o caminho de onde a textura foi lida: exportar daqui evita gravar a pasta pessoal.
tmp = Path(tempfile.mkdtemp(prefix="flora-", dir="/tmp"))
for atlas in ("ciclo/Ciclo.png", "nativas/Nativas.png", "variants/Palette.png"):
    shutil.copy(RAIZ / atlas, tmp)


def caixa(ob):
    v = [ob.matrix_world @ p.co for p in ob.data.vertices]
    return [Vector(f(p[i] for p in v) for i in range(3)) for f in (min, max)]


def ler(operador, arq):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    operador(filepath=str(arq))
    bpy.context.view_layer.update()
    ob, = [o for o in bpy.data.objects if o.type == "MESH"]
    return ob


for origem, atlas in (("ciclo", "Ciclo.png"), ("novas", "Ciclo.png"), ("nativas", "Nativas.png"), ("variants", "Palette.png")):
    for glb in sorted((RAIZ / origem).glob("*.glb")):
        nome = glb.stem if origem != "variants" else "Variante_" + glb.stem
        if "Animada" in nome or pedidas and nome not in pedidas:
            continue
        ob = ler(bpy.ops.import_scene.gltf, glb)
        m = Matrix.Scale(METRO, 4) @ ob.matrix_world
        normais = [Vector(n.vector) for n in ob.data.corner_normals]
        rot = m.to_3x3().normalized()
        ob.parent = None
        ob.data.transform(m)
        ob.matrix_world = Matrix.Identity(4)
        ob.data.normals_split_custom_set([rot @ n for n in normais])
        ob.name = ob.data.name = nome
        for mat in ob.data.materials:
            for no in mat.node_tree.nodes:
                if no.type == "TEX_IMAGE":
                    no.image = bpy.data.images.load(str(tmp / atlas), check_existing=True)
        antes, faces = caixa(ob), sum(len(p.vertices) - 2 for p in ob.data.polygons)
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        saida = tmp / f"{nome}.fbx"
        bpy.ops.export_scene.fbx(filepath=str(saida), use_selection=True, object_types={"MESH"}, bake_anim=False, mesh_smooth_type="OFF",
                                 axis_forward="-Z", axis_up="Y", apply_scale_options="FBX_SCALE_ALL", path_mode="COPY", embed_textures=True)
        # Confere o arquivo lido de volta, não a cena que o gerou.
        ob = ler(bpy.ops.import_scene.fbx, saida)
        depois, lidas = caixa(ob), sum(len(p.vertices) - 2 for p in ob.data.polygons)
        assert lidas == faces and all((a - b).length < .01 for a, b in zip(antes, depois)) and ob.data.uv_layers and bpy.data.images, f"{nome}: o .fbx voltou diferente"
        assert str(Path.home()).encode() not in saida.read_bytes(), f"{nome}: caminho pessoal no .fbx"
        shutil.move(saida, pasta / saida.name)
        print(f"FBX {nome}: {lidas} triângulos, {[round(x, 2) for x in depois[1] - depois[0]]} studs", flush=True)
shutil.rmtree(tmp)
