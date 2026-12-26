"""Plan geometry helpers. Points are (x, z) tuples in metres."""

import math

EPS = 5e-4  # half a millimetre: the format's resolution is one millimetre


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def mul(a, f):
    return (a[0] * f, a[1] * f)


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def length(a):
    return math.hypot(a[0], a[1])


def unit(a):
    n = length(a)
    return (a[0] / n, a[1] / n)


def left(d):
    """The plan direction of a node's local +Z when its local +X is d."""
    return (-d[1], d[0])


def rotate(p, deg):
    """Rotate a plan point about +Y by deg (right-hand rule, as glTF does)."""
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return (p[0] * c + p[1] * s, -p[0] * s + p[1] * c)


def area2(poly):
    return sum(cross(poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly)))


def area(poly):
    return abs(area2(poly)) / 2


def centroid(poly):
    return (sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly))


def _orient(a, b, c):
    v = cross(sub(b, a), sub(c, a))
    return 0 if abs(v) < 1e-9 else (1 if v > 0 else -1)


def _on_segment(a, b, p):
    return (_orient(a, b, p) == 0
            and min(a[0], b[0]) - 1e-9 <= p[0] <= max(a[0], b[0]) + 1e-9
            and min(a[1], b[1]) - 1e-9 <= p[1] <= max(a[1], b[1]) + 1e-9)


def segments_cross(a, b, c, d):
    """True when the open segments ab and cd cross in one interior point."""
    return (_orient(a, b, c) * _orient(a, b, d) < 0
            and _orient(c, d, a) * _orient(c, d, b) < 0)


def segments_touch(a, b, c, d):
    """True when ab and cd share any point, ends included."""
    return (segments_cross(a, b, c, d) or _on_segment(a, b, c) or _on_segment(a, b, d)
            or _on_segment(c, d, a) or _on_segment(c, d, b))


def on_boundary(p, poly):
    return any(_on_segment(poly[i], poly[(i + 1) % len(poly)], p) for i in range(len(poly)))


def inside(p, poly):
    """Strictly inside; a point on the boundary is not inside."""
    if on_boundary(p, poly):
        return False
    hit = False
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        if (a[1] > p[1]) != (b[1] > p[1]):
            if p[0] < a[0] + (p[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
                hit = not hit
    return hit


def outline_problem(poly):
    """A text naming what is wrong with an outline, or None."""
    n = len(poly)
    for i in range(n):
        a, b, c = poly[i], poly[(i + 1) % n], poly[(i + 2) % n]
        if length(sub(a, b)) < EPS:
            return "has a repeated point"
        if _orient(a, b, c) == 0:
            return "has three consecutive points on one line"
    for i in range(n):
        for j in range(i + 1, n):
            if j == i + 1 or (i == 0 and j == n - 1):
                continue
            if segments_touch(poly[i], poly[(i + 1) % n], poly[j], poly[(j + 1) % n]):
                return "crosses itself"
    return None


def interior_point(poly):
    tris = triangulate(poly)
    a, b, c = max(tris, key=lambda t: abs(cross(sub(t[1], t[0]), sub(t[2], t[0]))))
    return ((a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3)


def polygons_overlap(p, q):
    """True when the interiors of two simple polygons share area."""
    for i in range(len(p)):
        for j in range(len(q)):
            if segments_cross(p[i], p[(i + 1) % len(p)], q[j], q[(j + 1) % len(q)]):
                return True
    return inside(interior_point(p), q) or inside(interior_point(q), p)


def polygon_within(p, q):
    """True when polygon p lies inside polygon q (touching the boundary is fine)."""
    for i in range(len(p)):
        for j in range(len(q)):
            if segments_cross(p[i], p[(i + 1) % len(p)], q[j], q[(j + 1) % len(q)]):
                return False
    if any(inside(v, p) for v in q):  # a corner of q pokes into p
        return False
    probes = list(p) + [mul(add(p[i], p[(i + 1) % len(p)]), 0.5) for i in range(len(p))]
    return all(inside(v, q) or on_boundary(v, q) for v in probes) and inside(interior_point(p), q)


def _in_triangle(p, a, b, c):
    # Inclusive: a vertex on the boundary of a candidate ear blocks it as well.
    return _orient(a, b, p) >= 0 and _orient(b, c, p) >= 0 and _orient(c, a, p) >= 0


def _bridge(outer, hole):
    """Merge a hole into the outer ring through a mutually visible vertex pair."""
    j = max(range(len(hole)), key=lambda k: hole[k][0])
    h = hole[j]
    rings = (outer, hole)
    for i in sorted(range(len(outer)), key=lambda k: length(sub(outer[k], h))):
        o = outer[i]
        blocked = False
        for ring in rings:
            for k in range(len(ring)):
                a, b = ring[k], ring[(k + 1) % len(ring)]
                if a in (o, h) or b in (o, h):
                    continue
                if segments_touch(o, h, a, b):
                    blocked = True
                    break
            if blocked:
                break
        if not blocked:
            return outer[:i + 1] + hole[j:] + hole[:j + 1] + outer[i:]
    raise ValueError("hole cannot be connected to its outline")


def triangulate(poly, holes=()):
    """Ear clipping. Returns counter-clockwise triangles as point triples."""
    ring = list(poly) if area2(poly) > 0 else list(reversed(poly))
    for hole in holes:
        hole = list(hole) if area2(hole) < 0 else list(reversed(hole))
        ring = _bridge(ring, hole)
    tris = []
    guard = 0
    while len(ring) > 3:
        n = len(ring)
        for i in range(n):
            a, b, c = ring[i - 1], ring[i], ring[(i + 1) % n]
            if _orient(a, b, c) <= 0:
                continue
            if any(_in_triangle(p, a, b, c) for p in ring if p not in (a, b, c)):
                continue
            tris.append((a, b, c))
            del ring[i]
            break
        else:
            guard += 1
            if guard > 1:
                raise ValueError("outline cannot be triangulated")
            # A bridge leaves collinear runs; drop one and try again.
            for i in range(n):
                if _orient(ring[i - 1], ring[i], ring[(i + 1) % n]) == 0:
                    del ring[i]
                    break
            continue
        guard = 0
    if len(ring) == 3 and _orient(*ring) > 0:
        tris.append(tuple(ring))
    return tris
