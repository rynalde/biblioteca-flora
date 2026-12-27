"""Native ground layer for B3. Run with Blender 5.3 and Pillow, see gerar.sh."""

import argparse
import csv
import os
import sys
from math import cos, pi, sin, sqrt, tau
from pathlib import Path
from random import Random

import bpy as b
from PIL import Image, ImageDraw

import build as g
from build import face, leaf, radial, scene, stem, z

parser = argparse.ArgumentParser()
parser.add_argument("--leve", type=Path, help="Pasta separada para malhas leves, próprias para jogo")
destino = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []).leve
leve = destino is not None
out = destino.resolve() if leve else Path(__file__).resolve().parent / "nativas"
if leve:

    def stem(points, radii, color, n=7):
        g.stem(points, radii, color, 3)

    def leaf(p, d, side, c):
        face([p, p + d * 0.46 + side, p + d, p + d * 0.46 - side], c)


out.mkdir(exist_ok=True)
os.chdir(out)
O = z * 0
plants = [
    ("GramaTapete", "Grama-tapete", "Axonopus compressus", 13039),
    ("CapimForquilha", "Capim-forquilha", "Paspalum conjugatum", 13446),
    ("Junco", "Junco articulado", "Cyperus articulatus", 7174),
    ("Salsa", "Salsa-brava", "Ipomoea asarifolia", 7026),
    ("Vedelia", "Vedélia", "Sphagneticola trilobata", 16304),
    ("Dormideira", "Dormideira", "Mimosa pudica", 83449),
    ("Chanana", "Chanana", "Turnera subulata", 21354),
    ("PimentaMacaco", "Pimenta-de-macaco", "Piper aduncum", 12738),
    ("CanelaVelho", "Canela-de-velho", "Miconia albicans", 9668),
    ("Heliconia", "Helicônia", "Heliconia psittacorum", 7962),
    ("Aninga", "Aninga", "Montrichardia linifera", 5014),
    ("Ninfeia", "Ninfeia", "Nymphaea amazonum", 10937),
]
groups = ["Gramíneas e brejo", "Rasteiras", "Arbustos", "Margem e água"]
forms = ["Pequena", "Adulta", "Grupo"]
rng = Random()
g.rng = rng
# Original diffuse atlas: eight tones each for broad blades, parallel veins and ribbed leaves.
colors = """4e382a 705037 886240 9e7849 b58952 c59f67 d8bb78 e7d99b
214731 2d5736 376634 45783e 588b43 72a14d 93b658 b5ce63
30562c 416832 557836 6b8d3d 80a14a 93b34d acc05b c7ce71
264638 335942 456b4b 597a50 759356 8fa66c aac17e cbce94
462130 852a45 b64262 d46189 e78caf f3aec9 f6d4e4 fdf5ed
9a4819 c96820 e48b1a f4af24 ffcd31 fddd5d ffe8a5 fff6cc
8b2720 b03720 db4820 f2621b ff8733 f8b646 f8d47a fff0bf
423544 60456c 866193 ac84bc e0d9bf ede9d8 fbf9e9 ffffff""".split()
atlas = Image.new("RGB", (1024, 1024))
brush = ImageDraw.Draw(atlas)
for i, c in enumerate(colors):
    x, y = i % 8 * 128, i // 8 * 128
    rgb = bytes.fromhex(c)

    def tint(delta):
        return tuple(max(0, min(255, ch + int(delta))) for ch in rgb)

    brush.rectangle((x, y, x + 127, y + 127), fill=tint(0))
    if 8 <= i < 32:
        for j in range(128):
            brush.line((x, y + j, x + 127, y + j), fill=tint(12 - j * 0.17))
        for s in (-1, 1):
            if i // 8 == 2:
                for j in range(7, 60, 7):
                    brush.line(
                        (x + 64 + s * j, y + 3, x + 64 + s * j, y + 125), fill=tint(13)
                    )
            else:
                for j in range(12, 119, 13):
                    brush.line(
                        [
                            (x + 64, y + j),
                            (x + 64 + s * 25, y + j - 7),
                            (x + 64 + s * 54, y + j - 24 if j > 24 else y),
                        ],
                        fill=tint(15),
                        width=1,
                    )
                if i >= 24:
                    for w in (25, 48):
                        brush.line(
                            [
                                (
                                    x + 64 + s * w * sin(j * pi / 118) ** 0.78,
                                    y + 123 - j,
                                )
                                for j in range(119)
                            ],
                            fill=tint(32),
                            width=2,
                        )
        brush.polygon(
            [(x + 62, y + 126), (x + 64, y + 3), (x + 66, y + 126)], fill=tint(46)
        )
atlas.save("Nativas.png")
material = g.mat.copy()
material.name = "Nativas"
node = next(n for n in material.node_tree.nodes if n.type == "TEX_IMAGE")
node.image = b.data.images.load(str(out / "Nativas.png"))
node.image.pack()
g.mat = material


def patch(points, c):
    # Reuse a single tip vertex where the two leaf edges meet.
    corners = list({tuple(p): (p, u, t) for p, u, t in points}.values())
    g.leaf_uv[len(g.faces)] = [
        ((c % 8 + 0.5 + 0.444 * u) / 8, 1 - (c // 8 + 0.95 - 0.90 * t) / 8)
        for p, u, t in corners
    ]
    face([p for p, u, t in corners], c)


def blade(p, a, length, rise, width, c, arch=0.04, style="oval", steps=6):
    d = radial(a)
    side = d.cross(z)
    prev = None
    if leve:
        steps = 2 if style == "grass" else 3
    for j in range(steps + 1):
        t = j / steps
        middle = p + d * length * t + z * (rise * t + arch * 4 * t * (1 - t))
        w = sin(pi * t) ** 0.72 if j not in (0, steps) else 0
        if style == "grass":
            w = (1 - t) ** 0.55 * (0.63 + 0.52 * sin(t * pi))
        if style == "tooth":
            w *= 1 if j % 2 else 0.79
        if style in ("heart", "arrow"):
            w = w**0.69 * (1.32 - 0.7 * t)
        row = []
        for k in (-1, 0, 1):
            point = middle + side * k * width * w
            if k:
                point -= z * width * w * (0.23 + 0.07 * sin(t * 9))
                if style in ("heart", "arrow"):
                    point -= (
                        d
                        * width
                        * w
                        * (1 - t) ** 3
                        * (2.25 if style == "arrow" else 1.36)
                    )
                if style == "grass":
                    point += z * t * w * width * k * 0.64
            row.append((point, w * k, t))
        if prev and leve:
            patch([prev[0], prev[2], row[2], row[0]], c)
        elif prev:
            for k in (0, 1):
                patch([prev[k], prev[k + 1], row[k + 1], row[k]], c)
        prev = row
    return middle


def bead(p, w, h, c, n=6):
    if leve:
        leaf(p - z * h, z * h * 2, radial(0) * w, c)
        leaf(p - z * h, z * h * 2, radial(1.57) * w, c)
        return
    lower = [p + radial(i * tau / n) * w * 0.91 - z * h * 0.33 for i in range(n)]
    upper = [p + radial(i * tau / n) * w * 0.83 + z * h * 0.46 for i in range(n)]
    for k in range(n):
        face([p - z * h, lower[k], lower[k - 1]], c)
        face([lower[k - 1], lower[k], upper[k], upper[k - 1]], c + (k % 2))
        face([upper[k - 1], upper[k], p + z * h], c + 1)


def flower(p, r, kind):
    if kind == 3:
        # A continuous trumpet with a dark throat and a scalloped rim.
        prev = None
        for j, (radius, height, c) in enumerate(
            [(0.12, -1, 33), (0.24, -0.36, 34), (0.61, -0.07, 35), (1, 0, 36)]
        ):
            ring = []
            for k in range(10 if leve else 25):
                a = k * tau / (10 if leve else 25)
                ring.append(
                    p
                    + radial(a) * r * radius * (1 + 0.07 * sin(5 * a))
                    + z * r * (height + 0.084 * cos(5 * a))
                )
            if prev:
                for k in range(10 if leve else 25):
                    face(
                        [prev[k - 1], ring[k - 1], ring[k], prev[k]],
                        c + int(k % 5 == 0),
                    )
            prev = ring
        bead(p - z * r * 0.47, r * 0.115, r * 0.32, 46)
    elif kind == 5:
        bead(p, r * 0.51, r * 0.47, 35, 7)
        for i in range(14 if leve else 32):
            h = 2 * (i + 0.5) / (14 if leve else 32) - 1
            v = (radial(i * 2.4) * sqrt(1 - h * h) + z * h) * r
            leaf(p, v, radial(i * 2.4 + pi / 2) * r * 0.092, 35 + i % 3)
    else:
        for j in range({4: 11, 6: 5, 11: 22}[kind]):
            a = j * 2.4 if kind == 11 else j * tau / (11 if kind == 4 else 5)
            d = radial(a)
            if kind == 6:
                blade(p, a, r, 0.24 * r, 0.64 * r, 62, r * 0.16, steps=5)
                leaf(
                    p + z * r * 0.09,
                    d * r * 0.46 + z * r * 0.23,
                    z.cross(d) * r * 0.23,
                    32,
                )
            else:
                leaf(
                    p,
                    d * r * (1 if kind == 4 else 1 - j * 0.022)
                    + z * r * (0.22 if kind == 4 else 0.34 + 0.034 * j),
                    z.cross(d) * r * 0.225,
                    43 + j % 2 if kind == 4 else 60 + j % 3,
                )
        bead(p + z * r * 0.22, r * 0.26, r * 0.21, 42)


def grass(kind, v):
    n = (
        [[4, 10, 18], [4, 9, 14], [3, 6, 10]][kind][v]
        if leve
        else [[7, 24, 52], [5, 15, 32], [4, 10, 21]][kind][v]
    )
    roots = []
    for i in range(n):
        a = i * 2.4
        p = radial(a) * sqrt(i / n) * [0.16, 0.31, 0.53][v]
        if kind == 0:
            p *= 0.78
            if roots:
                near = min(roots, key=lambda v: (p - v).length)
                stem([near + z * 0.004, p + z * 0.004], [0.004, 0.003], 18, 4)
            roots.append(p)
        h = rng.uniform(0.65, 1.2) * [0.15, 0.33, 0.87][kind] * [0.68, 1, 1.06][v]
        if kind == 2:
            end = p + radial(a) * h * 0.17 + z * h
            stem([p, end], [0.010, 0.005], 19, 5)
            if v and i % 2 == 0:
                for k in range(6):
                    d = radial(k * 2.4)
                    q = end + d * 0.065 + z * rng.uniform(0.03, 0.09)
                    stem([end, q], [0.0021, 0.0013], 19, 3)
                    bead(q, 0.008, 0.019, 4, 4)
                for j in range(3):
                    blade(end, j * 2.4, 0.091, -0.035, 0.006, 19, 0.021, "grass", 4)
        for j in range(6 if kind != 2 else 3):
            a0 = a + j * 2.4
            t = rng.uniform(0.35, 1)
            blade(
                p,
                a0,
                h * (1.16 - t * 0.80),
                h * t * (0.54 if kind == 2 else 1),
                [0.015, 0.019, 0.012][kind],
                rng.randrange(16, 22),
                h * 0.27,
                "grass",
                4,
            )
        if kind < 2 and v and i % 4 == 0:
            q = p + z * h * 1.48 + radial(a) * h * 0.24
            stem([p, q], [0.003, 0.0017], 20, 4)
            for k in range(2 if kind == 1 else 3):
                d = radial(a + k * tau / (2 if kind == 1 else 3))
                tip = q + d * 0.084 + z * (0.025 if kind == 1 else 0.082)
                stem([q, tip], [0.002, 0.001], 20, 3)
                for m in range(7):
                    leaf(
                        q.lerp(tip, m / 8), d * 0.011 + z * 0.014, z.cross(d) * 0.004, 5
                    )


def carpet(kind, v):
    for i in range(([2, 3, 5] if leve else [3, 5, 8])[v]):
        a = i * 2.4
        p = z * 0.012
        for j in range(([2, 2, 3] if leve else [2, 3, 4])[v]):
            q = p + radial(a + rng.uniform(-0.37, 0.37)) * rng.uniform(0.12, 0.18)
            stem([p, q], [0.006, 0.004], 11, 4)
            b = a + (-1) ** j * 1.12
            end = q + radial(b) * 0.04 + z * rng.uniform(0.067, 0.155)
            stem([q, end], [0.0039, 0.0024], 12, 4)
            if kind == 5:
                for s in [-1, 1]:
                    d = radial(b + s * 0.61)
                    tip = end + d * 0.156 + z * 0.028
                    stem([end, tip], [0.0024, 0.001], 12, 3)
                    for m in range(9):
                        for sign in (-1, 1):
                            leaf(
                                end.lerp(tip, 0.11 + m * 0.097),
                                z.cross(d) * 0.048 * sign + d * 0.012 + z * 0.007,
                                d * 0.012,
                                10 + m % 3,
                            )
            else:
                for s in [0] if kind == 3 else [-1, 1]:
                    blade(
                        end,
                        b + s * 1.29,
                        0.158,
                        0.027,
                        0.087 if kind == 3 else 0.049,
                        rng.randrange(9, 14),
                        0.051,
                        "heart" if kind == 3 else "tooth",
                        8,
                    )
            if v and (i + j) % 3 == 0:
                tip = end + z * 0.093
                stem([end, tip], [0.003, 0.002], 11, 4)
                flower(tip, [0.064, 0.042, 0.033][kind - 3], kind)
            p = q


def shrub(kind, v):
    size = [0.68, 1.51, 1.76][kind - 6] * [0.58, 1, 1.07][v]
    count = ([3, 5, 7] if leve else [4, 8, 11])[v]
    for i in range(count):
        a = i * 2.4
        d = radial(a)
        spread = 0.14 + 0.48 * (i / count) ** 0.8
        base = z * 0.006 + d * (0.01 + 0.055 * v)
        top = base + size * (z * (1.06 - spread * 0.72) + d * spread) * rng.uniform(
            0.85, 1.14
        )
        bend = base.lerp(top, 0.44) + z * 0.06 - d * 0.053
        stem([base, bend, top], [size * 0.018, size * 0.012, size * 0.004], 2, 6)
        for j in range(3 if leve else 4):
            p = bend.lerp(top, j * (0.45 if leve else 0.245))
            angle = a + j * 2.4
            end = p + size * (radial(angle) * 0.154 + z * 0.103)
            stem([p, end], [0.009, 0.004], 3, 4)
            for k in range(3 if leve else 4):
                direction = angle + k * 2.4
                c = rng.randrange(9, 14) if kind != 8 else rng.randrange(25, 30)
                blade(
                    end,
                    direction,
                    [0.118, 0.29, 0.27][kind - 6],
                    rng.uniform(-0.071, 0.102),
                    [0.047, 0.103, 0.095][kind - 6],
                    c,
                    0.063,
                    "tooth" if kind == 6 else "oval",
                    7,
                )
            if v and (i + 2 * j) % 3 == 0:
                tip = end + z * 0.135
                stem([end, tip], [0.004, 0.003], 12, 4)
                if kind == 6:
                    flower(tip, 0.06, 6)
                elif kind == 7:
                    stem(
                        [
                            tip,
                            tip + radial(angle) * 0.046 + z * 0.094,
                            tip + radial(angle) * 0.115 + z * 0.13,
                        ],
                        [0.007, 0.006, 0.002],
                        6,
                        6,
                    )
                else:
                    for m in range(5):
                        q = tip + radial(m * 2.4) * 0.033 + z * (0.018 * m)
                        stem([tip, q], [0.002, 0.001], 12, 3)
                        bead(q, 0.014, 0.015, 56 if m < 3 else 60)


def bank(kind, v):
    n = ([1, 2, 3] if leve else [1, 3, 5])[v]
    for i in range(n):
        a = i * 2.4
        base = radial(a) * sqrt(i / n) * (0.55 if kind != 11 else 0.76)
        size = rng.uniform(0.8, 1.13) * [0.65, 1, 1][v]
        if kind == 11:
            for j in range(4):
                p = (
                    base
                    + radial(a + j * tau / 4) * 0.235 * size
                    + z * (0.01 + 0.008 * j + 0.005 * i)
                )
                radius = rng.uniform(0.14, 0.263) * size
                for k in range(24):

                    def edge(index):
                        angle = a + j + index * (tau - 0.41) / 24
                        return (
                            p
                            + radial(angle) * radius * (1 + 0.036 * cos(angle * 8))
                            + z * (0.01 + 0.005 * sin(angle * 5))
                        )

                    u, w = edge(k), edge(k + 1)
                    patch([(p, 0, 0), (u, -0.65, 1), (w, 0.65, 1)], 10 + j % 3)
            if v or i == 0:
                p = base + z * 0.14
                stem([base, p], [0.009, 0.007], 11, 5)
                flower(p, 0.12, 11)
            continue
        h = size * (1.19 if kind == 9 else 0.82)
        top = base + z * h + radial(a) * 0.092
        stem([base, top], [0.032, 0.016], 11, 7)
        for j in range(7):
            t = j / 7
            angle = a + j * (pi + 0.19 if kind == 9 else 2.4)
            p = base.lerp(top, 0.28 + 0.65 * t)
            end = p + size * (
                radial(angle) * (0.12 if kind == 9 else 0.31)
                + z * (0.12 if kind == 9 else 0.44)
            )
            stem([p, end], [0.014, 0.008], 12, 5)
            blade(
                end,
                angle,
                size * 0.57,
                (t - 0.51) * size * 0.64,
                size * (0.103 if kind == 9 else 0.217),
                rng.randrange(17, 21) if kind == 9 else rng.randrange(9, 13),
                size * 0.14,
                "oval" if kind == 9 else "arrow",
                10,
            )
        if v:
            if kind == 9:
                stem([top, top + z * 0.39], [0.012, 0.005], 50, 5)
                for j in range(6):
                    d = radial(a + j * pi)
                    p = top + z * (0.048 * j + 0.046)
                    leaf(
                        p,
                        d * (0.18 - 0.014 * j) + z * 0.122,
                        z.cross(d) * 0.052,
                        49 + j % 2,
                    )
                    stem(
                        [p + d * 0.061 + z * 0.066, p + d * 0.092 + z * 0.165],
                        [0.012, 0.005],
                        53,
                        5,
                    )
            else:
                tip = top + z * 0.31
                stem([top, tip], [0.018, 0.01], 13, 6)
                blade(tip, a, 0.078, 0.22, 0.078, 30, 0.038, "oval", 8)
                stem([tip, tip + z * 0.172], [0.024, 0.014], 45, 7)


cam = None
items = []
catalog = []
for kind, (key, label, taxon, fb) in enumerate(plants):
    for variant, form in enumerate(forms):
        rng.seed(700 + kind * 3 + variant)
        (grass, carpet, shrub, bank)[kind // 3](kind, variant)
        for i, c in enumerate(g.swatches):
            if i not in g.leaf_uv:
                g.leaf_uv[i] = [((c % 8 + 0.5) / 8, 1 - (c // 8 + 0.5) / 8)] * len(
                    g.faces[i]
                )
        name = key + "_" + form
        low = min(p.z for p in g.verts)
        if low > 0:
            for point in {id(p): p for p in g.verts}.values():
                point.z -= low
        obj = g.finish(name, 0)
        obj.location = ((variant - 1) * 2.8 + (kind % 3 - 1) * 9, kind // 3 * 4, 0)
        obj["taxon"] = taxon
        obj["FloraBrasil"] = "FB" + str(fb)
        obj["forma"] = form
        group = groups[kind // 3]
        collection = b.data.collections.get(group) or b.data.collections.new(group)
        if group not in scene.collection.children:
            scene.collection.children.link(collection)
        scene.collection.objects.unlink(obj)
        collection.objects.link(obj)
        items.append(obj)
        obj.data.calc_loop_triangles()
        catalog.append(
            [
                name,
                label,
                taxon,
                fb,
                group,
                len(obj.data.loop_triangles),
                *[round(x, 4) for x in obj.dimensions],
            ]
        )
with open("catalogo.csv", "w") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(
        [
            "modelo",
            "nome",
            "especie",
            "FB",
            "grupo",
            "triangulos",
            "largura_m",
            "profundidade_m",
            "altura_m",
        ]
    )
    w.writerows(catalog)
cam = g.studio()
cam.location = (0, -20, 20)
g.aim(cam, (0, 6, 0.45))
cam.data.ortho_scale = 28
scene.render.filepath = "//Colecao.png"
b.ops.wm.save_as_mainfile(filepath=str(out / "Nativas.blend"), compress=True)
