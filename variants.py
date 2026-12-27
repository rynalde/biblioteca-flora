"""Build the B3 expansion independently from the original exports."""

import os
from math import cos, sin, tau
from pathlib import Path
from random import Random

import bpy as b
from mathutils import Matrix

import build as lib
from build import V, aim, compound, face, leaf, radial, scene, stem, verts, z

out = Path(__file__).resolve().parent / "variants"
out.mkdir(exist_ok=True)
os.chdir(out)
rand = Random(731)
lib.rng = rand
# Retain the original leaf veins and give the new plants their own color swatches.
for source, material, filename, changes in [
    (lib.atlas, lib.canopy, "Arariba.png", {7: "f4b535"}),
    (
        lib.img,
        lib.mat,
        "Palette.png",
        {7: "b98236", 28: "91ab49", 29: "a9c75a", 30: "c3d772", 31: "c1ad62"},
    ),
]:
    image = source.copy()
    size = image.width // 8
    for index, color in changes.items():
        x, y = index % 8 * size, index // 8 * size
        image.paste("#" + color, (x, y, x + size, y + size))
    image.save(filename)
    node = next(n for n in material.node_tree.nodes if n.type == "TEX_IMAGE")
    node.image = b.data.images.load(os.path.abspath(filename))
    node.image.pack()


def berry(p, r, h, c):
    ring = [p + radial(k * tau / 5) * r for k in range(5)]
    for k in range(5):
        face([ring[k - 1], ring[k], p + z * h], c)
        face([ring[k], ring[k - 1], p - z * h], c)


def tree(kind):
    # The paired trunks share a root flare, then diverge from near ground level.
    twin = kind == 1
    radius = [0.105, 0.18, 0.225][kind]
    for i in range(6):
        d = radial(i * tau / 6)
        stem(
            [
                z * radius * 1.7,
                d * radius * 1.4 + z * radius * 0.52,
                d * radius * 2.6 + z * 0.018,
            ],
            [radius * 0.57, radius * 0.52, 0.021],
            3,
            5,
        )
    for sign in [-1, 1] if twin else [1]:
        base = V((sign * 0.084 if twin else 0, 0, 0))
        top = V(
            (
                sign * 1.04 if twin else -0.23,
                sign * 0.15,
                [2.38, 3.55 + 0.34 * sign, 3.08][kind],
            )
        )

        def trunk(t):
            return base.lerp(top, t) + V(
                (sign * 0.12 * sin(t * 6), 0.08 * sin(5 * t), 0)
            )

        stem(
            [trunk(t / 7) for t in range(8)],
            [radius * f for f in (1.42, 1, 0.92, 0.86, 0.74, 0.62, 0.47, 0.28)],
            3,
            8,
        )
        n = [9, 8, 14][kind]
        for j in range(n):
            a = j * 2.4 + sign * 0.71
            t = j / (n - 1)
            spread = [0.83, 1.05, 1.86][kind] * (1 - t**1.8)
            center = (
                top
                + radial(a) * spread
                + z * (t * [1.55, 1.34, 0.88][kind] - 0.66 + rand.uniform(-0.1, 0.1))
            )
            start = trunk(0.54 + t * 0.43)
            elbow = start.lerp(center, 0.52) - z * 0.16
            stem([start, elbow, center], [radius * 0.46, 0.046, 0.016], 2, 5)
            for k in range([6, 7, 7][kind]):
                compound(center, k * 2.4 + j, rand.uniform(-0.18, 0.45))
            if kind == 2:
                for k in range(3):
                    tip = (
                        center
                        + radial(a + k * 2.1) * 0.38
                        + z * rand.uniform(0.45, 0.69)
                    )
                    stem([center, tip], [0.012, 0.005], 5, 3)
                    for m in range(5):
                        berry(
                            tip
                            - z * (m * 0.034)
                            + radial(m * 2.4) * (0.02 + 0.009 * m),
                            0.047,
                            0.064,
                            7,
                        )


def palm(kind):
    height, lean, spread, tiers = [
        (0.83, 0.09, 1.55, 5),
        (4.2, 1.47, 2.0, 5),
        (5.2, -0.27, 2.05, 7),
    ][kind]

    def axis(t):
        return V((lean * (1 - cos(t * 2.6)) / 1.86, 0.1 * sin(t * 5), height * t))

    rings = [4, 13, 16][kind]
    for j in range(rings):
        t = j / rings
        r = (0.236 - 0.116 * t) * [0.81, 1, 1.12][kind]
        stem(
            [axis(t), axis(t + 0.82 / rings), axis(t + 1 / rings)],
            [r * (1.3 if not j else 1.05), r * 0.94, r],
            4,
            8,
        )
    for j in range(tiers * 3):
        layer = j // tiers
        d = radial(j * 2.4 + kind * 0.75)
        side = z.cross(d)
        reach = spread * [1, 1.04, 0.64][layer] * rand.uniform(0.84, 1.07)
        rise = [0.32, 1.02, 1.91][layer] if not kind else [-1.04, 0.08, 1.44][layer]
        bend = rand.uniform(0.55, 0.85)

        def frond(t):
            return (
                axis(0.92 + 0.038 * layer)
                + d * reach * t
                + z * (rise * t + 4 * bend * t * (1 - t))
            )

        stem(
            [frond(k / 12) for k in range(13)],
            [0.043 - 0.04 * k / 12 for k in range(13)],
            19,
            5,
        )
        for k in range(16):
            t = 0.075 + 0.055 * k
            width = 0.41 * sin(t * 3.05) ** 0.64
            for s in (-1, 1):
                v = side * s * width + frond(t + 0.135) - frond(t) - z * width * 0.67
                tangent = (frond(t + 0.05) - frond(t)).normalized()
                leaf(
                    frond(t),
                    v,
                    tangent * s * 0.103,
                    16 + layer + rand.randrange(3) + (kind == 0),
                )
    if kind == 2:
        for j in range(3):
            d = radial(j * 2.1 - 1.1)
            p = axis(0.95)
            tip = p + d * 0.38 - z * 0.77
            stem([p, p + d * 0.34 - z * 0.09, tip], [0.048, 0.042, 0.014], 3, 5)
            for k in range(25):
                berry(
                    tip
                    + z * (k * 0.024)
                    + radial(k * 2.4) * (0.11 + 0.052 * sin(k * 0.14)),
                    0.079,
                    0.129,
                    rand.choice([2, 3, 7]),
                )


def banana(kind, offset, scale, angle):
    first = len(verts)
    height = [0.92, 2.24, 1.72][kind]
    stem(
        [(0, 0, 0), z * height * 0.8, z * (height + 0.4)], [0.142, 0.108, 0.045], 28, 9
    )
    angles = [-0.97, 3.87, 2.8, 0.32, 1.54, 3.28, -0.1, 2.12, 0.91]
    count = [6, 9, 8][kind]
    for i, a in enumerate(angles[:count]):
        d = radial(a)
        side = z.cross(d)
        age = i / (count - 1)
        reach = ([1.37, 2.08, 1.78][kind] - 0.38 * age) * rand.uniform(0.9, 1.1)
        lift = 0.18 + age**1.6 * [1.5, 1.93, 1.62][kind]

        def rib(t):
            return z * (height + 0.056 * i + lift * t + 2.52 * t * (1 - t)) + d * (
                reach * t + (0.197 - 0.0135 * i) * (1 - t) ** 5
            )

        lib.sheath(i, a, rib, height, pale=kind == 1)
        stem(
            [rib(k / 16) for k in range(1, 17)],
            [0.037 - 0.034 * k / 16 for k in range(1, 17)],
            29,
            5,
        )
        for sign in (-1, 1):

            def edge(t):
                w = [0.29, 0.48, 0.36][kind] * sin((t - 0.198) * 3.87) ** 0.51
                return (
                    rib(t)
                    + side * sign * w
                    + d * w * 0.19
                    - z * w * (0.53 + 0.18 * sin(18 * t + i) + 0.23 * (1 - age))
                )

            for k in range(16):
                t = 0.2 + 0.05 * k
                u = t + 0.05
                torn = k in (3, 5, 8, 11, 13, 14) and rand.random() > 0.18 + 0.35 * age
                color = min(29, 25 + int(3 * age) + rand.randrange(2) + (kind == 0))
                p = edge(u - 0.041 if torn else u)
                face([rib(t), edge(t), p][::sign], color)
                face([rib(t), p, rib(u)][::sign], color + 1)
    # Partially unfurled new blade.
    for k in range(12):

        def spear(t, side):
            return (
                z * (height + 0.19 + [1.62, 2.56, 1.89][kind] * t)
                + V((-0.23 * t * t, 0, 0))
                + V((side, 0.49 * side * side, -0.33)) * sin(t * 3.14) * 0.22
            )

        for sign in (-1, 1):
            a, b0 = k / 12, (k + 1) / 12
            points = [spear(a, 0), spear(a, sign), spear(b0, sign), spear(b0, 0)]
            if k == 0:
                points.pop(1)
            face(points[::sign], 29 + int(sign == 1))
    if kind == 1:
        for j in range(12):
            d = radial(j * tau / 12)
            side = z.cross(d)
            p = d * 0.266
            face(
                [
                    p - side * 0.052,
                    p + side * 0.052,
                    d * 0.17 + z * rand.uniform(0.38, 1.14),
                ],
                rand.choice([4, 5, 31]),
            )
    rotation = Matrix.Rotation(angle, 3, "Z")
    seen = set()
    for p in verts[first:]:
        if id(p) in seen:
            continue
        seen.add(id(p))
        p.rotate(rotation)
        p *= scale
        p += offset


groups = [
    ("Arariba", ["Jovem", "Duplo", "Florido"], [-5.53, -0.78, 5.08], 15.9, 2.55),
    ("Babacu", ["Jovem", "Curvo", "Frutos"], [-4.8, -1.35, 4.7], 15.9, 3.48),
    ("Bananeira", ["Jovem", "Alta", "Touceira"], [-4.3, -0.6, 3.9], 13.8, 2.54),
]
objects = []
for row, (name, labels, positions, width, h) in enumerate(groups):
    for kind, label in enumerate(labels):
        if row == 0:
            tree(kind)
        elif row == 1:
            palm(kind)
        else:
            banana(kind, V((0, 0, 0)), 1, 0)
            if kind == 2:
                banana(0, V((-0.43, -0.22, 0)), 0.63, 1.5)
                banana(0, V((0.51, 0.16, 0)), 0.79, -1)
        obj = lib.finish(name + "_" + label, positions[kind])
        obj.location.y = row * 7
        objects.append(obj)
cam = lib.studio()
cam.location = V((0, -24, 21))
aim(cam, (0, 7, 2.15))
cam.data.ortho_scale = 25
scene.render.resolution_x = 1600
scene.render.resolution_y = 1100
scene.render.filepath = "//Colecao.png"
b.ops.wm.save_as_mainfile(filepath=str(out / "Variantes.blend"), compress=True)
scene.render.resolution_y = 780
for row, (name, labels, positions, width, h) in enumerate(groups):
    for j, obj in enumerate(objects):
        obj.hide_render = j // 3 != row
    cam.location = V((0, row * 7 - 34, h + 4))
    aim(cam, (0, row * 7, h))
    cam.data.ortho_scale = width
    scene.render.filepath = "//" + name + "-grupo.png"
    b.ops.render.render(write_still=True)
