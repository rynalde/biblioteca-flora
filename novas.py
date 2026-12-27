"""Species for the Amazon, cerrado, caatinga and flooded-field biomes, in the B3 style.

Same atlas (ciclo/Ciclo.png), same veined leaflets and same stem, frond and fruit helpers as ciclo.py.
Run with Blender 5.3:  PYTHONPATH=<pillow> blender -b --python-use-system-env -P novas.py -- [names]
"""

import os
import sys
from math import cos, pi, sin, sqrt, tau
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here)] + [p for p in os.environ.get("PYTHONPATH", "").split(":") if p]
# ciclo.py builds everything on import: take only its helpers.
source = (here / "ciclo.py").read_text().split("def build_all")[0]
source = source.replace('atlas.save("Ciclo.png")', "")
scope = {"__file__": str(here / "ciclo.py"), "__name__": "ciclo"}
exec(compile(source, "ciclo.py", "exec"), scope)
b, V, g, rng, Random = (scope[k] for k in ("b", "V", "g", "rng", "Random"))
O, X, Y, z = (scope[k] for k in "OXYz")
oval, foliage, save, unique = (scope[k] for k in ("oval", "foliage", "save", "unique"))
wood, save_trunk = scope["wood"], scope["save_trunk"]
face, leaf, leaflet, radial, stem = g.face, g.leaf, g.leaflet, g.radial, g.stem
out = here / "novas"
out.mkdir(exist_ok=True)
os.chdir(out)
trunks = "--troncos" in sys.argv  # only <name>_Tronco: the full models stay as they are
wanted = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
wanted = [w for w in wanted if not w.startswith("--")]


def bend(points, n):
    """Catmull-Rom through the control points: a limb grows in curves, not in straight bars."""
    p = [V(q) for q in points]
    p = [p[0] * 2 - p[1]] + p + [p[-1] * 2 - p[-2]]
    r = []
    for i in range(1, len(p) - 2):
        for j in range(n):
            t = j / n
            r.append(
                0.5
                * (
                    2 * p[i]
                    + (p[i + 1] - p[i - 1]) * t
                    + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t
                    + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t**3
                )
            )
    return r + [p[-2]]


def limb(points, r0, r1, c, n=6, steps=3, power=1.0):
    path = bend(points, steps)
    m = len(path) - 1
    stem(path, [r0 + (r1 - r0) * (i / m) ** power for i in range(m + 1)], c, n)
    return path


def along(path, t):
    f = min(max(t, 0), 0.9999) * (len(path) - 1)
    return path[int(f)].lerp(path[int(f) + 1], f % 1)


def across(d):
    s = d.cross(z)
    return s.normalized() if s.length > 1e-3 else X.copy()


def fingers(p, d, size, count, tint, spread=2.2, droop=0.35):
    """Palmate leaf: veined leaflets fanned around the end of a petiole."""
    d = d.normalized()
    side = across(d)
    for i in range(count):
        a = (i / (count - 1) - 0.5) * spread
        k = size * (1 - 0.3 * abs(a) / (spread / 2))
        leaflet(p, (d * cos(a) + side * sin(a)) * k - z * k * droop * rng.uniform(0.6, 1.3), tint + rng.choice([-1, 0, 0, 1]))


def sprig(p, d, length, size, pairs, tint, droop=0.3, wood=9):
    """Leafy twig: alternate veined leaves along a curved axis."""
    d = d.normalized()
    side = across(d)

    def axis(t):
        return p + d * length * t - z * length * droop * t * t

    stem([axis(0), axis(0.5), axis(1)], [0.014 * size / 0.3, 0.009 * size / 0.3, 0.004], wood, 3)
    for i in range(pairs):
        t = 0.22 + 0.68 * i / max(1, pairs - 1)
        for s in (-1, 1):
            v = side * s * rng.uniform(0.75, 1) + d * 0.55 - z * rng.uniform(0.05, 0.45)
            leaflet(axis(t), v.normalized() * size * rng.uniform(0.82, 1.1), tint + rng.choice([-1, 0, 0, 1]))
    leaflet(axis(1), (d - z * droop).normalized() * size, tint + 1)


def shell(count, squash=1.0, low=-0.25):
    """Even directions over the crown, from slightly below the horizon to the top."""
    for i in range(count):
        h = low + (1 - low) * (i + 0.5) / count
        a = i * 2.39996
        r = sqrt(max(0, 1 - h * h))
        yield V((cos(a) * r, sin(a) * r, h * squash))


def crown_tint(h):
    # Shaded greens below, sunlit greens on top.
    return max(9, min(13, round(10.4 + 2.2 * h + rng.uniform(-0.5, 0.5))))


# TREES -------------------------------------------------------------------------------------------------


def sumauma():
    # Kapok: buttress roots, pale smooth bole, storeys of level limbs and an umbrella crown.
    trunk = [(0, 0, 0), (0.03, 0, 1.6), (-0.05, 0.05, 4.2), (0.06, 0, 6.6), (0.02, 0.03, 8.3), (0.1, 0, 9.6)]
    path = limb(trunk, 0.62, 0.2, 6, 11, 3, 0.8)
    for i in range(7):
        a = i * tau / 7 + rng.uniform(-0.18, 0.18)
        d = radial(a)
        w = z.cross(d)
        reach, top = rng.uniform(1.35, 2.0), rng.uniform(1.7, 2.9)
        crest = [d * 0.42 + z * top, d * 0.62 + z * top * 0.62, d * 0.95 + z * top * 0.3, d * reach * 0.8 + z * top * 0.1, d * reach + w * 0.12]
        thick = [0.05, 0.07, 0.075, 0.07, 0.03]
        foot = [d * 0.3 + z * top, d * 0.3, d * 0.6, d * reach * 0.75, d * reach * 1.02 + w * 0.12]
        for k in range(4):
            for s in (-1, 1):
                q = [crest[k], crest[k + 1], foot[k + 1] + w * s * thick[k + 1] * 2.1, foot[k] + w * s * thick[k] * 2.1]
                face(q[::s], 5 + (s + k) % 2)
    wood(0)
    tips = []
    for i in range(15):
        t = i / 14
        base = along(path, 0.63 + 0.36 * t)
        a = i * 2.39996 + 0.4
        d = radial(a)
        reach = (5.0 - 2.7 * t * t) * rng.uniform(0.86, 1.06)
        rise = 0.35 + 1.25 * t
        arm = limb([base, base + d * reach * 0.35 + z * rise * 0.55, base + d * reach * 0.72 + z * rise * 0.8, base + d * reach + z * rise], 0.17 - 0.08 * t, 0.03, 6, 5, 2)
        tips.append((arm[-1], d, t))
        for s in (-1, 1):
            q = along(arm, 0.5 + 0.12 * (s + 1))
            e = (d + z.cross(d) * s * rng.uniform(0.7, 1.1)).normalized()
            end = q + e * reach * rng.uniform(0.34, 0.46) + z * rng.uniform(0.25, 0.6)
            limb([q, q.lerp(end, 0.5) + z * 0.08, end], 0.055, 0.02, 6, 4, 1)
            tips.append((end, e, t))
    for p, d, t in tips:
        for k in range(4):
            a = k * tau / 4 + rng.uniform(-0.4, 0.4)
            out_ = (d * 0.45 + radial(a)).normalized()
            q = p + out_ * rng.uniform(0.12, 0.5) + z * rng.uniform(-0.05, 0.38)
            stem([p, q], [0.018, 0.009], 7, 3)
            fingers(q, out_ + z * 0.22, rng.uniform(0.68, 0.86), 5, crown_tint(0.15 + 0.6 * t), 3.4, 0.3)


def pequi():
    # Cerrado tree: crooked corky wood, thick limbs, big three-part leaves, pale flowers and green fruit.
    limb([(0, 0, 0), (0.09, 0.02, 0.5), (-0.05, 0.05, 1.05), (0.06, 0, 1.55)], 0.26, 0.19, 4, 9, 3)
    wood(0)
    top = V((0.06, 0, 1.52))
    ends = []
    for i in range(6):
        d = radial(i * tau / 6 + rng.uniform(-0.25, 0.25))
        w = z.cross(d)
        reach = rng.uniform(1.7, 2.35)
        kink = w * rng.uniform(-0.35, 0.35)
        arm = limb([top, top + d * reach * 0.32 + z * 0.5 + kink, top + d * reach * 0.62 + z * 0.75 - kink, top + d * reach + z * rng.uniform(1.35, 1.9)], 0.125, 0.035, 4, 6, 3)
        ends.append((arm[-1], d))
        for s in (-1, 1):
            q = along(arm, 0.52 + 0.1 * s)
            e = (d * 0.55 + w * s).normalized()
            end = q + e * rng.uniform(0.75, 1.15) + z * rng.uniform(0.55, 1.05)
            limb([q, q.lerp(end, 0.45) + e * 0.14, end], 0.058, 0.022, 4, 5, 2)
            ends.append((end, e))
    lead = limb([top, top + V((-0.12, 0.1, 0.8)), top + V((0.1, -0.05, 1.7)), top + V((0, 0.05, 2.5))], 0.13, 0.03, 4, 6, 3)
    ends += [(lead[-1], z * 0.6 + X * 0.2), (along(lead, 0.7), X * -1), (along(lead, 0.55), Y)]
    for j, (p, d) in enumerate(ends):
        for k in range(8):
            a = k * 2.39996
            u = (radial(a) * sqrt((k + 0.5) / 8) * 1.15 + d * 0.3 + z * 0.35).normalized()
            q = p + u * rng.uniform(0.16, 0.46)
            stem([p, q], [0.014, 0.008], 26, 3)
            fingers(q, u - z * 0.1, rng.uniform(0.46, 0.58), 3, crown_tint((q.z - 2.2) / 3), 2.0, 0.42)
        if j % 3 == 0:
            for k in range(3):
                q = p + radial(k * 2.1 + j) * 0.17 - z * 0.24
                stem([p, q + z * 0.07], [0.01, 0.007], 27, 3)
                oval(q, 0.088, 0.085, 57, 8, 5)
        elif j % 3 == 1:
            for k in range(5):
                q = p + radial(k * tau / 5) * 0.09 + z * 0.3
                stem([p + z * 0.05, q], [0.008, 0.005], 27, 3)
                for m in range(4):
                    e = radial(m * tau / 4 + k)
                    leaf(q, e * 0.075 + z * 0.05, z.cross(e) * 0.03, 45)


def juazeiro():
    # Dense, low and dark evergreen dome with a short trunk: the shade of the caatinga.
    limb([(0, 0, 0), (-0.05, 0.03, 0.55), (0.05, 0, 1.15)], 0.25, 0.18, 3, 9, 3)
    wood(0)
    top = V((0.04, 0, 1.1))
    for i in range(9):
        d = radial(i * 2.39996)
        t = i / 8
        end = top + d * (1.75 - 1.1 * t) + z * (0.8 + 1.9 * t)
        limb([top + z * 0.1 * t, top.lerp(end, 0.4) + d * 0.18, end], 0.105, 0.022, 3, 5, 3)
    centre = V((0, 0, 2.62))
    for layer, count, size in ((1.0, 98, 0.37), (0.66, 28, 0.38)):
        for i, u in enumerate(shell(count, 0.88, -0.42 if layer == 1 else -0.2)):
            lump = layer * (1 + 0.12 * sin(5 * u.x + 2) * cos(4 * u.y) + rng.uniform(-0.05, 0.05))
            p = centre + V((u.x * 1.95, u.y * 1.95, u.z * 1.75)) * lump
            d = (u * 0.8 + radial(i * 1.7) * 0.8).normalized()
            sprig(p - d * 0.16, d, 0.44, size, 2, max(8, crown_tint(u.z) - (1 if layer == 1 else 2)), 0.34, 3)
            if layer == 1 and i % 6 == 0:
                for k in range(3):
                    oval(p + radial(k * 2.1) * 0.07 - z * 0.1 + u * 0.16, 0.036, 0.036, 43, 5, 3)


def feather(p, a, reach, rise, arch, count, width, tint, droop=0.9, thick=0.034, blade=0.055, fall=0.0):
    """Feather frond with slim hanging leaflets."""
    d = radial(a)
    side = z.cross(d)

    def axis(t):
        return p + d * reach * (t - fall * t * t) + z * (rise * t + 4 * arch * t * (1 - t) - fall * reach * t**3)

    stem([axis(k / 9) for k in range(10)], [thick * (1 - 0.88 * k / 9) for k in range(10)], 27, 4)
    for j in range(count):
        t = 0.13 + j * 0.85 / count
        w = width * sin(0.35 + t * 2.7) ** 0.7
        tangent = (axis(min(1, t + 0.04)) - axis(t - 0.02)).normalized()
        for s in (-1, 1):
            v = side * s * w + tangent * w * 0.5 - z * w * droop * rng.uniform(0.85, 1.12)
            leaf(axis(t), v, tangent * s * blade, tint + rng.randrange(2))


def acai():
    # Clump of slender grey stems, smooth green crownshaft, light weeping fronds and purple bunches.
    lean = [(0.15, 7.0), (1.5, 6.1), (2.7, 6.6), (4.1, 5.2), (5.3, 3.9)]
    for i, (a, h) in enumerate(lean):
        d = radial(a)
        start = len(g.faces)
        foot = d * (0.2 + 0.05 * i)
        path = limb([foot, foot + d * 0.12 + z * h * 0.33, foot + d * 0.42 + z * h * 0.7, foot + d * 0.85 + z * h], 0.082, 0.055, 6, 6, 4)
        for k in range(4, len(path) - 1, 3):
            q = path[k]
            stem([q - z * 0.012, q + z * 0.022], [0.078, 0.078], 5, 6)
        wood(start)
        head = path[-1]
        shaft = head + d * 0.05 + z * 0.62
        stem([head, head + z * 0.1, head.lerp(shaft, 0.6), shaft], [0.064, 0.088, 0.075, 0.045], 19, 7)
        n = 9 if i < 3 else 7
        for k in range(n):
            t = k / (n - 1)
            feather(shaft - z * 0.05 * (1 - t), k * 2.39996 + i, 1.75 - 0.35 * t, -0.25 + 1.5 * t, 0.34, 13, 0.54, 18 + (k % 3), 1.15, 0.026, 0.042, 0.14)
        # Dry spathe and hanging fruit below the crownshaft.
        if i < 4:
            for s in range(1):
                root = head + z * 0.02
                for k in range(7):
                    f = radial(a + 1.2 + s * 2.6 + (k - 3) * 0.26)
                    end = root + f * (0.2 + 0.03 * (k % 3)) - z * (0.28 + 0.16 * (k % 4))
                    stem([root, root + f * 0.18 - z * 0.03, end], [0.01, 0.008, 0.005], 50 if k % 2 else 34, 3)
                    for m in range(3):
                        oval(end.lerp(root + f * 0.18 - z * 0.03, m * 0.33) + f * 0.012, 0.042, 0.05, 48, 4, 3)


def fan(p, a, reach, rise, size, tint, rays=17, droop=0.42):
    """Costapalmate leaf: long petiole and a round pleated fan split into blades with falling tips."""
    d = radial(a)
    path = limb([p, p + d * reach * 0.5 + z * (rise * 0.62 + 0.12), p + d * reach + z * rise], 0.045, 0.022, 26, 5, 3)
    hub = path[-1]
    axis = (path[-1] - path[-2]).normalized()
    side = z.cross(d)
    up = axis.cross(side).normalized()
    if up.z < 0:
        up = -up
    for i in range(rays):
        f = i / (rays - 1) - 0.5
        t = f * 4.7
        ray = axis * cos(t) + side * sin(t)
        w = across(ray)
        w = (up.cross(ray)).normalized()
        k = size * (1 - 0.28 * abs(f * 2) ** 2)
        c = tint + (i % 2)
        mid = hub + ray * k * 0.56 + up * 0.03
        tip = hub + ray * k * rng.uniform(0.94, 1.06) - z * k * droop * rng.uniform(0.7, 1.25)
        edge = k * 0.56 * 0.142
        for s in (-1, 1):
            e = mid + w * s * edge - up * 0.05
            face([hub, e, mid][::s], c)
            face([mid, e, tip][::s], c + (s == 1))


def buriti():
    # Tall straight column, a round head of huge fans, a skirt of dry ones and long red-brown bunches.
    path = limb([(0, 0, 0), (0.02, 0, 2.2), (-0.03, 0.02, 4.6), (0.02, 0, 6.6)], 0.235, 0.17, 5, 10, 5)
    stem([O, z * 0.16], [0.33, 0.245], 4, 10)
    for k in range(2, len(path) - 1, 2):
        stem([path[k] - z * 0.02, path[k] + z * 0.02], [0.232, 0.225], 4, 10)
    wood(0)
    top = path[-1]
    for i in range(20):
        t = i / 19
        q = top + z * 0.42 * t + radial(i * 2.39996) * 0.1
        stem([q - z * 0.22, q + radial(i * 2.39996) * 0.1 + z * 0.12], [0.085, 0.04], 26 if t > 0.25 else 34, 4)
        dry = i < 3
        rise = -0.75 if dry else -0.55 + 2.1 * t
        fan(q, i * 2.39996, (0.75 if dry else 1.25) * (1 - 0.45 * t**3), rise, 1.12 if not dry else 0.85, 52 if dry else 17 + int(3.5 * t) + i % 2, 15 if dry else 17, 1.1 if dry else 0.42)
    for s in range(3):
        d = radial(0.6 + s * tau / 3)
        spine = limb([top + z * 0.1, top + d * 0.5 + z * 0.12, top + d * 0.72 - z * 0.55, top + d * 0.74 - z * 1.5], 0.032, 0.012, 34, 5, 4)
        for k in range(26):
            q = along(spine, 0.42 + 0.58 * k / 25)
            e = radial(k * 2.39996)
            p = q + e * rng.uniform(0.07, 0.13)
            oval(p, 0.05, 0.062, 51 if k % 3 else 62, 6, 4)


def column(path, r, tint, ribs=6, crown=True, thorns=1):
    """Cactus arm: deep ribs, a paler crest and a row of spines on each crest."""
    pts = [V(p) for p in path]
    n = ribs * 2
    prev = None
    ref = None
    m = len(pts) - 1
    for j, p in enumerate(pts):
        d = (pts[min(j + 1, m)] - pts[max(0, j - 1)]).normalized()
        if ref is None:
            ref = across(d) if abs(d.z) < 0.99 else X.copy()
        u = (ref - d * ref.dot(d)).normalized()
        v = d.cross(u)
        ref = u
        k = r * (0.86 if j == 0 else 1.0) * (1 + 0.07 * sin(j * 2.1))
        if j == m and crown:
            k *= 0.62
        ring = [p + (u * cos(tau * i / n) + v * sin(tau * i / n)) * k * (1.0 if i % 2 == 0 else 0.66) for i in range(n)]
        if prev:
            for i in range(n):
                shade = tint + (1 if (i % 2 == 0) else 0)
                face([prev[i - 1], prev[i], ring[i], ring[i - 1]], shade)
                if i % 2 == 0 and (thorns == 1 or (j + i // 2) % thorns == 0):
                    e = (ring[i] - p).normalized()
                    q = prev[i].lerp(ring[i], 0.5)
                    for s in (-1, 1):
                        w = d.cross(e) * s
                        tip = q + e * r * 0.42 + w * r * 0.3 + d * r * 0.16
                        face([q - d * 0.006, q + d * 0.006, tip], 45)
        prev = ring
    if crown:
        tip = pts[-1] + (pts[-1] - pts[-2]).normalized() * r * 0.42
        for i in range(n):
            face([prev[i - 1], prev[i], tip], tint + 2)
    return pts


def cactus_flower(p, d, size, open_=True):
    if open_:
        stem([p, p + d * size * 0.8], [size * 0.12, size * 0.2], 58, 6)
        q = p + d * size * 0.75
        u = across(d)
        w = d.cross(u)
        for i in range(12):
            e = u * cos(tau * i / 12) + w * sin(tau * i / 12)
            leaf(q, (e + d * (0.75 if i % 2 else 0.35)).normalized() * size * 0.85, d.cross(e) * size * 0.2, 47 if i % 2 else 45)
        oval(q + d * size * 0.12, size * 0.12, size * 0.12, 43, 6, 4)
    else:
        oval(p + d * size * 0.45, size * 0.4, size * 0.5, 50, 9, 6)


def mandacaru():
    base = column(bend([(0, 0, 0), (0.02, 0, 0.7), (0, 0.02, 1.7), (0.03, 0, 2.8), (0, 0, 3.75)], 4), 0.2, 9, 7)
    wood(0)
    arms = [(0.2, 0.95, 0.62, 3.2), (1.65, 1.3, 0.72, 3.5), (3.0, 0.8, 0.8, 2.75), (4.3, 1.55, 0.6, 3.75), (5.4, 1.15, 0.92, 3.05)]
    for i, (a, h, reach, top) in enumerate(arms):
        d = radial(a)
        path = [z * h, d * reach * 0.55 + z * (h + 0.03), d * reach + z * (h + 0.34), d * reach * 1.04 + z * (h + top) * 0.5, d * reach * 1.0 + z * top]
        start = len(g.faces)
        arm = column(bend(path, 4), 0.135, 9 + i % 2, 6)
        w = z.cross(d)
        if i % 2 == 0:
            q = arm[len(arm) // 2]
            column(bend([q, q + w * 0.3 + z * 0.05, q + w * 0.42 + z * 0.4, q + w * 0.42 + z * 0.95], 3), 0.105, 10, 6)
        wood(start)
        tip = arm[-1]
        cactus_flower(tip - z * 0.14 + d * 0.1, (d + z * 0.4).normalized(), 0.24, True)
        cactus_flower(arm[-3] + w * 0.12, w, 0.17, False)
        cactus_flower(arm[-4] - w * 0.12, -w, 0.17, False)
    cactus_flower(base[-1] + z * 0.05, z, 0.26, True)


def xique_xique():
    for i in range(9):
        a = i * 2.39996
        d = radial(a)
        t = i / 8
        reach = 0.62 - 0.4 * t
        h = 0.62 + 0.62 * t
        column(bend([d * 0.06 * i / 3, d * reach * 0.62 + z * 0.12, d * reach + z * h * 0.52, d * reach * (1.12 - 0.2 * t) + z * h], 3), 0.082, 9 + i % 2, 5, True, 2)
        if i % 3 == 0:
            cactus_flower(d * reach * 1.05 + z * (h - 0.02), (z + d * 0.3).normalized(), 0.12, i % 2 == 0)


# UNDERGROWTH ----------------------------------------------------------------------------------------------


def tucum():
    for i in range(4):
        d = radial(i * tau / 4 + 0.3)
        h = [1.15, 0.8, 0.62, 0.42][i]
        path = limb([d * 0.15, d * 0.2 + z * h * 0.5, d * 0.28 + z * h], 0.055, 0.045, 1, 6, 3)
        for k in range(12):
            q = along(path, 0.08 + 0.055 * k)
            e = radial(k * 2.39996)
            face([q + e * 0.04 - z * 0.008, q + e * 0.04 + z * 0.008, q + e * 0.17 - z * 0.03], 0)
        for k in range(5 if i < 2 else 4):
            t = k / 4
            feather(path[-1], k * 2.39996 + i, 1.05 - 0.2 * t, 0.12 + 0.85 * t, 0.2, 8, 0.36, 17 + k % 3, 0.55, 0.02, 0.03, 0.1)
    for k in range(9):
        oval(radial(k * 2.4) * 0.07 + V((0.28, 0.02, 1.02 - 0.03 * k)), 0.034, 0.034, 48, 5, 3)


def blade(p, d, length, width, tint, fall=0.35, joints=4):
    side = across(d + X * 0.01)
    flat = V((d.x, d.y, 0))

    def axis(t):
        return p + d * length * t + (flat * 0.6 - z) * length * fall * t * t

    prev = (p, p)
    for i in range(1, joints + 1):
        t = i / joints
        w = width * (1 - t) ** 0.75
        q = axis(t)
        cur = (q - side * w, q + side * w)
        face([prev[0], prev[1], cur[1], cur[0]] if i > 1 and w > 0 else ([p, cur[1], cur[0]] if i == 1 else [prev[0], prev[1], q]), tint + (i % 2))
        prev = cur


def capim_dourado():
    for i in range(34):
        a = i * 2.39996
        d = (radial(a) * rng.uniform(0.25, 0.95) + z).normalized()
        blade(radial(a) * 0.05, d, rng.uniform(0.24, 0.4), 0.011, 29 if i % 3 else 59, 0.5, 3)
    for i in range(30):
        a = i * 2.39996 + 0.7
        d = (radial(a) * rng.uniform(0.05, 0.42) + z).normalized()
        h = rng.uniform(0.6, 0.92)
        p = radial(a) * 0.04
        tip = p + d * h
        stem([p, p.lerp(tip, 0.5) + radial(a) * 0.012, tip], [0.0055, 0.0045, 0.003], 42 if i % 3 else 43, 3)
        for k in range(6):
            e = radial(k * tau / 6)
            leaf(tip, e * 0.034 + z * 0.012, z.cross(e) * 0.01, 45 if k % 2 else 47)


def capim_alagado():
    for i in range(62):
        a = i * 2.39996
        r = 0.62 * sqrt((i + 0.5) / 62)
        d = (radial(a + rng.uniform(-0.6, 0.6)) * rng.uniform(0.12, 0.5) + z).normalized()
        blade(radial(a) * r, d, rng.uniform(0.85, 1.55), 0.024, 20 + rng.randrange(4), rng.uniform(0.1, 0.32), 4)
    for i in range(9):
        p = radial(i * 2.39996) * 0.42 * sqrt(i / 9)
        tip = p + radial(i * 2.1) * 0.14 + z * rng.uniform(1.25, 1.6)
        stem([p, tip], [0.009, 0.005], 27, 3)
        for k in range(8):
            q = p.lerp(tip, 0.76 + 0.03 * k)
            e = radial(k * 2.4)
            leaf(q, e * 0.07 + z * 0.045, z.cross(e) * 0.012, 41 if k % 2 else 42)


def cipo():
    # Lianas and heart-leaved climbers taking over a dead snag.
    snag = limb([(0, 0, 0), (0.05, 0.02, 0.9), (-0.04, 0, 1.8), (0.05, 0.03, 2.55)], 0.2, 0.13, 2, 8, 3)
    stem([O, z * 0.2], [0.3, 0.2], 2, 8)
    limb([along(snag, 0.8), along(snag, 0.8) + V((0.28, 0.1, 0.18)), along(snag, 0.8) + V((0.42, 0.12, 0.5))], 0.07, 0.03, 2, 5, 2)
    for i in range(5):
        turns = 1.1 + 0.25 * i
        points = []
        for k in range(7):
            t = k / 6
            a = i * tau / 5 + t * turns * (1 if i % 2 else -1) * 2.6
            points.append(along(snag, t * (0.72 + 0.07 * i)) + radial(a) * (0.34 * (1 - t) ** 3 + 0.2 - 0.05 * t))
        path = limb(points, 0.03, 0.012, 4, 4, 2)
        for k in range(12):
            q = along(path, 0.1 + 0.075 * k)
            e = V((q.x, q.y, 0)).normalized()
            e = (e + z.cross(e) * rng.uniform(-0.8, 0.8) + z * 0.1).normalized()
            stem([q, q + e * 0.08], [0.006, 0.004], 27, 3)
            leaflet(q + e * 0.08, (e - z * 0.75).normalized() * rng.uniform(0.22, 0.33), 10 + k % 4)
            if k % 5 == 1:
                for m in range(5):
                    f = radial(m * tau / 5)
                    leaf(q + e * 0.12, f * 0.055 + e * 0.05, z.cross(f) * 0.022, 41)
    for i in range(3):
        a = 0.6 + i * 2.1
        q = along(snag, 0.86) + radial(a) * 0.14
        path = limb([q, q + radial(a) * 0.3 - z * 0.25, q + radial(a) * 0.34 - z * (0.9 + 0.35 * i)], 0.014, 0.006, 4, 4, 3)
        for k in range(6):
            p = along(path, 0.2 + 0.16 * k)
            leaflet(p, (radial(k * 2.4) * 0.8 - z * 0.6).normalized() * 0.2, 11 + k % 3)


def lily(centre, r, tint, rim):
    """Floating pad: wedge with radial veins, notch and, for the giant one, an upturned rim."""
    n = 26
    a0 = rng.uniform(0, tau)
    ring = lambda k, s, h: centre + radial(a0 + 0.1 + (tau - 0.2) * k / n) * r * s * (1 + 0.012 * sin(k * 3)) + z * h
    for k in range(n):
        c = tint + (k % 2)
        face([centre, ring(k, 0.5, 0.012), ring(k + 1, 0.5, 0.012)], c + 1)
        face([ring(k, 0.5, 0.012), ring(k, 0.94, 0.0), ring(k + 1, 0.94, 0.0), ring(k + 1, 0.5, 0.012)], c)
        if rim:
            face([ring(k, 0.94, 0), ring(k, 1.0, rim), ring(k + 1, 1.0, rim), ring(k + 1, 0.94, 0)], 23)
            face([ring(k, 0.945, -0.004), ring(k + 1, 0.945, -0.004), ring(k + 1, 1.005, rim), ring(k, 1.005, rim)], 50)
    for k in range(0, n + 1, 2):
        v = ring(k, 0.93, 0.008) - centre
        side = z.cross(v).normalized()
        face([centre + z * 0.016 - side * 0.013, centre + z * 0.016 + side * 0.013, centre + v + z * 0.004], 22)


def vitoria_regia():
    for x, y, r, rim in ((0, 0, 0.86, 0.095), (1.32, 0.62, 0.55, 0.075), (-0.95, 0.98, 0.42, 0.06), (0.55, -1.02, 0.36, 0.05)):
        lily(V((x, y, 0.03)), r, 19, rim)
    p = V((0.93, -0.32, 0.02))
    stem([p, p + z * 0.1], [0.022, 0.03], 50, 6)
    for ringi, (count, tilt, size, c) in enumerate(((9, 0.25, 0.21, 47), (8, 0.75, 0.2, 46), (6, 1.5, 0.16, 50))):
        for k in range(count):
            e = radial(k * tau / count + ringi * 0.3)
            leaf(p + z * 0.1, (e + z * tilt).normalized() * size, z.cross(e) * 0.05, c)
    oval(p + z * 0.15, 0.035, 0.04, 43, 7, 4)


def aguape():
    for i in range(9):
        c = radial(i * 2.39996) * 0.72 * sqrt((i + 0.3) / 9)
        for k in range(6):
            a = k * 2.39996 + i
            d = radial(a)
            root, bulb = c + d * 0.02, c + d * 0.075 + z * 0.07
            tip = c + d * 0.17 + z * rng.uniform(0.17, 0.27)
            stem([root, bulb, tip], [0.012, 0.03, 0.009], 22, 5)
            v = (d + z * 0.35).normalized()
            s = z.cross(d) * 0.075
            c0 = 18 + k % 3
            n = tip + v * 0.075 - z * 0.012
            for sgn in (-1, 1):
                pts = [tip, tip + v * 0.03 + s * sgn * 0.8, tip + v * 0.09 + s * sgn, tip + v * 0.145 + s * sgn * 0.55, tip + v * 0.165]
                for m in range(4):
                    face([n, pts[m], pts[m + 1]][::-sgn], c0 + (sgn == 1))
        if i % 3 == 0:
            top = c + z * 0.46
            stem([c + z * 0.03, top], [0.012, 0.007], 27, 4)
            for k in range(12):
                e = radial(k * 2.39996)
                leaf(c + z * (0.3 + 0.014 * k), e * 0.062 + z * 0.02, z.cross(e) * 0.024, 50 if k % 3 else 47)


def monte_palha():
    for i in range(8):
        a = i * 2.39996
        p = radial(a + 2.6) * rng.uniform(0.05, 0.3) + z * (0.03 + 0.035 * i)
        foliage(1, p, a, rng.uniform(0.66, 0.84), -0.03 - 0.03 * i, 3 if i % 3 else 2, 0.05, 0.34)
    for v in unique():
        v.z = max(0.0, v.z)


def bromelia(p, size, tint):
    for k in range(13):
        d = radial(k * 2.39996)
        leaf(p, (d + z * (0.35 + 0.08 * k)).normalized() * size, z.cross(d) * size * 0.14, tint + k % 2)
    leaf(p, z * size * 0.9, X * size * 0.1, 50)


def tronco_musgo():
    # Fallen log being taken over: ferns, bromeliads and moss leaves.
    limb([(0, -1.5, 0.36), (0.06, -0.5, 0.4), (-0.04, 0.5, 0.38), (0.03, 1.5, 0.34)], 0.4, 0.33, 2, 11, 3)
    for y in (-1.51, 1.51):
        stem([V((0.0, y * 0.99, 0.36)), V((0.0, y, 0.36))], [0.31, 0.3], 6, 11)
    limb([(0.2, 0.3, 0.55), (0.42, 0.42, 0.9), (0.4, 0.5, 1.2)], 0.1, 0.05, 2, 6, 3)
    for i in range(46):
        a = rng.uniform(0.35, pi - 0.35)
        y = rng.uniform(-1.4, 1.4)
        n = V((cos(a), 0, sin(a)))
        q = V((0, y, 0.38)) + n * 0.385
        t = (radial(rng.uniform(0, tau)) + n * 0.35).normalized()
        leaflet(q, t * rng.uniform(0.13, 0.22), 9 + i % 4)
    bromelia(V((0.05, -0.75, 0.76)), 0.42, 20)
    bromelia(V((-0.08, 0.95, 0.72)), 0.34, 29)
    for i, y in enumerate((-1.1, 0.1, 1.25)):
        for k in range(5):
            feather(V((0.33 * (1 if i % 2 else -1), y, 0.12)), k * 1.26 + i, 0.5, 0.3, 0.12, 8, 0.12, 19 + k % 2, 0.35, 0.008, 0.02)


def tronco_babacu():
    # Fallen babassu: ringed trunk with a hollow end, a few dead fronds and young ferns along it.
    path = limb([(0, -1.95, 0.3), (0.05, -0.7, 0.31), (-0.04, 0.7, 0.3), (0.02, 1.95, 0.27)], 0.29, 0.22, 3, 9, 3)
    for k in range(1, len(path) - 1):
        d = (path[k + 1] - path[k - 1]).normalized()
        r = 0.29 - 0.07 * k / (len(path) - 1)
        stem([path[k] - d * 0.025, path[k] + d * 0.025], [r * 1.1, r * 1.04], 2, 10)
    stem([path[0] - Y * 0.004, path[0] - Y * 0.012], [0.235, 0.23], 6, 10)
    stem([path[0] - Y * 0.013, path[0] - Y * 0.016], [0.12, 0.12], 1, 8)
    for i in range(3):
        foliage(1, path[-1] + z * 0.05, pi / 2 + (i - 1) * 0.7, 0.85, -0.12, 3, 0.09, 0.36)
    for i in range(16):
        q = along(path, rng.uniform(0.05, 0.9)) + z * 0.24
        t = (radial(rng.uniform(0, tau)) + z * 0.3).normalized()
        leaflet(q, t * rng.uniform(0.11, 0.18), 9 + i % 4)
    for y, sx in ((-1.2, 1), (0.6, -1)):
        for k in range(6):
            feather(V((0.27 * sx, y, 0.06)), k * 1.05, 0.46, 0.32, 0.1, 8, 0.12, 19 + k % 2, 0.35, 0.008, 0.02)
    for v in unique():
        v.z = max(0.0, v.z)


def toco_cogumelo():
    # Rotten stump: split bark, roots, shelf fungi, caps on stalks and creeping leaves.
    stem([O, z * 0.14, z * 0.42, z * 0.52], [0.36, 0.29, 0.26, 0.25], 3, 11)
    stem([z * 0.521, z * 0.524], [0.215, 0.21], 6, 11)
    stem([z * 0.525, z * 0.527], [0.11, 0.1], 4, 9)
    for i in range(6):
        d = radial(i * tau / 6 + 0.2)
        limb([d * 0.2 + z * 0.17, d * 0.36 + z * 0.07, d * rng.uniform(0.44, 0.52) + z * 0.01], 0.09, 0.02, 3, 5, 2)
        a = i * 1.15 + 0.5
        e = radial(a)
        h = 0.14 + 0.055 * i
        w = z.cross(e)
        rim = [z * h + e * 0.25 + e * 0.12 * sin(pi * k / 6) + w * 0.13 * cos(pi * k / 6) for k in range(7)]
        hub = z * (h + 0.045) + e * 0.22
        for p, q in zip(rim, rim[1:]):
            face([hub, p, q][::-1], 45 if i % 2 else 41)
            face([z * (h - 0.012) + e * 0.23, p, q], 46)
    for i in range(7):
        d = radial(i * 2.39996) * (0.06 + 0.02 * i)
        p = d + z * 0.52
        h = rng.uniform(0.07, 0.14)
        stem([p, p + z * h], [0.011, 0.009], 46, 5)
        oval(p + z * (h + 0.008), 0.045, 0.028, 40 if i % 2 else 55, 8, 4, 0.5)
    for i in range(14):
        a = i * 2.39996
        q = radial(a) * 0.29 + z * rng.uniform(0.05, 0.3)
        leaflet(q, (radial(a + 0.8) * 0.6 - z * 0.2 + radial(a) * 0.4).normalized() * 0.14, 10 + i % 4)


SPECIES = {
    # name in the library: (builder, group)
    "Sumauma_Adulto": sumauma,
    "Acai_FrutosMaduros": acai,
    "Pequi_FrutosMaduros": pequi,
    "Buriti_FrutosMaduros": buriti,
    "Mandacaru_FrutosMaduros": mandacaru,
    "Juazeiro_FrutosMaduros": juazeiro,
    "Tucum_Adulta": tucum,
    "CapimDourado_Adulta": capim_dourado,
    "XiqueXique_Adulta": xique_xique,
    "Cipo_Adulta": cipo,
    "VitoriaRegia_Adulta": vitoria_regia,
    "Aguape_Adulta": aguape,
    "CapimAlagado_Adulta": capim_alagado,
    "MontePalha_Adulta": monte_palha,
    "TroncoMusgo_Adulta": tronco_musgo,
    "TroncoBabacu_Adulta": tronco_babacu,
    "TocoCogumelo_Adulta": toco_cogumelo,
}
for i, (name, build) in enumerate(SPECIES.items()):
    if wanted and name.split("_")[0] not in wanted:
        continue
    if trunks and i > 5:
        continue
    rng.seed(1200 + i)
    build()
    if trunks:
        save_trunk(name)
        continue
    save(name, "Novas", 0, i)
if not wanted and not trunks:
    b.ops.wm.save_as_mainfile(filepath=str(out / "Novas.blend"), compress=True)
