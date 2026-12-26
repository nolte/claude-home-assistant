"""A minimal glTF 2.0 binary writer: flat-coloured, flat-shaded meshes in a node tree."""

import json
import math
import struct

# name: (red, green, blue, alpha, roughness) — base colours in linear space
PALETTE = {
    "wall": (0.87, 0.85, 0.80, 1, 0.9), "garden_wall": (0.62, 0.60, 0.57, 1, 0.9),
    "fence": (0.45, 0.31, 0.20, 1, 0.8), "hedge": (0.13, 0.33, 0.12, 1, 1.0),
    "floor": (0.62, 0.47, 0.32, 1, 0.7), "lawn": (0.27, 0.52, 0.20, 1, 1.0),
    "soil": (0.24, 0.16, 0.10, 1, 1.0), "mulch": (0.36, 0.24, 0.15, 1, 1.0),
    "paving": (0.58, 0.58, 0.56, 1, 0.9), "gravel": (0.66, 0.63, 0.58, 1, 1.0),
    "deck": (0.50, 0.36, 0.24, 1, 0.8), "water": (0.16, 0.38, 0.55, 1, 0.2),
    "ceiling": (0.93, 0.93, 0.92, 1, 0.9), "door": (0.48, 0.34, 0.22, 1, 0.6),
    "glass": (0.70, 0.85, 0.92, 0.35, 0.1), "cover": (0.80, 0.80, 0.78, 1, 0.8),
    "stair": (0.55, 0.45, 0.35, 1, 0.8), "furniture": (0.55, 0.57, 0.60, 1, 0.8),
    "bed": (0.42, 0.33, 0.27, 1, 0.9), "tent": (0.12, 0.12, 0.13, 1, 0.9),
    "foliage": (0.16, 0.45, 0.17, 1, 1.0), "trunk": (0.33, 0.23, 0.15, 1, 1.0),
}


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


class Mesh:
    """Collects triangles per material, with one normal per face."""

    def __init__(self):
        self.parts = {}

    def face(self, pts, hint, material):
        """A planar convex polygon, wound so that its normal points along hint."""
        nx = ny = nz = 0.0
        for i, p in enumerate(pts):  # Newell's method, robust for degenerate corners
            q = pts[(i + 1) % len(pts)]
            nx += (p[1] - q[1]) * (p[2] + q[2])
            ny += (p[2] - q[2]) * (p[0] + q[0])
            nz += (p[0] - q[0]) * (p[1] + q[1])
        size = math.sqrt(nx * nx + ny * ny + nz * nz)
        if size < 1e-10:
            return
        n = (nx / size, ny / size, nz / size)
        if n[0] * hint[0] + n[1] * hint[1] + n[2] * hint[2] < 0:
            pts, n = list(reversed(pts)), (-n[0], -n[1], -n[2])
        positions, normals, indices = self.parts.setdefault(material, ([], [], []))
        base = len(positions)
        positions.extend(pts)
        normals.extend([n] * len(pts))
        for i in range(1, len(pts) - 1):
            a, b, c = pts[0], pts[i], pts[i + 1]
            area = _cross((b[0] - a[0], b[1] - a[1], b[2] - a[2]), (c[0] - a[0], c[1] - a[1], c[2] - a[2]))
            if area[0] ** 2 + area[1] ** 2 + area[2] ** 2 > 1e-16:
                indices.extend((base, base + i, base + i + 1))

    def box(self, x0, x1, y0, y1, z0, z1, material):
        if x1 - x0 < 1e-6 or y1 - y0 < 1e-6 or z1 - z0 < 1e-6:
            return
        c = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
        for idx, hint in (((0, 1, 3, 2), (-1, 0, 0)), ((4, 5, 7, 6), (1, 0, 0)),
                          ((0, 1, 5, 4), (0, -1, 0)), ((2, 3, 7, 6), (0, 1, 0)),
                          ((0, 2, 6, 4), (0, 0, -1)), ((1, 3, 7, 5), (0, 0, 1))):
            self.face([c[i] for i in idx], hint, material)

    def frustum(self, cx, cz, y0, y1, r0, r1, material, sides=6):
        ring = lambda r, y: [(cx + r * math.cos(2 * math.pi * i / sides), y,  # noqa: E731
                              cz + r * math.sin(2 * math.pi * i / sides)) for i in range(sides)]
        lo, hi = ring(r0, y0), ring(r1, y1)
        for i in range(sides):
            j = (i + 1) % sides
            mid = 2 * math.pi * (i + 0.5) / sides
            self.face([lo[i], lo[j], hi[j], hi[i]], (math.cos(mid), 0.2 * (r0 - r1), math.sin(mid)),
                      material)
        if r0 > 1e-6:
            self.face(lo, (0, -1, 0), material)
        if r1 > 1e-6:
            self.face(hi, (0, 1, 0), material)

    def ball(self, cx, cz, y0, y1, r, material):
        mid = (y0 + y1) / 2
        self.frustum(cx, cz, y0, mid, r * 0.45, r, material)
        self.frustum(cx, cz, mid, y1, r, r * 0.45, material)

    def flat(self, triangles, y, up, material):
        """Plan triangles (x, z) at height y, facing up or down."""
        for tri in triangles:
            self.face([(p[0], y, p[1]) for p in tri], (0, 1 if up else -1, 0), material)

    def triangles(self):
        return sum(len(part[2]) // 3 for part in self.parts.values())


def _f32(value):
    return struct.unpack("<f", struct.pack("<f", value))[0]


class Glb:
    def __init__(self):
        self.nodes, self.meshes, self.materials = [], [], []
        self.accessors, self.views, self.bin = [], [], bytearray()
        self._material_index, self.mesh_triangles = {}, []

    def _material(self, name):
        if name not in self._material_index:
            r, g, b, a, rough = PALETTE[name]
            material = {"name": "mat_" + name, "pbrMetallicRoughness": {
                "baseColorFactor": [r, g, b, a], "metallicFactor": 0, "roughnessFactor": rough}}
            if a < 1:
                material["alphaMode"] = "BLEND"
            self._material_index[name] = len(self.materials)
            self.materials.append(material)
        return self._material_index[name]

    def _accessor(self, data, fmt, kind, target, bounds=None):
        while len(self.bin) % 4:
            self.bin.append(0)
        offset = len(self.bin)
        self.bin.extend(data)
        self.views.append({"buffer": 0, "byteOffset": offset, "byteLength": len(data),
                           "target": target})
        size = {"SCALAR": 1, "VEC3": 3}[kind]
        accessor = {"bufferView": len(self.views) - 1, "componentType": fmt, "type": kind,
                    "count": len(data) // (struct.calcsize({5126: "f", 5123: "H", 5125: "I"}[fmt]) * size)}
        if bounds:
            accessor["min"], accessor["max"] = bounds
        self.accessors.append(accessor)
        return len(self.accessors) - 1

    def add_mesh(self, name, mesh):
        """Returns the mesh index, or None when the mesh holds no triangle."""
        primitives = []
        for material, (positions, normals, indices) in mesh.parts.items():
            if not indices:
                continue
            flat = [_f32(round(v, 4)) for p in positions for v in p]
            bounds = ([min(flat[i::3]) for i in range(3)], [max(flat[i::3]) for i in range(3)])
            pos = self._accessor(struct.pack(f"<{len(flat)}f", *flat), 5126, "VEC3", 34962, bounds)
            nflat = [round(v, 4) for n in normals for v in n]
            nor = self._accessor(struct.pack(f"<{len(nflat)}f", *nflat), 5126, "VEC3", 34962)
            wide = len(positions) > 65535
            idx = self._accessor(struct.pack(f"<{len(indices)}{'I' if wide else 'H'}", *indices),
                                 5125 if wide else 5123, "SCALAR", 34963)
            primitives.append({"attributes": {"POSITION": pos, "NORMAL": nor}, "indices": idx,
                               "material": self._material(material)})
        if not primitives:
            return None
        self.meshes.append({"name": name, "primitives": primitives})
        self.mesh_triangles.append(mesh.triangles())
        return len(self.meshes) - 1

    def add_node(self, name, parent=None, extras=None, translation=None, rotation_deg=0, mesh=None):
        node = {"name": name}
        if translation and any(abs(v) > 1e-9 for v in translation):
            node["translation"] = [round(v, 4) for v in translation]
        if abs(rotation_deg % 360) > 1e-9:
            half = math.radians(rotation_deg) / 2
            node["rotation"] = [0, round(math.sin(half), 7), 0, round(math.cos(half), 7)]
        if mesh is not None:
            node["mesh"] = mesh
        if extras is not None:
            node["extras"] = {"ha": extras}
        self.nodes.append(node)
        if parent is not None:
            self.nodes[parent].setdefault("children", []).append(len(self.nodes) - 1)
        return len(self.nodes) - 1

    def stats(self):
        used = [n["mesh"] for n in self.nodes if "mesh" in n]
        return {
            "triangles": sum(self.mesh_triangles[m] for m in used),
            "texture_memory_mb": 0,
            "draw_calls": sum(len(self.meshes[m]["primitives"]) for m in used),
            "materials": len(self.materials),
            "nodes": len(self.nodes),
        }

    def to_bytes(self, asset_extras, generator):
        doc = {
            "asset": {"version": "2.0", "generator": generator, "extras": {"ha_home": asset_extras}},
            "scene": 0, "scenes": [{"nodes": [0]}], "nodes": self.nodes,
        }
        if self.meshes:
            while len(self.bin) % 4:
                self.bin.append(0)
            doc.update(meshes=self.meshes, materials=self.materials, accessors=self.accessors,
                       bufferViews=self.views, buffers=[{"byteLength": len(self.bin)}])
        text = json.dumps(doc, separators=(",", ":"), ensure_ascii=True).encode("ascii")
        text += b" " * (-len(text) % 4)
        chunks = struct.pack("<II", len(text), 0x4E4F534A) + text
        if self.meshes:
            chunks += struct.pack("<II", len(self.bin), 0x004E4942) + bytes(self.bin)
        return struct.pack("<III", 0x46546C67, 2, 12 + len(chunks)) + chunks
