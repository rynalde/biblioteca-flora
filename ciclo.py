"""B3 growth stages, harvestable fruits and detached leaves. Run with Blender 5.3, see gerar.sh."""

import csv
import os
import sys
from math import cos, pi, sin, tau
from pathlib import Path
from random import Random

import bpy as b
from mathutils import Vector as V
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as g
from build import face, leaf, radial, scene, stem, z

out = Path(__file__).resolve().parent / "ciclo"
out.mkdir(exist_ok=True)
os.chdir(out)
rng = Random(941)
g.rng = rng
O = V((0, 0, 0))
X = V((1, 0, 0))
Y = V((0, 1, 0))
species = ["Arariba", "Babacu", "Bananeira", "Coqueiro"]
stages = [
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
leaves = ["Nova", "Verde", "Amarela", "Seca", "Caindo", "Caida"]
# Keep the B3 vein maps in the top half. Reserve the bottom for flowers,
# shells, kernels, leaf senescence and ripening fruit.
atlas = Image.new("RGB", (1024, 1024))
atlas.paste(g.atlas)
for i, col in enumerate(
    """492b1e 603623 76442c 935835 ab7149 be8957 d9a875 edc996
89571d b67824 d29e35 efb625 f7d247 ffe480 f6e4bf fff8e7
69283d 91334b b84e61 d07762 594124 755831 92713e b29356
415424 607332 849938 a9ba45 c3c847 b6a638 c58a32 a95528""".split()
):
    x, y = i % 8 * 128, 512 + i // 8 * 128
    atlas.paste("#" + col, (x, y, x + 128, y + 128))
# Growth rings for the caps of a cut trunk (runtime: jirau/client/Casca.luau). Flat faces sample only the exact centre
# of a swatch, so the rest of the tile is free. The pith keeps the swatch colour and every existing mesh looks the same.
rings = {
    # species: (tile, kind, tones from the pith to the rim)
    "Arariba": (35, "wood", ["a5643c", "b87a4c", "c98d5b", "dcae7c"]),
    "Juazeiro": (37, "wood", ["b67f4e", "c7955f", "d8ab74", "e6c493"]),
    "Pequi": (55, "wood", ["b9994f", "cbab5c", "dcc077", "ead69a"]),
    "Sumauma": (39, "wood", ["e6c08c", "ecca9c", "f0d5ae", "f3dfc0"]),
    "Babacu": (38, "palm", ["d9a875", "cf9c68", "b98352", "8a5632"]),
    "Coqueiro": (38, "palm", ["d9a875", "cf9c68", "b98352", "8a5632"]),
    "Buriti": (54, "palm", ["a07f49", "9a7743", "866335", "5f4323"]),
    "Acai": (54, "palm", ["a07f49", "9a7743", "866335", "5f4323"]),
    "Bananeira": (46, "layers", ["f1e2b4", "e2dd9c", "ccd183", "a9ba62"]),
    "Mandacaru": (47, "pulp", ["fbf3d8", "e8dfb0", "b9c877", "7d9c4b"]),
}
RING = 58 / 1024  # radius of the ring drawing inside its tile


def draw_rings(name):
    tile, kind, tones = rings[name]
    dice = Random(tile)
    k = 8
    size = 128 * k
    pic = Image.new("RGB", (size, size), "#" + tones[-1])
    pen = ImageDraw.Draw(pic)
    rgb = [tuple(int(t[i : i + 2], 16) for i in (0, 2, 4)) for t in tones]

    def tone(t, shade=1.0):
        f = min(max(t, 0), 0.999) * (len(rgb) - 1)
        a, c = rgb[int(f)], rgb[int(f) + 1]
        return tuple(int(min(255, (p + (q - p) * (f % 1)) * shade)) for p, q in zip(a, c))

    def disc(r, colour, wave):
        pen.polygon(
            [
                (
                    size / 2 + r * k * (1 + wave * sin(3 * a + 1) + wave * 0.6 * sin(5 * a)) * cos(a),
                    size / 2 + r * k * (1 + wave * sin(3 * a + 1) + wave * 0.6 * sin(5 * a)) * sin(a),
                )
                for a in (j * tau / 72 for j in range(72))
            ],
            fill=colour,
        )

    count = {"wood": 11, "palm": 4, "layers": 9, "pulp": 5}[kind]
    for j in range(count, 0, -1):
        r = 62 * j / count
        disc(r, tone(j / count, 0.8 if kind == "wood" else 0.88), 0.022)
        disc(r - (1.5 if kind == "wood" else 1.8), tone((j - 0.5) / count), 0.022)
    if kind == "palm":  # palms have no rings: dark bundles, crowded near the bark
        for j in range(300):
            r = 60 * dice.random() ** 0.42
            a = dice.random() * tau
            x, y, w = size / 2 + r * k * cos(a), size / 2 + r * k * sin(a), k * dice.uniform(0.7, 1.15)
            pen.ellipse((x - w, y - w, x + w, y + w), fill=tone(r / 62, 0.6))
    elif kind == "wood":  # drying cracks
        for j in range(4):
            a = j * tau / 4 + dice.uniform(-0.5, 0.5)
            q = dice.uniform(20, 46)
            side = 0.03
            pen.polygon(
                [(size / 2 + d * k * cos(b_), size / 2 + d * k * sin(b_)) for d, b_ in ((7, a), (q, a - side), (q + 6, a), (q, a + side))],
                fill=tone(0.2, 0.62),
            )
    pic = pic.resize((128, 128), Image.LANCZOS)
    pen = ImageDraw.Draw(pic)
    keep = atlas.getpixel((tile % 8 * 128 + 64, tile // 8 * 128 + 64))
    pen.ellipse((59, 59, 68, 68), fill=keep)
    atlas.paste(pic, (tile % 8 * 128, tile // 8 * 128))


for name in rings:
    draw_rings(name)
atlas.save("Ciclo.png")
mat = g.canopy.copy()
mat.name = "Ciclo"
tile = next(n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE")
tile.image = b.data.images.load(str(out / "Ciclo.png"))
tile.image.pack()
g.mat = g.canopy = mat
assets = {}
records = []


def unique(start=0):
    return {id(p): p for p in g.verts[start:]}.values()


bark = []  # face ranges of the current plant that belong to the trunk


def wood(start):
    """Everything built since `start` is trunk: it stays in the stump when the tree is cut."""
    bark.append((start, len(g.faces)))


def save_trunk(name):
    """Keep only the bark of the plant being built and export it as <name>_Tronco.

    Same vertices and colours as the tree, so stump and fallen log are one bark. The highest cap gets the ring UV.
    """
    low = min(v.z for v in g.verts)
    keep = [i for a, c in bark for i in range(a, c)]
    faces = [[g.verts[j].copy() for j in g.faces[i]] for i in keep]
    colours = [g.swatches[i] for i in keep]
    g.verts.clear()
    g.faces.clear()
    g.swatches.clear()
    g.leaf_uv.clear()
    for f, c in zip(faces, colours):
        face(f, c)
    for v in unique():
        v.z -= low
    level = [i for i, f in enumerate(faces) if len(f) > 4]
    if level:
        top = max(level, key=lambda i: sum(v.z for v in faces[i]) / len(faces[i]))
        tile = rings[name.split("_")[0]][0]
        mid = sum(faces[top], V((0, 0, 0))) / len(faces[top])
        reach = max((v - mid).length for v in faces[top])
        # save() squeezes leaf UVs into the upper half of the atlas: undo it beforehand.
        g.leaf_uv[top] = [
            (
                (tile % 8 + 0.5) / 8 + (v.x - mid.x) / reach * RING,
                (1 - (tile // 8 + 0.5) / 8 + (v.y - mid.y) / reach * RING - 0.5) * 2,
            )
            for v in faces[top]
        ]
    bark.clear()
    return save(name + "_Tronco", "Troncos", 0, len(records), 0)


def save(name, category, row, col, low=None):
    # Give every standalone object a support plane without flattening curved leaves.
    bark.clear()
    if low is None:
        low = min(v.z for v in g.verts)
    for v in unique():
        v.z -= low
    for i, c in enumerate(g.swatches):
        if i in g.leaf_uv:
            g.leaf_uv[i] = [(u, 0.5 + 0.5 * v) for u, v in g.leaf_uv[i]]
        else:
            assert 0 <= c < 64
            g.leaf_uv[i] = [((c % 8 + 0.5) / 8, 1 - (c // 8 + 0.5) / 8)] * len(
                g.faces[i]
            )
    obj = g.finish(name, 0)
    assets[name] = obj
    obj.location = (col * 7, row * 8, 0)
    obj["especie"] = name.split("_")[0]
    obj["categoria"] = category
    scene.collection.objects.unlink(obj)
    collection = b.data.collections.get(category)
    if not collection:
        collection = b.data.collections.new(category)
        scene.collection.children.link(collection)
    collection.objects.link(obj)
    mesh = obj.data
    mesh.calc_loop_triangles()
    records.append(
        [
            name,
            category,
            len(mesh.loop_triangles),
            *[round(v, 4) for v in obj.dimensions],
        ]
    )
    return obj


def oval(p, r, h, c, n=10, steps=6, taper=0, flat=1):
    rings = []
    for j in range(1, steps):
        a = pi * j / steps
        w = r * sin(a) * (1 + taper * cos(a))
        rings.append(
            [
                p + V((w * cos(tau * k / n), flat * w * sin(tau * k / n), -h * cos(a)))
                for k in range(n)
            ]
        )
    for k in range(n):
        face([p - z * h, rings[0][k], rings[0][k - 1]], c)
        for a, d in zip(rings, rings[1:]):
            face([a[k - 1], a[k], d[k], d[k - 1]], c + (k % 4 == 0))
        face([rings[-1][k - 1], rings[-1][k], p + z * h], c)


def half_nut(babacu):
    # Concentric cut faces, a curved back and separate recessed white kernels.
    n = 32
    w, h = (0.064, 0.105) if babacu else (0.111, 0.125)

    def loop(scale, depth):
        return [
            V((w * scale * sin(a) * (1 + 0.14 * cos(a)), depth, h * scale * cos(a)))
            for a in (k * tau / n for k in range(n))
        ]

    profile = [
        (0.04, w * 0.86, 34),
        (0.46, w * 0.77, 34),
        (0.79, w * 0.54, 35),
        (0.96, w * 0.26, 35),
        (1, 0, 36),
        (0.94, -0.003, 39),
        (0.82, -0.004, 38),
        (0.75, -0.005, 33),
        (0.65, -0.006, 35 if babacu else 47),
        (0.52, -0.007, 34 if babacu else 47),
        (0.41, -0.006, 34 if babacu else 46),
        (0.25, 0.001 if babacu else 0.021, 33 if babacu else 37),
    ]
    prev = None
    for i, (scale, depth, c) in enumerate(profile):
        ring = loop(scale, depth)
        if i:
            for k in range(n):
                face(
                    [prev[k - 1], ring[k - 1], ring[k], prev[k]],
                    c + (k % 5 == 0 and c not in (39, 47)),
                )
        else:
            face(ring, c)
        prev = ring
    face(prev[::-1], 33 if babacu else 37)
    if babacu:
        for s in (-1, 1):
            p = X * 0.020 * s + z * 0.009
            oval(p - Y * 0.006, 0.017, 0.056, 32, 15, 10, 0.18, 0.55)
            oval(p - Y * 0.010, 0.014, 0.051, 46, 15, 10, 0.17, 0.72)
        stem([-z * 0.096, -z * 0.116], [0.012, 0.002], 33, 7)


def banana(p, d, c, detailed):
    points = [
        p,
        p + d * 0.047 - z * 0.056,
        p + d * 0.123 - z * 0.066,
        p + d * 0.181 - z * 0.026,
        p + d * 0.21 + z * 0.043,
        p + d * 0.224 + z * 0.076,
    ]
    stem(points, [0.012, 0.032, 0.037, 0.034, 0.023, 0.009], c, 9 if detailed else 5)
    stem([points[-1], points[-1] + d * 0.007 + z * 0.014], [0.011, 0.007], 33, 5)


def fruit(s, p, ripe=True, detail=True):
    n, k = (20, 12) if detail else (9, 6)
    if s == 0:
        oval(
            p,
            0.042,
            0.072,
            36 if ripe else 57,
            12 if detail else 5,
            k if detail else 4,
            0.2,
        )
        for j in range(3):
            d = radial(j * tau / 3)
            side = z.cross(d)
            for sign in (-1, 1):
                edge = p + d * 0.048 + side * 0.007 * sign
                face([p - z * 0.068, edge, p + d * 0.058][::sign], 37 if ripe else 58)
                face([p + d * 0.058, edge, p + z * 0.065][::sign], 36 if ripe else 57)
        stem([p + z * 0.064, p + z * 0.093], [0.005, 0.003], 4, 4)
    elif s == 1:
        oval(p, 0.074, 0.106, 35 if ripe else 57, n, k, 0.12)
        oval(p - z * 0.102, 0.013, 0.009, 32, 7, 4)
        if detail:
            for j in range(8):
                d = radial(j * tau / 8)
                stem(
                    [
                        p + d * 0.046 - z * 0.086,
                        p + d * 0.069 - z * 0.048,
                        p + d * 0.074,
                        p + d * 0.057 + z * 0.056,
                        p + d * 0.033 + z * 0.089,
                    ],
                    [0.0008, 0.0012, 0.0011, 0.001, 0.0007],
                    36 if ripe else 58,
                    3,
                )
    elif s == 2:
        banana(p, X, 43 if ripe else 58, detail)
    else:
        oval(p, 0.146, 0.173, 35 if ripe else 58, n, k, 0.13)
        for j in range(3):
            d = radial(j * tau / 3)
            oval(p + d * 0.032 + z * 0.168, 0.015, 0.009, 32 if ripe else 56, 7, 4)


def bunch(s, root, ripe=True):
    if s == 1:
        stem([root, root - z * 0.24, root - z * 1.15], [0.037, 0.029, 0.016], 27, 6)
        for j in range(10):
            count = [4, 6, 7, 8, 8, 8, 8, 7, 6, 4][j]
            for k in range(count):
                d = radial(tau * (k + 0.5 * (j % 2)) / count)
                p = root - z * (0.24 + 0.102 * j) + d * (0.022 * count)
                oval(p, 0.076, 0.094, (35 + j % 2) if ripe else 57, 6, 4, 0.05)
                if d.y < 0:
                    oval(p + d * 0.07 - z * 0.012, 0.012, 0.012, 32, 4, 3)
    elif s == 2:
        stem([root, root - z * 0.94], [0.034, 0.016], 26, 7)
        for j in range(5):
            for k in range(9):
                banana(
                    root - z * (0.09 + j * 0.135),
                    radial((k + 0.5 * (j % 2)) * tau / 9),
                    43 if ripe else 58,
                    False,
                )
        oval(root - z * 0.985, 0.072, 0.15, 48, 9, 6, -0.36)
    else:
        for j in range(7 if s == 3 else 6):
            d = radial(j * 2.4)
            p = root + (d * 0.225 - z * (0.18 + j * 0.05)) * (1 if s == 3 else 0.48)
            stem([root, p], [0.016, 0.009], 26, 5)
            fruit(s, p, ripe, False)


def flower(s, p):
    if s == 2:
        stem([p, p - z * 0.39], [0.034, 0.019], 27, 6)
        oval(p - z * 0.51, 0.103, 0.196, 48, 12, 7, -0.35)
        for j in range(8):
            d = radial(j * 2.4)
            leaf(p - z * 0.39, d * 0.215 - z * 0.12, z.cross(d) * 0.078, 49)
            oval(p - z * 0.43 + d * 0.121, 0.021, 0.046, 44, 5, 4)
    else:
        for j in range(4):
            d = radial(j * 2.4)
            tip = p + d * 0.24 + z * (0.34 + 0.065 * j)
            stem([p, tip], [0.011, 0.004], 27, 4)
            for k in range(5):
                oval(
                    p.lerp(tip, 0.48 + 0.13 * k),
                    0.036,
                    0.041,
                    43 if s == 0 else 45,
                    5,
                    3,
                )


def foliage(s, p, a, reach, rise, state=1, arch=0.22, scale=1):
    d = radial(a)
    side = z.cross(d)
    c = [28, 18, 41, 53, 52, 52][state]
    if s == 0:
        start = len(g.faces)
        first = len(g.verts)
        g.compound(p, a, rise)
        for v in unique(first):
            v[:] = p + (v - p) * scale
        if state != 1:
            for j in range(start, len(g.faces)):
                g.leaf_uv.pop(j, None)
                g.swatches[j] = c + (j % 3)
        return

    def axis(t):
        return p + d * reach * t + z * (rise * t + 4 * arch * t * (1 - t))

    stem(
        [axis(k / 12) for k in range(13)],
        [(0.039 - 0.036 * k / 12) * scale for k in range(13)],
        c,
        5,
    )
    if s == 2:
        for sign in (-1, 1):

            def edge(t):
                w = scale * 0.45 * (sin((t - 0.155) * 3.69) ** 0.52)
                return (
                    axis(t)
                    + side * sign * w
                    + d * w * 0.16
                    - z * w * (0.48 + 0.18 * sin(16 * t + sign) + 0.08 * state)
                )

            for k in range(18):
                t = 0.16 + k * 0.0465
                u = t + 0.0465
                torn = k in (3, 6, 8, 13, 15, 16) and state > 0
                tip = edge(u - 0.033 if torn else u)
                color = (26 if state == 1 else c) + rng.randrange(2)
                face([axis(t), edge(t), tip][::sign], color)
                face([axis(t), tip, axis(u)][::sign], color + 1)
    else:
        count = 16 if s == 1 else 21
        for j in range(count):
            t = 0.09 + j * 0.87 / count
            w = scale * (0.45 if s == 1 else 0.34) * sin(t * 3.07) ** 0.62
            for sign in (-1, 1):
                if state >= 3 and j % 6 == 1 and sign == 1:
                    continue
                tangent = (axis(t + 0.04) - axis(t)).normalized()
                vec = (
                    side * sign * w + tangent * w * 0.74 - z * w * (0.57 + 0.12 * state)
                )
                leaf(
                    axis(t),
                    vec,
                    tangent * sign * scale * (0.094 if s == 1 else 0.073),
                    c + rng.randrange(2),
                )


def palm(s, phase):
    coconut = s == 3
    h = [0.06, 0.13, 1.1, 5.18, 5.5, 5.66, 5.88, 6.15, 5.6][phase] * (
        1 if coconut else 1.26
    )
    reach = [0.26, 0.62, 1.51, 2.26, 2.24, 2.24, 2.23, 1.98, 1.43][phase]
    thick = [0.03, 0.055, 0.16, 0.208, 0.22, 0.22, 0.22, 0.232, 0.214][phase]

    def trunk(t):
        return (
            z * h * t
            + X * h * (0.23 * t * t if coconut else -0.048 * t)
            + Y * 0.023 * h * sin(t * 4)
        )

    n = max(1, int(h * 3))
    for i in range(n):
        t = i / n
        r = thick * (1 - 0.39 * t)
        stem(
            [trunk(t), trunk(t + 0.86 / n), trunk(t + 1 / n)],
            [r * (1.32 if i == 0 else 1), r * 0.94, r],
            4 if coconut else 3,
            8,
        )
    wood(0)
    if phase == 0:
        fruit(s, O)
        stem([O, z * 0.18, z * 0.24 + X * 0.048], [0.026, 0.019, 0.009], 28, 6)
    count = [2, 7, 12, 18, 18, 18, 18, 11, 5][phase]
    for i in range(count):
        t = i / max(1, count - 1)
        a = i * 2.4 + 0.31
        state = (
            3
            if phase == 8 or (phase == 7 and t < 0.45)
            else 2
            if phase == 7 or (phase > 2 and i == 0)
            else 0
            if t > 0.83
            else 1
        )
        rise = reach * ((0.34 + 1.24 * t) if phase <= 2 else (-0.64 + 1.58 * t))
        if state == 3:
            rise = -reach * 1.02
        length = reach * (1 - 0.56 * t**3) * rng.uniform(0.87, 1.08)
        anchor = trunk(0.95 + 0.05 * t)
        if phase == 0:
            leaf(
                z * 0.185, radial(a) * 0.145 + z * 0.31, z.cross(radial(a)) * 0.063, 28
            )
        else:
            foliage(
                s,
                anchor,
                a,
                length * (0.46 if state == 3 else 1),
                rise,
                state,
                reach * (0.13 if state == 3 else 0.32),
                reach / 2.12,
            )
    return trunk(0.95)


def banana_tree(phase):
    height = [0.055, 0.26, 0.89, 2.1, 2.22, 2.24, 2.26, 1.91, 1.46][phase]
    size = [0.12, 0.26, 0.59, 1, 1, 1, 1, 0.88, 0.72][phase]
    stem(
        [O, z * height * 0.7, z * (height + 0.37 * size)],
        [0.17 * size, 0.126 * size, 0.061 * size],
        27 if phase < 7 else 53,
        8,
    )
    wood(0)
    n = [2, 4, 6, 9, 9, 9, 9, 6, 4][phase]
    for i, a in enumerate([-0.97, 3.87, 2.8, 0.32, 1.54, 3.28, -0.1, 2.12, 0.91][:n]):
        t = i / (n - 1)
        d = radial(a)
        state = (
            3
            if phase == 8 or (phase == 7 and i < 3)
            else 2
            if phase == 7
            else 0
            if i == n - 1
            else 1
        )
        anchor = z * (height + 0.056 * i * size) + d * 0.17 * size
        if phase >= 2:

            def join(u):
                return anchor + size * (d * u * 1.6 + z * u * 2.35)

            start = len(g.verts)
            index = len(g.faces)
            g.sheath(i, a, join, height, True)
            wood(index)
            for v in unique(start):
                if v.z <= height + 0.056 * i + 0.0001:
                    v.x *= size
                    v.y *= size
                    v.z *= (height + 0.056 * i * size) / (height + 0.056 * i)
            if phase >= 7:
                for k in range(index, len(g.faces)):
                    g.swatches[k] = 52 + k % 4
        reach = (1.95 - 0.46 * t) * size
        rise = (0.05 + 1.76 * t * t) * size
        if state == 3:
            reach *= 0.52
            rise = -1.55 * size
        foliage(
            2,
            anchor,
            a,
            reach,
            rise,
            state,
            (0.44 if state == 3 else 0.65) * size,
            size,
        )
    if phase < 7:
        stem(
            [
                z * height,
                z * (height + size),
                z * (height + 2.57 * size) - X * 0.16 * size,
            ],
            [0.072 * size, 0.089 * size, 0.004 * size],
            29,
            6,
        )
    return z * (height + 0.25 * size)


def broadleaf(phase):
    h = [0.17, 0.55, 1.81, 3.28, 3.48, 3.51, 3.54, 3.66, 3.31][phase]
    r = [0.009, 0.022, 0.089, 0.184, 0.2, 0.21, 0.21, 0.24, 0.22][phase]

    def trunk(t):
        return z * h * t + X * (sin(t * 6) * h * 0.033)

    stem(
        [trunk(t / 6) for t in range(7)],
        [r * (1.4 if k == 0 else 1 - 0.73 * k / 6) for k in range(7)],
        3,
        8,
    )
    wood(0)
    if phase < 2:
        for j in range(2 + phase * 4):
            foliage(
                0,
                trunk(1 - 0.088 * j),
                j * 2.4,
                0,
                0.17,
                0 if j < 2 else 1,
                scale=0.19 + 0.25 * phase,
            )
        return trunk(1)
    for j in range(6):
        d = radial(j * tau / 6)
        stem(
            [trunk(0.1), d * r * 1.45 + z * r * 0.47, d * r * 2.51],
            [r * 0.68, r * 0.5, r * 0.15],
            3,
            5,
        )
    bark[:] = [(0, len(g.faces))]
    n = 8 if phase == 2 else 13
    for i in range(n):
        t = i / (n - 1)
        a = i * 2.4
        p = trunk(0.48 + 0.48 * t)
        center = (
            trunk(1) + radial(a) * h * 0.46 * (1 - t * t) + z * h * (t * 0.48 - 0.17)
        )
        elbow = p.lerp(center, 0.55) - z * 0.18
        stem([p, elbow, center], [r * 0.51, r * 0.28, r * 0.095], 3, 6)
        for j in range(3 if phase >= 7 else 7):
            if phase == 8:
                stem(
                    [center, center + radial(j * 2.4) * 0.36 + z * 0.24],
                    [0.021, 0.003],
                    3,
                    4,
                )
            else:
                foliage(
                    0,
                    center,
                    a + j * 2.4,
                    0,
                    rng.uniform(-0.18, 0.52),
                    rng.choice([2, 3, 1]) if phase == 7 else 1,
                    scale=0.78 if phase == 2 else 1,
                )
        if phase == 4 and i % 3 == 0:
            flower(0, center)
        if phase in (5, 6) and i % 2 == 0:
            bunch(0, center, phase == 6)
    return trunk(1)


def plant(s, phase):
    if s == 0:
        broadleaf(phase)
        return
    crown = banana_tree(phase) if s == 2 else palm(s, phase)
    if phase in (4, 5, 6):
        for a in [-1.07] if s in (1, 2) else [-1.04, -2.75]:
            d = radial(a)
            root = crown + d * (0.69 if s == 2 else 0.43)
            stem(
                [crown, crown.lerp(root, 0.56) + z * 0.16, root],
                [0.05, 0.035, 0.03],
                26,
                6,
            )
            if phase == 4:
                flower(s, root)
            else:
                bunch(s, root, phase == 6)


def fall(obj):
    base = obj.location.copy()
    for frame in range(1, 66, 4):
        t = (frame - 1) / 64
        obj.rotation_euler = (
            0.54 * sin(t * 5 * pi) * (1 - t),
            0.48 * sin(t * 3 * pi) * (1 - t),
            0.6 * sin(t * 2 * pi) + t * 0.72,
        )
        floor = -min(
            (obj.rotation_euler.to_matrix() @ v.co).z for v in obj.data.vertices
        )
        obj.location = base + V(
            (0.53 * sin(3 * pi * t) * (1 - t), 0.48 * t, 3.4 * (1 - t**1.4) + floor)
        )
        for prop in ("location", "rotation_euler"):
            obj.keyframe_insert(data_path=prop, frame=frame)


def build_all():
    for s, name in enumerate(species):
        for j, stage in enumerate(stages):
            rng.seed(941 + s * 100 + min(j, 5))
            plant(s, j)
            save(name + "_" + stage, "Plantas", s, j)
        for j, stage in enumerate(leaves):
            rng.seed(480 + s)
            length = [0.68, 2.22, 1.95, 2.37][s]
            foliage(
                s,
                O,
                0.18,
                length,
                [0.66, 0.04, -0.21, -0.46, -0.29, -0.05][j],
                j,
                [0.19, 0.32, 0.22, 0.19, 0.21, 0.04][j],
                0.79 if j == 0 else 1,
            )
            if j == 5:
                for v in unique():
                    v.z *= 0.23
            obj = save(name + "_Folha_" + stage, "Folhas", s + 5, j)
            if j == 4:
                fall(obj)
        for j, label in enumerate(
            ["Verde", "Maduro", "CachoVerde", "CachoMaduro", "Flor"]
        ):
            if j < 2:
                fruit(s, O, j == 1)
            elif j < 4:
                bunch(s, O, j == 3)
            else:
                flower(s, O)
            save(name + "_" + label, "Colheita", s + 10, j)
        if s in (1, 3):
            half_nut(s == 1)
            save(name + "_Metade", "Colheita", s + 10, 5)
    with open("catalogo.csv", "w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            ["modelo", "grupo", "triangulos", "largura_m", "profundidade_m", "altura_m"]
        )
        w.writerows(records)


def build_trunks():
    """Only the trunks used by the game; the other models are not touched. Run: ciclo.py -- --troncos"""
    for s, name in enumerate(species):
        for j, stage in enumerate(stages):
            if stage == "Adulto" or stage == ("Floracao" if s == 0 else "FrutosMaduros"):
                rng.seed(941 + s * 100 + min(j, 5))
                plant(s, j)
                save_trunk(name + "_" + stage)


if "--troncos" in sys.argv:
    build_trunks()
    sys.exit()
build_all()
scene.frame_start = 1
scene.frame_end = 65
scene.render.fps = 24
scene.frame_set(65)
# Keep the four animation clips local to their respective attachment point.
for obj in assets.values():
    if not obj.animation_data:
        continue
    clip = obj.copy()
    scene.collection.objects.link(clip)
    clip.animation_data.action = obj.animation_data.action.copy()
    for layer in clip.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    if curve.data_path == "location":
                        offset = (
                            curve.keyframe_points[-1].co[1]
                            if curve.array_index != 2
                            else 0
                        )
                        for point in curve.keyframe_points:
                            point.co[1] -= offset
                        curve.update()
    b.ops.object.select_all(action="DESELECT")
    clip.select_set(True)
    b.context.view_layer.objects.active = clip
    b.ops.export_scene.gltf(
        filepath=str(out / (obj.name + "_Animada.glb")),
        use_selection=True,
        export_animation_mode="SCENE",
        export_frame_range=True,
    )
    b.data.objects.remove(clip, do_unlink=True)
cam = g.studio()
cam.location = V((28, -65, 105))
g.aim(cam, (28, 52, 1.8))
cam.data.ortho_scale = 160
scene.render.filepath = "//Colecao.png"
b.ops.wm.save_as_mainfile(filepath=str(out / "Ciclo.blend"), compress=True)
