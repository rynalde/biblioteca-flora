"""Rebuild the three B3 trees with Blender 5.3 and Pillow."""

import os
from math import cos, sin, tau
from pathlib import Path
from random import Random

import bpy as b
from mathutils import Vector as V
from PIL import Image, ImageDraw

os.chdir(Path(__file__).resolve().parent)
b.ops.wm.read_factory_settings(use_empty=True)
scene = b.context.scene
rng = Random(318)
z = V((0, 0, 1))


def radial(a):
    return V((cos(a), sin(a), 0))


# Four rows of eight swatches: wood, canopy, feather palm and banana.
colors = """503727 644732 755138 815e42 906d4c 997557 a68465 b08c68
304123 3b522c 476132 526d38 607e42 70904e 85a15c 98b66b
233d24 2d4b2a 365930 406836 4b763f 608649 709856 8bad69
394522 4b5e28 596f30 69843b 79954b 89a757 9ab665 afc976""".split()
img = Image.new("RGB", (256, 128))
for i, col in enumerate(colors):
    x, y = i % 8 * 32, i // 8 * 32
    img.paste("#" + col, (x, y, x + 32, y + 32))
if __name__ == "__main__":
    img.save("Palette.png")
mat = b.data.materials.new("B3")
mat.use_nodes = True
tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
tex.image = b.data.images.load(os.path.abspath("Palette.png"))
tex.image.pack()
shader = mat.node_tree.nodes.get("Principled BSDF")
mat.node_tree.links.new(tex.outputs["Color"], shader.inputs["Base Color"])
shader.inputs["Roughness"].default_value = 0.92
# The second row holds the leaflets, with the petiole at the bottom.
atlas = img.resize((1024, 512), Image.Resampling.NEAREST)
draw = ImageDraw.Draw(atlas)
for c in range(8, 16):
    x = (c - 8) * 128 + 64
    rgb = bytes.fromhex(colors[c])

    def shade(delta):
        return tuple(max(0, v + delta - 16) for v in rgb)

    for i in range(128):
        draw.line((x - 64, 128 + i, x + 63, 128 + i), fill=shade(9 - i // 8))
    for sign in (-1, 1):
        for j in range(6):
            y = 232 - j * 15
            draw.line(
                [(x, y), (x + sign * 23, y - 7), (x + sign * 46, y - 19)],
                fill=shade(19),
                width=2,
            )
    draw.polygon([(x - 2, 255), (x, 132), (x + 2, 255)], fill=shade(46))
if __name__ == "__main__":
    atlas.save("Arariba.png")
canopy = mat.copy()
canopy.name = "Arariba"
tile = next(n for n in canopy.node_tree.nodes if n.type == "TEX_IMAGE")
tile.image = b.data.images.load(os.path.abspath("Arariba.png"))
tile.image.pack()
verts, faces, swatches = [], [], []
leaf_uv = {}


def leaflet(p, direction, color):
    # Oval outline with a curved tip and a crease along the midrib.
    side = direction.cross(z).normalized() * direction.length * rng.uniform(0.30, 0.36)
    rows = [[(p, 0, 0)] * 3]
    for t, width in ((0.29, 0.91), (0.68, 1)):
        mid = p + direction * t + z * (0.046 * sin(t * 3.14))
        rows.append(
            [
                (mid + side * k * width - z * (0.027 * abs(k)), k * width, t)
                for k in (-1, 0, 1)
            ]
        )
    rows.append([(p + direction - z * 0.035, 0, 1)] * 3)
    for a, bottom in zip(rows, rows[1:]):
        for j in (0, 1):
            corners = [a[j], a[j + 1], bottom[j + 1], bottom[j]]
            corners = list(dict((tuple(v), (v, u, t)) for v, u, t in corners).values())
            leaf_uv[len(faces)] = [
                ((color % 8 + 0.5 + 0.43 * u) / 8, 0.5 + (0.06 + 0.88 * t) / 4)
                for _, u, t in corners
            ]
            face([v for v, _, _ in corners], color)


def compound(center, angle, lift):
    d = radial(angle)
    across = z.cross(d)
    length = rng.uniform(0.46, 0.61)

    def axis(t):
        return center + d * length * t + z * (lift * t + 0.105 * sin(t * 3.14159))

    stem([axis(0), axis(0.5), axis(1)], [0.015, 0.009, 0.004], 9, 3)
    tint = max(9, min(14, 11 + round(lift * 4) + rng.choice([-1, 0, 1])))
    for t in (0.24, 0.53, 0.81):
        # Interpolate along the actual two straight sections of the rachis.
        base = (
            axis(0).lerp(axis(0.5), 2 * t)
            if t < 0.5
            else axis(0.5).lerp(axis(1), 2 * t - 1)
        )
        for sign in (-1, 1):
            vec = (
                across * sign * rng.uniform(0.24, 0.32)
                + d * (0.11 + 0.06 * t)
                - z * rng.uniform(0.08, 0.24)
            )
            leaflet(base, vec, tint + rng.choice([-1, 0, 0, 1]))
    leaflet(axis(1), d * 0.26 + z * (lift * 0.21 - 0.08), tint)


def face(points, c):
    start = len(verts)
    verts.extend(points)
    faces.append(tuple(range(start, len(verts))))
    swatches.append(c)


def stem(points, radii, c, n=7):
    pts = list(map(V, points))
    prev = None
    axis = (pts[-1] - pts[0]).normalized()
    ref = min((V((1, 0, 0)), V((0, 1, 0)), z), key=lambda v: abs(v.dot(axis)))
    for j, (p, r) in enumerate(zip(pts, radii)):
        d = (pts[min(j + 1, len(pts) - 1)] - pts[max(0, j - 1)]).normalized()
        u = d.cross(ref).normalized()
        v = d.cross(u)
        ref = -v
        ring = [p + r * (u * cos(tau * k / n) + v * sin(tau * k / n)) for k in range(n)]
        if j:
            for k in range(n):
                face(
                    [prev[k - 1], prev[k], ring[k], ring[k - 1]],
                    c + rng.choice([-1, 0, 0, 0, 1]),
                )
        else:
            face(ring[::-1], c)
        prev = ring
    face(ring, c)


def leaf(p, d, side, c):
    mid = p + d * 0.43
    ridge = mid + side.cross(d).normalized() * side.length * 0.35
    for s in (-1, 1):
        edge = mid + side * s
        face([p, edge, ridge][::s], c)
        face([ridge, edge, p + d][::s], c + (s == 1))


def finish(name, x):
    mesh = b.data.meshes.new(name)
    for vertex in verts:
        if vertex.z < 0.0:
            vertex.z = 0
    mesh.from_pydata(verts, [], faces)
    assert not mesh.validate()
    mesh.update()
    assert min(f.area for f in mesh.polygons) > 1e-10
    mesh.materials.append(canopy if name.startswith("Arariba") else mat)
    uv = mesh.uv_layers.new()
    for f, c in zip(mesh.polygons, swatches):
        if f.index in leaf_uv:
            for i, coord in zip(f.loop_indices, leaf_uv[f.index]):
                uv.data[i].uv = coord
            continue
        for i in f.loop_indices:
            uv.data[i].uv = ((c % 8 + 0.5) / 8, 1 - (c // 8 + 0.5) / 4)
    obj = b.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    b.context.view_layer.objects.active = obj
    obj.select_set(True)
    b.ops.object.mode_set(mode="EDIT")
    b.ops.mesh.select_all(action="SELECT")
    b.ops.mesh.remove_doubles(threshold=0.00001)
    b.ops.object.mode_set(mode="OBJECT")
    mesh.calc_loop_triangles()
    print(name, len(mesh.loop_triangles), list(obj.dimensions), flush=True)
    b.ops.export_scene.fbx(
        filepath=os.path.abspath(name + ".fbx"),
        use_selection=True,
        path_mode="COPY",
        embed_textures=True,
        bake_anim=False,
        use_triangles=True,
    )
    b.ops.export_scene.gltf(
        filepath=os.path.abspath(name + ".glb"), use_selection=True, export_format="GLB"
    )
    obj.select_set(False)
    obj.location.x = x
    leaf_uv.clear()
    verts.clear()
    faces.clear()
    swatches.clear()
    return obj


def original_trees():
    global rng
    stem(
        [
            (0, 0, 0),
            (0, 0, 0.27),
            (-0.04, 0, 0.8),
            (0.03, 0, 1.47),
            (-0.28, 0, 2.07),
            (-0.26, 0, 2.6),
            (-0.57, 0, 3.35),
        ],
        [0.34, 0.23, 0.19, 0.176, 0.14, 0.10, 0.05],
        3,
        9,
    )
    for i in range(7):
        d = radial(i * tau / 7)
        stem(
            [d * 0.12 + z * 0.36, d * 0.25 + z * 0.13, d * 0.53 + z * 0.035],
            [0.13, 0.13, 0.04],
            3,
            5,
        )
    stem(
        [(0, 0, 1.38), (0.43, 0, 1.94), (0.45, 0, 2.46), (0.8, 0, 3.03)],
        [0.15, 0.12, 0.08, 0.035],
        3,
    )
    # Crown centres and individual forks, distributed across the full depth.
    for i in range(16):
        a = i * 2.4
        r = 1.65 if i < 8 else 1.04 if i < 14 else 0.42
        center = radial(a) * r + z * (4.13 - 0.72 * r + rng.uniform(-0.13, 0.13))
        start = V((0.43, 0, 1.96) if center.x > 0 else (-0.28, 0, 2.07))
        if i >= 8:
            start.z += 0.5
        elbow = start.lerp(center, 0.49) - z * 0.22
        stem(
            [start, elbow, center - z * 0.26, center],
            [0.085, 0.063, 0.035, 0.018],
            2,
            5,
        )
        for j in range(8):
            compound(
                center,
                j * 2.4 + i * 0.8,
                rng.uniform(-0.16, 0.05) if j < 4 else rng.uniform(0.25, 0.53),
            )
    finish("Arariba", -3.76)

    # Preserve the B3 palm's original random stream independently of canopy edits.
    rng = Random(318)
    for _ in range(14813):
        rng.getrandbits(32)

    def palm(t):
        return V((0.32 * t * t, 0.06 * sin(t * 4), 4.15 * t))

    for i in range(12):
        p, q = palm(i / 12), palm((i + 1) / 12)
        r = 0.22 - 0.128 * i / 12
        stem(
            [p, p.lerp(q, 0.84), q],
            [r * (1.4 if not i else 1.03), r * 0.96, r * 0.89],
            4,
            9,
        )
    for i in range(18):
        a = i * 2.4 + 0.25
        d = radial(a)
        side = z.cross(d)
        level = i // 6
        length = [1.84, 1.99, 1.32][level]

        def frond(t):
            return (
                palm(0.927 + level * 0.032)
                + d * t * length
                + z * ((2.13 + level * 0.41) * t - [2.87, 2.18, 1.31][level] * t * t)
            )

        stem(
            [frond(k / 12) for k in range(13)],
            [0.046 - 0.044 * k / 12 for k in range(13)],
            19,
            5,
        )
        for k in range(17):
            t = 0.09 + 0.86 * k / 17
            width = 0.39 * sin(t * 3.04) ** 0.63
            for s in [-1, 1]:
                vec = side * width * s + frond(t + 0.145) - frond(t) - z * width * 0.76
                leaf(
                    frond(t),
                    vec,
                    (
                        (frond(t + 0.05) - frond(t)).normalized() * s * 0.115
                        if level == 2
                        else vec.cross(z).normalized() * 0.09
                    ),
                    17 + level + rng.randrange(3),
                )
    finish("Babacu", -0.05)


# A narrow core is covered by overlapping leaf bases. Each sheath
# wraps around the axis, then opens into its own petiole.
def banana_core():
    stem([(0, 0, 0), (0, 0, 1.35), (0, 0, 1.94)], [0.135, 0.09, 0.03], 26, 9)


def sheath(i, angle, rib, height=1.46, pale=False):
    top = height + 0.056 * i
    radius = 0.235 - 0.018 * i
    tint = (
        [28, 29, 27, 28, 26, 27, 28, 27, 29]
        if pale
        else [25, 27, 26, 28, 26, 27, 28, 27, 29]
    )[i]
    rows = []
    for t in (0, 0.22, 0.46, 0.66, 0.82, 0.93, 1):
        arc = 1.15 - 0.80 * t**1.7
        turn = angle + (1 if i % 2 else -1) * (1 - t) * 1.48
        row = []
        for k in range(-4, 5):
            u = k / 4
            r = radius * (1 - 0.25 * t) + 0.021 * (1 - u * u) + 0.012 * abs(u) ** 6
            h = top * t - 0.12 * u * u * t**3
            row.append(z * h + radial(turn + u * arc) * r)
        rows.append(row)
    for t in (0.0625, 0.125, 0.1875):
        side = z.cross(radial(angle))
        row = []
        for k in range(-4, 5):
            u = k / 4
            row.append(
                rib(t) + side * u * (0.071 - 0.17 * t) + z * (u * u * 0.021 - 0.012)
            )
        rows.append(row)
    for lower, upper in zip(rows, rows[1:]):
        for j in range(8):
            face(
                [lower[j], lower[j + 1], upper[j + 1], upper[j]],
                tint + (2 if j in (0, 7) else int(j in (3, 4))),
            )


def original_banana():
    banana_core()
    for i, a in enumerate([-0.97, 3.87, 2.8, 0.32, 1.54, 3.28, -0.1, 2.12, 0.91]):
        d = radial(a)
        side = z.cross(d)
        level = i // 3
        reach = [1.8, 1.94, 1.58][level]

        def rib(t):
            return (
                z * (1.46 + 0.056 * i)
                + d * (reach * t + (0.197 - 0.0135 * i) * (1 - t) ** 5)
                + z * ((2.0 + level * 0.6) * t - [2.11, 1.86, 1.42][level] * t * t)
            )

        sheath(i, a, rib)
        stem(
            [rib(k / 16) for k in range(1, 17)],
            [0.034 - 0.031 * k / 16 for k in range(1, 17)],
            29,
            5,
        )
        for s in [-1, 1]:

            def edge(t):
                w = 0.35 * sin((t - 0.198) * 3.87) ** 0.52
                return rib(t) + side * s * w + d * w * 0.25 - z * w * 0.48

            for k in range(12):
                t = 0.2 + 0.8 * k / 12
                u = t + 0.8 / 12
                split = k in (3, 7, 10) and rng.random() < 0.8
                tip = edge(u - 0.032 if split else u)
                color = 25 + level + rng.choice([0, 0, 1])
                face([rib(t), edge(t), tip][::s], color)
                face([rib(t), tip, rib(u)][::s], color + 1)
    # The youngest rolled blade extends the nested sheaths above the crown.
    stem(
        [(0, 0, 1.75), (0.012, 0, 2.26), (-0.035, 0, 2.76), (-0.12, 0, 3.06)],
        [0.064, 0.061, 0.038, 0.004],
        28,
        7,
    )
    finish("Bananeira", 3.68)


# Studio lighting and preview camera
def aim(obj, point):
    obj.rotation_euler = (V(point) - obj.location).to_track_quat("-Z", "Y").to_euler()


def studio():
    b.ops.object.camera_add(location=(0, -30, 6.65))
    cam = scene.camera = b.context.object
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 13.7
    aim(cam, (0, 0, 3.05))
    b.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.002))
    ground = b.context.object
    ground.name = "Studio floor"
    floor = b.data.materials.new("Ivory")
    floor.diffuse_color = (0.86, 0.79, 0.66, 1)
    ground.data.materials.append(floor)
    scene.world = b.data.worlds.new("Daylight")
    scene.world.color = (1.2, 1.2, 1.2)
    for pos, power, size in [((-4, -5, 10), 970, 6), ((5, 3, 8), 750, 5)]:
        b.ops.object.light_add(type="AREA", location=pos)
        light = b.context.object
        light.data.energy = power
        light.data.shape = "DISK"
        light.data.size = size
        aim(light, (0, 0, 2))
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 8
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1344
    scene.render.resolution_y = 756
    scene.render.resolution_percentage = 100
    scene.render.filepath = "//B3.png"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    b.context.preferences.filepaths.save_version = 0
    for area in b.context.screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.region_3d.view_perspective = "CAMERA"
            area.spaces.active.shading.color_type = "TEXTURE"
            area.spaces.active.overlay.show_overlays = False

    return cam


if __name__ == "__main__":
    original_trees()
    original_banana()
    cam = studio()
    b.ops.wm.save_as_mainfile(filepath=os.path.abspath("Flora-B3.blend"), compress=True)
    b.ops.render.render(write_still=True)

    # Close views for checking leaflet silhouettes and sheath overlap.
    for label, target, width in [
        ("Folhas", (-3.76, -1.4, 3.27), 2.35),
        ("Bainhas", (3.68, 0, 1.25), 4.55),
    ]:
        cam.location = V(target) + V((0.35, -6, 2.8 if label == "Folhas" else 0.55))
        aim(cam, target)
        cam.data.ortho_scale = width
        scene.render.filepath = "//" + label + ".png"
        b.ops.render.render(write_still=True)
