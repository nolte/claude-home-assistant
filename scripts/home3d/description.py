"""The description format of spec/ha/lovelace-3d-home-description.

One table (FORMAT) is the source for both the validator and the JSON Schema.
`Model` resolves a valid document: defaults, derived walls, located openings.
"""

import json
import re

from . import geometry as g

SCHEMA_VERSION = 1
KEY_RE = re.compile(r"^[a-z][a-z0-9_]*$")
RESERVED_END_RE = re.compile(r"(_mesh|_[0-9]+)$")
DERIVED_WALL_RE = re.compile(r"^.+_e[0-9]+[a-z]$")

SURFACES = ("floor", "lawn", "soil", "mulch", "paving", "gravel", "deck", "water")
FORMS = ("foliage", "grass", "shrub", "tree", "conifer", "climber", "succulent", "palm", "crop")
BED_TYPES = ("pot", "planter", "raised_bed", "ground_bed", "tent")
FURNITURE = ("sofa", "table", "chair", "bedstead", "wardrobe", "shelf", "counter", "appliance",
             "desk", "bathtub", "shower", "toilet", "basin", "shed", "box")
STEPS = {
    "dwelling": ("scope", "reference", "floors", "rooms", "heights", "openings", "stairs",
                 "furniture", "plants", "anchors", "bindings"),
    "garden": ("scope", "plot", "dwelling", "zones", "boundaries", "plants", "anchors",
               "outbuildings", "bindings"),
}
DEFAULTS = {
    "storey_height": 2.5, "interior_wall": 0.12, "exterior_wall": 0.3, "max_wall_thickness": 0.6,
    "door_width": 0.9, "door_height": 2.0,
    "window_width": 1.2, "window_height": 1.2, "window_sill": 0.9,
    "gate_width": 1.0,
    "fence_height": 1.2, "fence_thickness": 0.05,
    "hedge_height": 1.8, "hedge_thickness": 0.6,
    "garden_wall_height": 1.0, "garden_wall_thickness": 0.24,
}

# Field types: key, str, int, count (integer >= 1), num, pos (> 0), nonneg (>= 0), bool,
# pt2, pt3, size2, size3, outline, ("enum", ...), ("obj", name), ("list", collection).
R, O = True, False  # required / optional
FORMAT = {
    "top": {
        "schema_version": ("int", R), "kind": (("enum", "dwelling", "garden"), R),
        "name": ("str", R), "origin": ("str", R), "north_offset_deg": ("num", O),
        "defaults": (("obj", "defaults"), O),
        "floors": (("list", "floors"), R), "rooms": (("list", "rooms"), R),
        "walls": (("list", "walls"), O), "openings": (("list", "openings"), O),
        "stairs": (("list", "stairs"), O), "furniture": (("list", "furniture"), O),
        "beds": (("list", "beds"), O), "plants": (("list", "plants"), O),
        "anchors": (("list", "anchors"), O),
        "dwelling": (("obj", "dwelling"), O),
        "assumed": (("obj", "assumed"), R), "progress": (("obj", "progress"), O),
        "note": ("str", O),
    },
    "floors": {
        "key": ("key", R), "name": ("str", R), "level": ("int", R), "elevation": ("num", R),
        "height": ("pos", O), "floor_id": ("str", O),
    },
    "rooms": {
        "key": ("key", R), "name": ("str", R), "floor": ("key", R), "outline": ("outline", R),
        "height": ("pos", O), "surface": (("enum",) + SURFACES, O), "ceiling": ("bool", O),
        "elevation": ("num", O), "area_id": ("str", O),
    },
    "walls": {
        "key": ("key", R), "floor": ("key", R), "from": ("pt2", R), "to": ("pt2", R),
        "thickness": ("pos", O), "height": ("pos", O),
        "look": (("enum", "wall", "fence", "hedge"), O), "exterior": ("bool", O),
        "replaces": ("str", O),
    },
    "openings": {
        "key": ("key", R), "type": (("enum", "door", "window", "gate", "passage"), R),
        "room": ("key", O), "edge": ("index", O), "wall": ("str", O), "offset": ("nonneg", R),
        "width": ("pos", O), "height": ("pos", O), "sill": ("nonneg", O),
        "operation": (("enum", "hinged", "sliding", "fixed"), O),
        "opens_into": ("str", O), "hinge": (("enum", "left", "right"), O),
        "cover": (("obj", "cover"), O), "entity_id": ("str", O),
    },
    "stairs": {
        "key": ("key", R), "from": ("key", R), "to": ("key", R), "at": ("pt2", R),
        "size": ("size2", R), "rotation_deg": ("num", O),
    },
    "furniture": {
        "key": ("key", R), "room": ("key", R), "type": (("enum",) + FURNITURE, R),
        "at": ("pt2", R), "size": ("size3", R), "rotation_deg": ("num", O), "label": ("str", O),
    },
    "beds": {
        "key": ("key", R), "room": ("key", R), "bed_type": (("enum",) + BED_TYPES, R),
        "at": ("pt2", R), "size": ("size3", R), "base": ("nonneg", O),
        "rotation_deg": ("num", O), "label": ("str", O), "entity_id": ("str", O),
    },
    "plants": {
        "key": ("key", R), "room": ("key", O), "bed": ("key", O),
        "form": (("enum",) + FORMS, R), "height": ("pos", R), "spread": ("pos", R),
        "at": ("pt2", R), "count": ("count", O), "spacing": ("pos", O),
        "rotation_deg": ("num", O), "label": ("str", O), "species": ("str", O),
        "entity_id": ("str", O),
    },
    "anchors": {
        "key": ("key", R), "parent": (("obj", "parent"), R), "at": ("pt3", R),
        "suggest": ("str", O), "entity_id": ("str", O),
    },
    "cover": {"side": (("enum", "inside", "outside"), O), "entity_id": ("str", O)},
    "parent": {
        "collection": (("enum", "rooms", "walls", "openings", "furniture", "beds", "plants"), R),
        "key": ("str", R),
    },
    "dwelling": {"position": ("pt3", R), "rotation_deg": ("num", R), "footprint": ("outline", O)},
    "defaults": {name: ("pos", O) for name in DEFAULTS},
    "progress": {
        "language": ("str", O), "steps": ("steps", O), "plans_confirmed": ("keys", O),
    },
}
COLLECTIONS = ("floors", "rooms", "walls", "openings", "stairs", "furniture", "beds", "plants",
               "anchors")
NOTE_ALLOWED = COLLECTIONS  # every element may carry a note


def _is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _mm(v):
    return _is_num(v) and abs(v * 1000 - round(v * 1000)) < 1e-6


def _nums(v, n):
    return isinstance(v, list) and len(v) == n and all(_mm(x) for x in v)


def _type_ok(kind, v):
    if isinstance(kind, tuple):
        if kind[0] == "enum":
            return v in kind[1:]
        return isinstance(v, list) if kind[0] == "list" else isinstance(v, dict)
    return {
        "key": lambda: isinstance(v, str) and bool(KEY_RE.match(v)),
        "str": lambda: isinstance(v, str),
        "int": lambda: isinstance(v, int) and not isinstance(v, bool),
        "index": lambda: isinstance(v, int) and not isinstance(v, bool) and v >= 0,
        "count": lambda: isinstance(v, int) and not isinstance(v, bool) and v >= 1,
        "num": lambda: _mm(v),
        "pos": lambda: _mm(v) and v > 0,
        "nonneg": lambda: _mm(v) and v >= 0,
        "bool": lambda: isinstance(v, bool),
        "pt2": lambda: _nums(v, 2),
        "pt3": lambda: _nums(v, 3),
        "size2": lambda: _nums(v, 2) and all(x > 0 for x in v),
        "size3": lambda: _nums(v, 3) and v[0] > 0 and v[1] >= 0 and v[2] > 0,
        "outline": lambda: isinstance(v, list) and len(v) >= 3 and all(_nums(p, 2) for p in v),
        "steps": lambda: isinstance(v, dict),
        "keys": lambda: isinstance(v, list) and all(isinstance(x, str) for x in v),
    }[kind]()


def _type_text(kind):
    if isinstance(kind, tuple):
        return "one of " + ", ".join(kind[1:]) if kind[0] == "enum" else (
            "an array" if kind[0] == "list" else "an object")
    return {
        "key": "a key matching ^[a-z][a-z0-9_]*$", "str": "a string", "int": "an integer",
        "index": "an integer >= 0", "count": "an integer >= 1",
        "num": "a number with at most three decimals",
        "pos": "a number > 0 with at most three decimals",
        "nonneg": "a number >= 0 with at most three decimals", "bool": "true or false",
        "pt2": "[x, z]", "pt3": "[x, y, z]", "size2": "two numbers > 0",
        "size3": "[width, height, depth]", "outline": "at least three [x, z] points",
        "steps": "an object", "keys": "an array of keys",
    }[kind]


class Problem(Exception):
    pass


def structure_errors(doc):
    """Schema-level errors as (collection, key, field, message)."""
    errors = []

    def check(obj, table, coll, key, allow_note):
        for name, value in obj.items():
            if name == "note" and allow_note:
                if not isinstance(value, str):
                    errors.append((coll, key, name, "must be a string"))
                continue
            if name not in FORMAT[table]:
                errors.append((coll, key, name, "unknown key"))
                continue
            kind = FORMAT[table][name][0]
            if not _type_ok(kind, value):
                errors.append((coll, key, name, "must be " + _type_text(kind)))
            elif isinstance(kind, tuple) and kind[0] == "obj" and kind[1] != "assumed":
                check(value, kind[1], coll, key, False)
        for name, (_, required) in FORMAT[table].items():
            if required and name not in obj:
                errors.append((coll, key, name, "is required"))

    if not isinstance(doc, dict):
        return [("top", "", "", "the document must be a JSON object")]
    check(doc, "top", "top", "", True)
    for coll in COLLECTIONS:
        items = doc.get(coll, [])
        if not isinstance(items, list):
            continue
        seen = set()
        for i, item in enumerate(items):
            if not isinstance(item, dict):
                errors.append((coll, f"#{i}", "", "must be an object"))
                continue
            key = item.get("key") if isinstance(item.get("key"), str) else f"#{i}"
            check(item, coll, coll, key, True)
            if isinstance(item.get("key"), str) and KEY_RE.match(item["key"]):
                if RESERVED_END_RE.search(item["key"]):
                    errors.append((coll, key, "key", "must not end in _mesh or _<digits>"))
                if item["key"] in seen:
                    errors.append((coll, key, "key", "is used twice in this collection"))
                seen.add(item["key"])
    version = doc.get("schema_version")
    if isinstance(version, int) and not isinstance(version, bool) and version != SCHEMA_VERSION:
        errors.append(("top", "", "schema_version", f"unknown version, expected {SCHEMA_VERSION}"))
    return errors


class Model:
    """A resolved description. `errors` is empty when the document is valid."""

    def __init__(self, doc):
        self.doc = doc
        self.errors = structure_errors(doc)
        self.warnings = []
        if self.errors:
            return
        self.kind = doc["kind"]
        self.defaults = dict(DEFAULTS, **doc.get("defaults", {}))
        self.items = {c: {e["key"]: e for e in doc.get(c, [])} for c in COLLECTIONS}
        try:
            self._floors_and_rooms()
            self._walls()
            self._openings()
            self._rest()
            self._meta()
        except Problem:
            pass

    # -- helpers ---------------------------------------------------------

    def err(self, coll, key, field, message):
        self.errors.append((coll, key, field, message))

    def _ref(self, coll, key, field, target):
        ref = self.items[coll][key].get(field)
        if ref is not None and ref not in self.items[target]:
            self.err(coll, key, field, f"refers to '{ref}', which is not in {target}")
            return None
        return ref

    def room_at(self, floor, point):
        for room in self.rooms.values():
            if room["floor"] == floor and g.inside(point, room["outline"]):
                return room["key"]
        return None

    # -- floors and rooms ------------------------------------------------

    def _floors_and_rooms(self):
        self.floors, self.rooms = {}, {}
        for key, f in self.items["floors"].items():
            self.floors[key] = dict(f, height=f.get("height", self.defaults["storey_height"]))
        zero = [k for k, f in self.floors.items() if f["level"] == 0]
        if len(zero) != 1:
            self.err("floors", zero[0] if zero else "", "level", "exactly one floor must have level 0")
        elif self.floors[zero[0]]["elevation"] != 0:
            self.err("floors", zero[0], "elevation", "must be 0 for the floor with level 0")
        garden = self.kind == "garden"
        for key, r in self.items["rooms"].items():
            if self._ref("rooms", key, "floor", "floors") is None:
                continue
            outline = [tuple(p) for p in r["outline"]]
            problem = g.outline_problem(outline)
            if problem:
                self.err("rooms", key, "outline", problem)
                continue
            if garden and "surface" not in r:
                self.err("rooms", key, "surface", "is required in a garden")
            if garden and "ceiling" in r:
                self.err("rooms", key, "ceiling", "is not allowed in a garden")
            self.rooms[key] = dict(
                r, outline=outline,
                height=r.get("height", self.floors[r["floor"]]["height"]),
                surface=r.get("surface", "floor"),
                ceiling=r.get("ceiling", not garden),
                elevation=r.get("elevation", 0))
        keys = list(self.rooms)
        for i, a in enumerate(keys):
            for b in keys[i + 1:]:
                ra, rb = self.rooms[a], self.rooms[b]
                if ra["floor"] == rb["floor"] and g.polygons_overlap(ra["outline"], rb["outline"]):
                    self.err("rooms", b, "outline", f"overlaps room '{a}'")
        for f in self.floors.values():
            heights = [r["height"] for r in self.rooms.values() if r["floor"] == f["key"]]
            f["top"] = max(heights + [f["height"]]) if heights else f["height"]
        if self.errors:
            raise Problem

    # -- walls -------------------------------------------------------------

    def _edges(self, room):
        pts = room["outline"]
        ccw = g.area2(pts) > 0
        edges = []
        for i in range(len(pts)):
            p, q = pts[i], pts[(i + 1) % len(pts)]
            d = g.unit(g.sub(q, p))
            out = (d[1], -d[0]) if ccw else (-d[1], d[0])
            edges.append({"p": p, "q": q, "d": d, "out": out, "len": g.length(g.sub(q, p)),
                          "segs": []})
        return edges, ccw

    def _derive(self):
        """Walls of a dwelling from the room outlines (description spec, section E)."""
        rooms = list(self.rooms.values())
        order = {r["key"]: i for i, r in enumerate(rooms)}
        max_t, ext_t = self.defaults["max_wall_thickness"], self.defaults["exterior_wall"]
        self.edges, ccw = {}, {}
        for r in rooms:
            self.edges[r["key"]], ccw[r["key"]] = self._edges(r)
        for r in rooms:
            for i, e in enumerate(self.edges[r["key"]]):
                spans = []
                for s in rooms:
                    if s is r or s["floor"] != r["floor"]:
                        continue
                    for f in self.edges[s["key"]]:
                        if abs(g.cross(e["d"], f["d"])) > 1e-6 or g.dot(e["out"], f["out"]) > -0.5:
                            continue
                        gap = g.dot(g.sub(f["p"], e["p"]), e["out"])
                        if gap < -g.EPS or gap > max_t + g.EPS:
                            continue
                        ta = g.dot(g.sub(f["p"], e["p"]), e["d"])
                        tb = g.dot(g.sub(f["q"], e["p"]), e["d"])
                        lo, hi = max(0.0, min(ta, tb)), min(e["len"], max(ta, tb))
                        if hi - lo > g.EPS:
                            spans.append((lo, hi, max(gap, 0.0), s["key"]))
                spans.sort()
                t, segs = 0.0, []
                for lo, hi, gap, other in spans:
                    if lo < t - g.EPS:
                        self.err("rooms", r["key"], "outline",
                                 f"edge {i} faces more than one room over the same stretch")
                        continue
                    if lo - t > g.EPS:
                        segs.append({"t0": t, "t1": lo, "thick": ext_t, "other": None})
                    segs.append({"t0": lo, "t1": hi, "thick": gap, "other": other})
                    t = hi
                if e["len"] - t > g.EPS:
                    segs.append({"t0": t, "t1": e["len"], "thick": ext_t, "other": None})
                letter = 0
                for seg in segs:
                    owned = seg["thick"] > g.EPS and (
                        seg["other"] is None or order[r["key"]] < order[seg["other"]])
                    seg["wall"] = None
                    if not owned:
                        continue
                    forward = g.length(g.sub(g.left(e["d"]), e["out"])) < 1e-9
                    d = e["d"] if forward else g.mul(e["d"], -1)
                    start = seg["t0"] if forward else seg["t1"]
                    other = self.rooms.get(seg["other"])
                    key = f"{r['key']}_e{i}{chr(ord('a') + letter)}"
                    letter += 1
                    seg["wall"] = key
                    self.walls[key] = {
                        "key": key, "floor": r["floor"], "derived": True, "forward": forward,
                        "origin": g.add(e["p"], g.mul(e["d"], start)), "dir": d,
                        "len": seg["t1"] - seg["t0"],
                        "x0": 0.0, "x1": seg["t1"] - seg["t0"], "z0": 0.0, "z1": seg["thick"],
                        "height": max(r["height"], other["height"] if other else 0),
                        "exterior": seg["other"] is None, "look": "wall",
                        "owner": r["key"], "other": seg["other"], "openings": [],
                    }
                e["segs"] = segs
        # Fill convex corners: the wall that ends at a corner grows by the thickness of the
        # wall that starts there, so no gap is left between them.
        for r in rooms:
            edges = self.edges[r["key"]]
            sign = 1 if ccw[r["key"]] else -1
            for i, cur in enumerate(edges):
                prev = edges[i - 1]
                if g.cross(prev["d"], cur["d"]) * sign <= 1e-9 or not prev["segs"] or not cur["segs"]:
                    continue
                a, b = prev["segs"][-1], cur["segs"][0]
                if a["wall"] and b["thick"] > g.EPS:
                    self._extend(self.walls[a["wall"]], at_end=True, by=b["thick"])
                elif b["wall"] and a["thick"] > g.EPS:
                    self._extend(self.walls[b["wall"]], at_end=False, by=a["thick"])

    @staticmethod
    def _extend(wall, at_end, by):
        if at_end == wall["forward"]:
            wall["x1"] += by
        else:
            wall["x0"] -= by

    def _walls(self):
        self.walls, self.edges, self.replaced = {}, {}, {}
        garden = self.kind == "garden"
        if not garden:
            self._derive()
        self.derived = dict(self.walls)
        d = self.defaults
        for key, w in self.items["walls"].items():
            if DERIVED_WALL_RE.match(key):
                self.err("walls", key, "key", "has the form of a derived wall key")
                continue
            if self._ref("walls", key, "floor", "floors") is None:
                continue
            a, b = tuple(w["from"]), tuple(w["to"])
            if g.length(g.sub(b, a)) < g.EPS:
                self.err("walls", key, "to", "must differ from 'from'")
                continue
            look = w.get("look", "wall")
            if look == "wall":
                thick = d["garden_wall_thickness"] if garden else d["interior_wall"]
                height = d["garden_wall_height"] if garden else self.floors[w["floor"]]["top"]
            else:
                thick, height = d[look + "_thickness"], d[look + "_height"]
            thick = w.get("thickness", thick)
            if "replaces" in w:
                if w["replaces"] not in self.walls or not self.walls[w["replaces"]].get("derived"):
                    self.err("walls", key, "replaces",
                             f"names '{w['replaces']}', which the outlines do not produce")
                    continue
                del self.walls[w["replaces"]]
                self.replaced[w["replaces"]] = key
            self.walls[key] = {
                "key": key, "floor": w["floor"], "derived": False,
                "origin": a, "dir": g.unit(g.sub(b, a)),
                "len": g.length(g.sub(b, a)),
                "x0": 0.0, "x1": g.length(g.sub(b, a)), "z0": -thick / 2, "z1": thick / 2,
                "height": w.get("height", height), "exterior": w.get("exterior", garden),
                "look": look, "owner": None, "other": None, "openings": [],
            }
        if self.errors:
            raise Problem

    def wall_point(self, wall, x, z):
        return g.add(g.add(wall["origin"], g.mul(wall["dir"], x)), g.mul(g.left(wall["dir"]), z))

    # -- openings ----------------------------------------------------------

    def _locate(self, key, o, width):
        """The wall an opening sits in and its centre along that wall's X axis."""
        by_edge = "room" in o or "edge" in o
        if by_edge == ("wall" in o) or (by_edge and not ("room" in o and "edge" in o)):
            self.err("openings", key, "room", "give either 'room' with 'edge', or 'wall'")
            return None
        if not by_edge:
            name = self.replaced.get(o["wall"], o["wall"])
            if name not in self.walls:
                self.err("openings", key, "wall", f"refers to '{o['wall']}', which is not a wall")
                return None
            wall = self.walls[name]
            if o["offset"] - width / 2 < -g.EPS or o["offset"] + width / 2 > wall["len"] + g.EPS:
                self.err("openings", key, "offset", "the opening does not fit into its wall")
                return None
            return wall, o["offset"]
        if self._ref("openings", key, "room", "rooms") is None:
            return None
        if self.kind == "garden":
            self.err("openings", key, "room", "a garden has no derived walls; use 'wall'")
            return None
        edges = self.edges[o["room"]]
        if o["edge"] >= len(edges):
            self.err("openings", key, "edge", f"room '{o['room']}' has no edge {o['edge']}")
            return None
        e, t = edges[o["edge"]], o["offset"]
        if t - width / 2 < -g.EPS or t + width / 2 > e["len"] + g.EPS:
            self.err("openings", key, "offset", "the opening does not fit into its edge")
            return None
        seg = next((s for s in e["segs"] if s["t0"] - g.EPS <= t <= s["t1"] + g.EPS), None)
        if seg is None or seg["thick"] <= g.EPS:
            self.err("openings", key, "offset", "there is no wall at this point of the edge")
            return None
        if t - width / 2 < seg["t0"] - g.EPS or t + width / 2 > seg["t1"] + g.EPS:
            self.err("openings", key, "offset", "the opening straddles two wall segments")
            return None
        centre = g.add(e["p"], g.mul(e["d"], t))
        name = seg["wall"]
        if name is None:  # the wall belongs to the room on the other side
            # Two rooms can share several walls, so the candidate must be the one whose band
            # the point lies in: parallel to the edge, and no further across than its thickness.
            for cand in self.derived.values():
                if (cand["owner"] == seg["other"] and cand["other"] == o["room"]
                        and abs(g.cross(cand["dir"], e["d"])) < 1e-6):
                    rel = g.sub(centre, cand["origin"])
                    x, z = g.dot(rel, cand["dir"]), g.dot(rel, g.left(cand["dir"]))
                    if (-g.EPS <= x <= cand["len"] + g.EPS
                            and cand["z0"] - g.EPS <= z <= cand["z1"] + g.EPS):
                        name = cand["key"]
                        break
        name = self.replaced.get(name, name)
        if name not in self.walls:
            self.err("openings", key, "offset", "the wall at this point could not be resolved")
            return None
        wall = self.walls[name]
        return wall, g.dot(g.sub(centre, wall["origin"]), wall["dir"])

    def _openings(self):
        d = self.defaults
        self.openings = {}
        for key, o in self.items["openings"].items():
            kind = o["type"]
            width = o.get("width", d["window_width"] if kind == "window" else
                          d["gate_width"] if kind == "gate" else d["door_width"])
            found = self._locate(key, o, width)
            if found is None:
                continue
            wall, x = found
            sill = o.get("sill", d["window_sill"] if kind == "window" else 0)
            if kind == "window":
                height = o.get("height", d["window_height"])
            elif kind == "door":
                height = o.get("height", d["door_height"])
            else:
                height = o.get("height", wall["height"] - sill)
            if sill + height > wall["height"] + g.EPS:
                self.err("openings", key, "height", "sill plus height exceeds the wall's height")
                continue
            if kind == "passage" and ("operation" in o or "hinge" in o or "opens_into" in o):
                self.err("openings", key, "operation", "a passage has no leaf")
                continue
            for other in wall["openings"]:
                if abs(other["x"] - x) < (other["width"] + width) / 2 - g.EPS:
                    self.err("openings", key, "offset", f"overlaps opening '{other['key']}'")
            operation = o.get("operation", "fixed" if kind == "window" else "hinged")
            below = self.room_at(wall["floor"], self.wall_point(wall, x, wall["z0"] - 0.05))
            above = self.room_at(wall["floor"], self.wall_point(wall, x, wall["z1"] + 0.05))
            target = o.get("opens_into", o.get("room", "outside"))
            if target != "outside" and target not in self.rooms:
                self.err("openings", key, "opens_into", f"'{target}' is not a room")
                continue
            if target == "outside":
                side = 1 if above is None else (-1 if below is None else 1)
            elif target == above:
                side = 1
            elif target == below:
                side = -1
            else:
                self.err("openings", key, "opens_into", f"the wall does not border '{target}'")
                continue
            outside = 1 if above is None else (-1 if below is None else 1)
            resolved = dict(o, key=key, wall=wall["key"], x=x, width=width, height=height,
                            sill=sill, operation=operation, side=side, outside=outside,
                            hinge=o.get("hinge", "left"))
            wall["openings"].append(resolved)
            self.openings[key] = resolved
        if self.errors:
            raise Problem

    # -- everything else ---------------------------------------------------

    def _rest(self):
        for key, s in self.items["stairs"].items():
            lo, hi = self._ref("stairs", key, "from", "floors"), self._ref("stairs", key, "to", "floors")
            if lo and hi and self.floors[hi]["elevation"] <= self.floors[lo]["elevation"]:
                self.err("stairs", key, "to", "must be a floor above 'from'")
        for coll in ("furniture", "beds"):
            for key in self.items[coll]:
                self._ref(coll, key, "room", "rooms")
        for key, p in self.items["plants"].items():
            if ("room" in p) == ("bed" in p):
                self.err("plants", key, "room", "give exactly one of 'room' and 'bed'")
                continue
            self._ref("plants", key, "room", "rooms")
            bed = self.items["beds"].get(self._ref("plants", key, "bed", "beds") or "")
            if bed:
                count, spacing = p.get("count", 1), p.get("spacing", p["spread"])
                for n in range(count):
                    off = g.rotate(((n - (count - 1) / 2) * spacing, 0), p.get("rotation_deg", 0))
                    x, z = p["at"][0] + off[0], p["at"][1] + off[1]
                    if abs(x) > bed["size"][0] / 2 + g.EPS or abs(z) > bed["size"][2] / 2 + g.EPS:
                        self.err("plants", key, "at", f"lies outside bed '{bed['key']}'")
                        break
        for key, a in self.items["anchors"].items():
            coll, ref = a["parent"]["collection"], a["parent"]["key"]
            known = self.walls if coll == "walls" else self.items[coll]
            if (self.replaced.get(ref, ref) if coll == "walls" else ref) not in known:
                self.err("anchors", key, "parent", f"refers to '{ref}', which is not in {coll}")
            elif coll == "openings" and self.items[coll][ref]["type"] == "passage":
                self.err("anchors", key, "parent", "a passage has no node to attach to")

    def _meta(self):
        doc = self.doc
        if "dwelling" in doc:
            if self.kind != "garden":
                self.err("top", "", "dwelling", "is only allowed in a garden")
            elif "footprint" in doc["dwelling"]:
                foot = [tuple(p) for p in doc["dwelling"]["footprint"]]
                problem = g.outline_problem(foot)
                if problem:
                    self.err("top", "", "dwelling", "footprint " + problem)
                else:
                    for r in self.rooms.values():
                        if g.polygons_overlap(r["outline"], foot):
                            self.err("rooms", r["key"], "outline", "covers the dwelling's footprint")
        for path, value in doc["assumed"].items():
            parts = path.split(".")
            ok = value in ("default", "estimate")
            if len(parts) == 2 and parts[0] == "defaults":
                ok = ok and parts[1] in DEFAULTS
            elif len(parts) == 3 and parts[0] in COLLECTIONS:
                ok = ok and parts[1] in self.items[parts[0]] and parts[2] in FORMAT[parts[0]]
            else:
                ok = False
            if not ok:
                self.err("top", "", "assumed", f"'{path}' does not resolve or has a bad value")
        progress = doc.get("progress", {})
        for step, state in progress.get("steps", {}).items():
            if step not in STEPS[self.kind] or state not in ("open", "confirmed"):
                self.err("top", "", "progress", f"step '{step}' or its state is not defined")
        for floor in progress.get("plans_confirmed", []):
            if floor not in self.floors:
                self.err("top", "", "progress", f"plans_confirmed names unknown floor '{floor}'")

    # -- derived facts -------------------------------------------------------

    def has_identifiers(self):
        text = json.dumps(self.doc)
        return any(f'"{name}"' in text for name in ("floor_id", "area_id", "entity_id"))

    def conformance(self):
        bound = (all("floor_id" in f for f in self.floors.values())
                 and all("area_id" in r for r in self.rooms.values()))
        return "bound" if bound else "structured"


def load(path):
    with open(path, encoding="utf-8") as handle:
        return Model(json.load(handle))


def format_errors(errors):
    return "\n".join(
        f"{coll}{'.' + key if key else ''}{'.' + field if field else ''}: {message}"
        for coll, key, field, message in errors)


# -- JSON Schema ---------------------------------------------------------------

def _schema_type(kind):
    num = {"type": "number", "multipleOf": 0.001}
    if isinstance(kind, tuple):
        if kind[0] == "enum":
            return {"enum": list(kind[1:])}
        if kind[0] == "list":
            return {"type": "array", "items": {"$ref": f"#/$defs/{kind[1]}"}}
        return {"$ref": f"#/$defs/{kind[1]}"}
    point = lambda n: {"type": "array", "items": num, "minItems": n, "maxItems": n}  # noqa: E731
    return {
        "key": {"type": "string", "pattern": KEY_RE.pattern},
        "str": {"type": "string"}, "int": {"type": "integer"},
        "index": {"type": "integer", "minimum": 0}, "count": {"type": "integer", "minimum": 1},
        "num": num, "pos": dict(num, exclusiveMinimum=0), "nonneg": dict(num, minimum=0),
        "bool": {"type": "boolean"}, "pt2": point(2), "pt3": point(3),
        "size2": point(2), "size3": point(3),
        "outline": {"type": "array", "items": point(2), "minItems": 3},
        "steps": {"type": "object", "additionalProperties": {"enum": ["open", "confirmed"]}},
        "keys": {"type": "array", "items": {"type": "string"}},
    }[kind]


def json_schema():
    """The JSON Schema (draft 2020-12) of the description format."""
    def obj(table, note):
        props = {name: _schema_type(kind) for name, (kind, _) in FORMAT[table].items()}
        if note:
            props["note"] = {"type": "string"}
        required = [name for name, (_, req) in FORMAT[table].items() if req]
        out = {"type": "object", "additionalProperties": False, "properties": props}
        if required:
            out["required"] = required
        return out

    top = obj("top", False)
    top["properties"]["schema_version"] = {"const": SCHEMA_VERSION}
    defs = {name: obj(name, name in NOTE_ALLOWED) for name in FORMAT if name not in ("top", "assumed")}
    defs["assumed"] = {"type": "object", "additionalProperties": {"enum": ["default", "estimate"]}}
    return dict({
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": "https://github.com/nolte/claude-home-assistant/scripts/home3d/description.schema.json",
        "title": "3D home description",
        "description": "Source format for model generation; see spec/ha/lovelace-3d-home-description. "
                       "Rules beyond this schema are listed in that spec, section K.",
    }, **top, **{"$defs": defs})
