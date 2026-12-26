"""Turns a resolved description into a .glb that follows spec/ha/lovelace-3d-home-model."""

import math

from . import VERSION
from . import geometry as g
from .glb import Glb, Mesh

LEAF = 0.04    # thickness of a door leaf
PANE = 0.02    # thickness of a window pane and of a cover
STEP = 0.18    # target rise of one stair step

# Furniture as boxes in a unit frame: x and z in [-0.5, 0.5], y in [0, 1], back at z = -0.5.
_FULL = [(-.5, .5, 0, 1, -.5, .5, "furniture")]
SHAPES = {
    "sofa": [(-.5, .5, 0, .45, -.5, .5), (-.5, .5, .45, 1, -.5, -.25),
             (-.5, -.38, .45, .7, -.25, .5), (.38, .5, .45, .7, -.25, .5)],
    "table": [(-.5, .5, .92, 1, -.5, .5), (-.5, -.42, 0, .92, -.5, -.42), (.42, .5, 0, .92, -.5, -.42),
              (-.5, -.42, 0, .92, .42, .5), (.42, .5, 0, .92, .42, .5)],
    "chair": [(-.5, .5, 0, .5, -.5, .5), (-.5, .5, .5, 1, -.5, -.4)],
    "bedstead": [(-.5, .5, 0, .6, -.5, .5), (-.5, .5, .6, 1, -.5, -.45)],
    "desk": [(-.5, .5, .94, 1, -.5, .5), (-.5, -.46, 0, .94, -.5, .5), (.46, .5, 0, .94, -.5, .5)],
    "shower": [(-.5, .5, 0, .05, -.5, .5), (-.5, .5, .05, 1, .46, .5, "glass")],
    "toilet": [(-.35, .35, 0, .5, -.1, .5), (-.5, .5, 0, 1, -.5, -.1)],
    "basin": [(-.15, .15, 0, .8, -.3, 0), (-.5, .5, .8, 1, -.5, .5)],
    "shed": [(-.5, .5, 0, .8, -.5, .5), (-.5, .5, .8, 1, -.3, .3)],
    "wardrobe": _FULL, "shelf": _FULL, "counter": _FULL, "appliance": _FULL, "bathtub": _FULL,
    "box": _FULL,
}


def _plant(mesh, form, h, s, cx, cz):
    r, leaf, trunk = s / 2, "foliage", "trunk"
    if form == "foliage":
        mesh.frustum(cx, cz, 0, h * .3, r * .08, r * .08, trunk)
        mesh.frustum(cx, cz, h * .2, h * .6, r * .3, r, leaf)
        mesh.frustum(cx, cz, h * .6, h, r, r * .15, leaf)
    elif form == "grass":
        mesh.frustum(cx, cz, 0, h * .6, r * .5, r, leaf)
        mesh.frustum(cx, cz, h * .6, h, r, 0, leaf)
    elif form == "shrub":
        mesh.frustum(cx, cz, 0, h * .15, r * .2, r * .2, trunk)
        mesh.ball(cx, cz, h * .1, h, r, leaf)
    elif form == "tree":
        mesh.frustum(cx, cz, 0, h * .45, r * .14, r * .1, trunk)
        mesh.ball(cx, cz, h * .35, h, r, leaf)
    elif form == "conifer":
        mesh.frustum(cx, cz, 0, h * .15, r * .1, r * .1, trunk)
        mesh.frustum(cx, cz, h * .12, h, r, 0, leaf)
    elif form == "climber":
        mesh.frustum(cx, cz, 0, h, r * .5, r * .35, leaf)
    elif form == "succulent":
        mesh.ball(cx, cz, 0, h, r, leaf)
    elif form == "palm":
        mesh.frustum(cx, cz, 0, h * .85, r * .08, r * .06, trunk)
        mesh.frustum(cx, cz, h * .8, h * .9, r, r * .3, leaf)
        mesh.frustum(cx, cz, h * .9, h, r * .3, 0, leaf)
    else:  # crop
        mesh.frustum(cx, cz, 0, h * .5, r * .08, r * .08, leaf)
        mesh.ball(cx, cz, h * .3, h, r, leaf)


def _bed(mesh, kind, w, h, d):
    if kind == "ground_bed" or h < 1e-6:
        mesh.box(-w / 2, w / 2, 0, max(h, 0.02), -d / 2, d / 2, "soil")
    elif kind == "pot":
        r = min(w, d) / 2
        mesh.frustum(0, 0, 0, h, r * .7, r, "bed", sides=8)
        mesh.frustum(0, 0, h, h + 0.005, r * .9, r * .9, "soil", sides=8)
    elif kind == "tent":
        mesh.box(-w / 2, w / 2, 0, h, -d / 2, d / 2, "tent")
    else:
        mesh.box(-w / 2, w / 2, 0, h, -d / 2, d / 2, "bed")
        mesh.box(-w / 2 + .03, w / 2 - .03, h, h + 0.005, -d / 2 + .03, d / 2 - .03, "soil")


def _with(extras, source, *names):
    for name in names:
        if name in source:
            extras[name] = source[name]
    return extras


def _stair_rect(stair):
    w, run = stair["size"]
    corners = [(-w / 2, 0), (w / 2, 0), (w / 2, -run), (-w / 2, -run)]
    return [g.add(tuple(stair["at"]), g.rotate(c, stair.get("rotation_deg", 0))) for c in corners]


def _inset(rect, by=0.003):
    """A stair usually stands against a wall; a hole that touches the outline cannot be cut,
    so the opening is drawn in by a few millimetres."""
    centre = g.centroid(rect)
    return [g.add(p, g.mul(g.unit(g.sub(centre, p)), by)) for p in rect]


def build(model):
    """Returns (Glb, asset_extras, warnings) for a valid model."""
    glb, warnings = Glb(), []
    doc = model.doc
    root = glb.add_node("home" if model.kind == "dwelling" else "garden")
    node_of = {}  # (collection, key) -> node index

    def mesh_node(name, mesh, parent, extras, translation=None, rotation_deg=0):
        return glb.add_node(name, parent, extras, translation, rotation_deg,
                            glb.add_mesh(name + "_mesh", mesh))

    floor_node = {}
    for key, f in model.floors.items():
        extras = _with({"role": "floor", "level": f["level"], "height": f["top"]}, f, "floor_id")
        floor_node[key] = glb.add_node("floor_" + key, root, extras, (0, f["elevation"], 0))

    stairs = list(model.items["stairs"].values())
    for key, r in model.rooms.items():
        node = glb.add_node("room_" + key, floor_node[r["floor"]],
                            _with({"role": "room", "label": r["name"]}, r, "area_id"))
        node_of["rooms", key] = node
        holes_up = [_stair_rect(s) for s in stairs if s["to"] == r["floor"]]
        holes_down = [_stair_rect(s) for s in stairs if s["from"] == r["floor"]]
        for name, holes, y, up, material, extras in (
                ("slab_", holes_up, r["elevation"], True, r["surface"],
                 {"role": "slab", "surface": r["surface"]}),
                ("ceiling_", holes_down, r["height"], False, "ceiling", {"role": "ceiling"})):
            if name == "ceiling_" and not r["ceiling"]:
                continue
            inner = [_inset(h) for h in holes if g.polygon_within(h, r["outline"])]
            try:
                tris = g.triangulate(r["outline"], inner)
            except ValueError:
                tris = g.triangulate(r["outline"])
                warnings.append(f"room '{key}': the stair opening could not be cut")
            mesh = Mesh()
            mesh.flat(tris, y, up, material)
            mesh_node(name + key, mesh, node, extras)
    for s in stairs:
        rect = _stair_rect(s)
        if not any(r["floor"] == s["to"] and g.polygon_within(rect, r["outline"])
                   for r in model.rooms.values()):
            warnings.append(f"stair '{s['key']}': no room of the upper floor contains it, "
                            "so no opening was cut")

    for key, w in model.walls.items():
        height, mesh = w["height"], Mesh()
        material = w["look"] if w["look"] != "wall" else (
            "garden_wall" if model.kind == "garden" else "wall")
        cur = w["x0"]
        for o in sorted(w["openings"], key=lambda item: item["x"]):
            a, b = o["x"] - o["width"] / 2, o["x"] + o["width"] / 2
            mesh.box(cur, a, 0, height, w["z0"], w["z1"], material)
            mesh.box(a, b, 0, o["sill"], w["z0"], w["z1"], material)
            mesh.box(a, b, o["sill"] + o["height"], height, w["z0"], w["z1"], material)
            cur = b
        mesh.box(cur, w["x1"], 0, height, w["z0"], w["z1"], material)
        angle = math.degrees(math.atan2(-w["dir"][1], w["dir"][0]))
        node = mesh_node("wall_" + key, mesh, floor_node[w["floor"]],
                         {"role": "wall", "exterior": w["exterior"]},
                         (w["origin"][0], 0, w["origin"][1]), angle)
        node_of["walls", key] = node
        mid = (w["z0"] + w["z1"]) / 2
        for o in w["openings"]:
            width, height_o, kind = o["width"], o["height"], o["type"]
            a = o["x"] - width / 2
            face = (w["z0"] - 0.03) if o["side"] < 0 else (w["z1"] + 0.03)
            if kind != "passage":
                window = kind == "window"
                thick = PANE if window else LEAF
                material_o = "glass" if window else ("fence" if kind == "gate" else "door")
                high = (o["side"] < 0) == (o["hinge"] == "left")  # hinge at the high-x jamb
                leaf, extras = Mesh(), {"role": "window" if window else "door"}
                if o["operation"] == "hinged":
                    direction = -1 if high else 1
                    leaf.box(min(0, direction * width), max(0, direction * width), 0, height_o,
                             -thick / 2, thick / 2, material_o)
                    pos = (a + width if high else a, o["sill"], mid)
                    extras["motion"] = {"type": "hinge", "axis": "y", "rest": "closed",
                                        "range": (1 if o["side"] < 0 else -1) * direction * 90}
                else:
                    leaf.box(0, width, 0, height_o, -thick / 2, thick / 2, material_o)
                    sliding = o["operation"] == "sliding"
                    pos = (a, o["sill"], face if sliding else mid)
                    if sliding:
                        extras["motion"] = {"type": "slide", "axis": "x", "rest": "closed",
                                            "range": round(width if high else -width, 3)}
                _with(extras, o, "entity_id")
                node_of["openings", o["key"]] = mesh_node(
                    ("window_" if window else "door_") + o["key"], leaf, node, extras, pos)
            if "cover" in o:
                cover = o["cover"]
                side = o["outside"] if cover.get("side", "outside") == "outside" else -o["outside"]
                z = (w["z0"] - 0.02) if side < 0 else (w["z1"] + 0.02)
                blind = Mesh()
                blind.box(0, width, -height_o, 0, -PANE / 2, PANE / 2, "cover")
                extras = {"role": "cover", "motion": {
                    "type": "roll", "axis": "y", "range": round(-height_o, 3), "rest": "open"}}
                mesh_node("cover_" + o["key"], blind, node, _with(extras, cover, "entity_id"),
                          (a, o["sill"] + height_o, z))

    for key, s in model.items["stairs"].items():
        rise = model.floors[s["to"]]["elevation"] - model.floors[s["from"]]["elevation"]
        w, run = s["size"]
        steps, mesh = max(1, round(rise / STEP)), Mesh()
        for i in range(steps):
            mesh.box(-w / 2, w / 2, 0, rise * (i + 1) / steps,
                     -run * (i + 1) / steps, -run * i / steps, "stair")
        mesh_node("stair_" + key, mesh, floor_node[s["from"]], {"role": "stair"},
                  (s["at"][0], 0, s["at"][1]), s.get("rotation_deg", 0))

    for key, f in model.items["furniture"].items():
        w, h, d = f["size"]
        mesh = Mesh()
        for x0, x1, y0, y1, z0, z1, *material in SHAPES[f["type"]]:
            mesh.box(x0 * w, x1 * w, y0 * h, y1 * h, z0 * d, z1 * d,
                     material[0] if material else "furniture")
        room = model.rooms[f["room"]]
        node_of["furniture", key] = mesh_node(
            "furn_" + key, mesh, node_of["rooms", f["room"]], {"role": "furn"},
            (f["at"][0], room["elevation"], f["at"][1]), f.get("rotation_deg", 0))

    for key, b in model.items["beds"].items():
        mesh = Mesh()
        _bed(mesh, b["bed_type"], *b["size"])
        room = model.rooms[b["room"]]
        node_of["beds", key] = mesh_node(
            "bed_" + key, mesh, node_of["rooms", b["room"]],
            _with({"role": "bed", "bed_type": b["bed_type"]}, b, "label", "entity_id"),
            (b["at"][0], room["elevation"] + b.get("base", 0), b["at"][1]),
            b.get("rotation_deg", 0))

    shared = {}  # plants of equal form and size share one mesh
    for key, p in model.items["plants"].items():
        count, spacing = p.get("count", 1), p.get("spacing", p["spread"])
        signature = (p["form"], p["height"], p["spread"], count, spacing)
        if signature not in shared:
            mesh = Mesh()
            for n in range(count):
                _plant(mesh, p["form"], p["height"], p["spread"], (n - (count - 1) / 2) * spacing, 0)
            shared[signature] = glb.add_mesh(f"plant_{key}_mesh", mesh)
        if "bed" in p:
            bed = model.items["beds"][p["bed"]]
            parent, y = node_of["beds", p["bed"]], max(bed["size"][1], 0.02)
        else:
            parent, y = node_of["rooms", p["room"]], model.rooms[p["room"]]["elevation"]
        extras = _with({"role": "plant", "form": p["form"], "height": p["height"],
                        "spread": p["spread"]}, p, "label", "species", "entity_id")
        node_of["plants", key] = glb.add_node(
            "plant_" + key, parent, extras, (p["at"][0], y, p["at"][1]),
            p.get("rotation_deg", 0), shared[signature])

    for key, a in model.items["anchors"].items():
        coll, ref = a["parent"]["collection"], a["parent"]["key"]
        if coll == "walls":
            ref = model.replaced.get(ref, ref)
        x, y, z = a["at"]
        if coll == "rooms":
            y += model.rooms[ref]["elevation"]
        glb.add_node("anchor_" + key, node_of[coll, ref],
                     _with({"role": "anchor"}, a, "suggest", "entity_id"), (x, y, z))

    asset = {"schema_version": 1, "kind": model.kind, "conformance": model.conformance(),
             "origin": doc["origin"]}
    _with(asset, doc, "north_offset_deg")
    if "dwelling" in doc:
        asset["dwelling"] = {"position": doc["dwelling"]["position"],
                             "rotation_deg": doc["dwelling"]["rotation_deg"]}
    return glb, asset, warnings


def generate(model):
    """Returns (bytes, stats, warnings). The same model always yields the same bytes."""
    glb, asset, warnings = build(model)
    data = glb.to_bytes(asset, f"claude-home-assistant home3d {VERSION}")
    stats = dict(glb.stats(), file_size_mb=round(len(data) / 1e6, 3),
                 conformance=asset["conformance"])
    return data, stats, warnings
