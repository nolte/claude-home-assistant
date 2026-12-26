"""Checks any .glb against spec/ha/lovelace-3d-home-model.

Every rule is reported as pass, fail, or unchecked. A rule a program cannot decide
from the JSON chunk is unchecked, never passed.
"""

import json
import os
import re
import shutil
import struct
import subprocess

NAME_RE = re.compile(r"^[a-z][a-z0-9_]*$")
ROLES = ("floor", "room", "wall", "slab", "ceiling", "roof", "door", "window", "cover", "furn",
         "anchor", "stair", "plant", "bed")
ALLOWED_REQUIRED = {"EXT_meshopt_compression", "KHR_mesh_quantization", "KHR_texture_transform",
                    "KHR_materials_emissive_strength"}
BANNED = {"KHR_draco_mesh_compression", "KHR_texture_basisu", "KHR_lights_punctual"}
SURFACES = {"floor", "lawn", "soil", "mulch", "paving", "gravel", "deck", "water"}
FORMS = {"foliage", "grass", "shrub", "tree", "conifer", "climber", "succulent", "palm", "crop"}
BED_TYPES = {"pot", "planter", "raised_bed", "ground_bed", "tent"}
EXTRA_KEYS = {
    "floor": {"level", "height", "floor_id"}, "room": {"area_id", "label"},
    "wall": {"exterior"}, "slab": {"surface"}, "ceiling": set(), "roof": set(), "stair": set(),
    "furn": set(), "door": {"motion", "entity_id"}, "window": {"motion", "entity_id"},
    "cover": {"motion", "entity_id"}, "anchor": {"suggest", "entity_id"},
    "plant": {"form", "height", "spread", "label", "species", "entity_id"},
    "bed": {"bed_type", "label", "entity_id"},
}
PARENTS = {
    "floor": ("root",), "room": ("floor",), "wall": ("floor",), "stair": ("floor",),
    "roof": ("floor", "room"), "door": ("wall",), "window": ("wall",), "cover": ("wall",),
    "slab": ("room",), "ceiling": ("room",), "furn": ("room",), "bed": ("room",),
    "plant": ("room", "bed"),
}
BUDGET = {"triangles": 150000, "texture_memory_mb": 64, "draw_calls": 300, "materials": 50,
          "nodes": 2000, "file_size_mb": 25}
LEVELS = ("loadable", "structured", "bound")
UNCHECKED = (
    ("B-origin", "The origin is the documented fixed point of the building (B)",
     "needs the real building"),
    ("B-stable", "Role-node frames are unchanged against the previous export (B)",
     "needs an earlier export"),
    ("F-walls", "Walls are closed solids, split per segment, with openings cut out (F)",
     "needs the geometry"),
    ("F-origins", "Wall, door, window, cover, plant, and bed origins sit where the spec puts them (F)",
     "needs the geometry"),
    ("F-motion", "Each motion moves its element the intended way through free space (E, F)",
     "needs the geometry"),
    ("G-alpha", "Alpha blending appears only on glass (G)", "needs to know which mesh is glass"),
)


def read_glb(path):
    """Returns (json document, size in bytes, structural error or None)."""
    with open(path, "rb") as handle:
        data = handle.read()
    if len(data) < 20 or data[:4] != b"glTF":
        return None, len(data), "not a binary glTF file (missing 'glTF' magic)"
    version, total = struct.unpack_from("<II", data, 4)
    if version != 2:
        return None, len(data), f"container version {version}, expected 2"
    length, kind = struct.unpack_from("<II", data, 12)
    if kind != 0x4E4F534A:
        return None, len(data), "the first chunk is not JSON"
    try:
        return json.loads(data[20:20 + length].decode("utf-8")), len(data), None
    except ValueError as exc:
        return None, len(data), f"the JSON chunk does not parse: {exc}"


def _role(node):
    extras = (node.get("extras") or {}).get("ha")
    if isinstance(extras, dict) and extras.get("role") in ROLES:
        return extras["role"]
    prefix = node.get("name", "").split("_", 1)[0]
    return prefix if prefix in ROLES and "_" in node.get("name", "") else None


def _identity(node, translation_ok):
    if "matrix" in node:
        return False
    if any(abs(v) > 1e-6 for v in node.get("rotation", [0, 0, 0, 1])[:3]):
        return False
    if any(abs(v - 1) > 1e-6 for v in node.get("scale", [1, 1, 1])):
        return False
    return translation_ok or not any(abs(v) > 1e-6 for v in node.get("translation", [0, 0, 0]))


def _flat(value):
    if isinstance(value, dict):
        return all(not isinstance(v, (dict, list)) for v in value.values())
    return not isinstance(value, list)


def _plain(value, limit=300):
    """Text taken from the checked file, as one printable line of bounded length.

    Names and messages from a model are data. Left as they are, a line break in a node name
    would put headings and paragraphs of the file's choosing into the report.
    """
    text = " ".join("".join(c if c.isprintable() else " " for c in str(value)).split())
    text = text.replace("`", "'")
    return text if len(text) <= limit else text[:limit - 1] + "…"


def check(path, validator="auto"):
    """Returns a report dict: rules, budget, levels, identifiers, validator, ok."""
    rules = []

    def rule(ident, text, ok, detail=""):
        rules.append({"id": ident, "rule": text,
                      "status": "unchecked" if ok is None else ("pass" if ok else "fail"),
                      "detail": _plain(detail)})
        return ok

    def names(indices):
        return ", ".join(_plain(nodes[i].get("name", f"#{i}"), 60) for i in indices[:6]) + (
            " …" if len(indices) > 6 else "")

    doc, size, problem = read_glb(path)
    report = {"file": os.path.basename(path), "rules": rules, "ok": False}
    if not rule("A-container", "The file is a glTF 2.0 binary container (A)", problem is None,
                problem or ""):
        return report
    nodes = doc.get("nodes", [])
    meta = (doc.get("asset", {}).get("extras") or {}).get("ha_home") or {}
    kind = meta.get("kind")

    external = [x for x in doc.get("buffers", []) + doc.get("images", []) if "uri" in x]
    rule("A-embedded", "Every buffer and image is stored inside the file (A)", not external,
         f"{len(external)} external reference(s)" if external else "")
    scenes = doc.get("scenes", [])
    rule("A-scene", "Exactly one scene, named as the default scene (A)",
         len(scenes) == 1 and doc.get("scene") == 0)
    roots = scenes[0].get("nodes", []) if len(scenes) == 1 else []
    expected = {"dwelling": "home", "garden": "garden"}.get(kind)
    root = roots[0] if len(roots) == 1 else None
    root_ok = root is not None and expected is not None and nodes[root].get("name") == expected
    rule("A-root", "One root node, named 'home' for a dwelling or 'garden' for a garden (A)",
         root_ok, "" if root_ok else f"kind={kind!r}, root(s)={names(roots) or 'none'}")
    used = set(doc.get("extensionsUsed", [])) | set(doc.get("extensionsRequired", []))
    bad = (set(doc.get("extensionsRequired", [])) - ALLOWED_REQUIRED) | (used & BANNED)
    rule("A-extensions", "Only allow-listed required extensions; no Draco, Basis, or lights (A)",
         not bad, ", ".join(sorted(bad)))
    missing = [k for k in ("schema_version", "kind", "conformance", "origin") if k not in meta]
    rule("A-metadata", "asset.extras.ha_home carries schema_version, kind, conformance, origin (A)",
         not missing and kind in ("dwelling", "garden"),
         ("missing: " + ", ".join(missing)) if missing else "")

    parent = {}
    for i, node in enumerate(nodes):
        for child in node.get("children", []):
            parent[child] = i
    role = {i: _role(n) for i, n in enumerate(nodes)}
    of = lambda r: [i for i in role if role[i] == r]  # noqa: E731

    moved = [i for i in ([root] if root is not None else []) + of("floor")
             if not _identity(nodes[i], True)]
    rule("B-translation", "Root and floor nodes use translation only (B)", not moved, names(moved))
    turned = [i for i in of("room") if not _identity(nodes[i], False)]
    rule("B-rooms", "Every room has the identity transform (B)", not turned, names(turned))
    scaled = [i for i, n in enumerate(nodes)
              if "matrix" in n or len({round(v, 6) for v in n.get("scale", [1, 1, 1])}) > 1
              or any(v <= 0 for v in n.get("scale", [1, 1, 1]))]
    rule("B-scale", "No node uses non-uniform or negative scale (B)", not scaled, names(scaled))

    def parent_role(i):
        if i not in parent:
            return None
        return "root" if parent[i] == root else role[parent[i]]

    floors = of("floor")
    rule("C-floor", "At least one floor is a direct child of the root (C)",
         any(parent_role(i) == "root" for i in floors))
    misplaced = [i for i in role if role[i] in PARENTS and parent_role(i) not in PARENTS[role[i]]]
    rule("C-hierarchy", "Every role node hangs below the parent the hierarchy prescribes (C)",
         not misplaced, names(misplaced))

    named = [(i, n.get("name")) for i, n in enumerate(nodes)]
    bad_names = [str(n) for _, n in named if not isinstance(n, str) or not NAME_RE.match(n)]
    bad_names += [str(m.get("name")) for m in doc.get("meshes", [])
                  if not isinstance(m.get("name"), str) or not NAME_RE.match(m["name"])]
    rule("D-pattern", "Every node and mesh name matches ^[a-z][a-z0-9_]*$ (D)",
         not bad_names, ", ".join(_plain(n, 60) for n in bad_names[:6]))
    pool = [x.get("name") for group in ("nodes", "meshes", "cameras", "scenes")
            for x in doc.get(group, []) if x.get("name") is not None]
    twice = sorted({n for n in pool if pool.count(n) > 1})
    rule("D-unique", "Names are unique across nodes, meshes, cameras, and scenes (D)",
         not twice, ", ".join(_plain(n, 60) for n in twice[:6]))

    wrong = []
    for i in role:
        if role[i] is None:
            continue
        extras = (nodes[i].get("extras") or {}).get("ha")
        name = nodes[i].get("name", "")
        if not isinstance(extras, dict) or extras.get("role") != name.split("_", 1)[0]:
            wrong.append(i)
    rule("E-role", "Every role node is named <role>_<key> and carries the matching extras.ha.role (E)",
         not wrong, names(wrong))

    def ha(i):
        extras = (nodes[i].get("extras") or {}).get("ha")
        return extras if isinstance(extras, dict) else {}

    def number(v):
        return isinstance(v, (int, float)) and not isinstance(v, bool)

    bad_floor = [i for i in floors if not (isinstance(ha(i).get("level"), int)
                                           and number(ha(i).get("height")))]
    rule("E-floor", "Floors carry level (integer) and height (E)", not bad_floor, names(bad_floor))
    bad_wall = [i for i in of("wall") if not isinstance(ha(i).get("exterior"), bool)]
    rule("E-wall", "Walls carry exterior (E)", not bad_wall, names(bad_wall))

    def motion_ok(m):
        return (isinstance(m, dict) and m.get("type") in ("hinge", "slide", "roll")
                and m.get("axis") in ("x", "y", "z") and number(m.get("range"))
                and m.get("rest", "closed") in ("closed", "open"))

    bad_motion = [i for i in of("door") + of("cover") if not motion_ok(ha(i).get("motion"))]
    bad_motion += [i for i in of("window") if "motion" in ha(i) and not motion_ok(ha(i)["motion"])]
    rule("E-motion", "Doors and covers carry a complete motion; a window's motion is complete (E)",
         not bad_motion, names(bad_motion))
    bad_plant = [i for i in of("plant") if not (ha(i).get("form") in FORMS
                                                and number(ha(i).get("height"))
                                                and number(ha(i).get("spread")))]
    bad_plant += [i for i in of("bed") if ha(i).get("bed_type") not in BED_TYPES]
    bad_plant += [i for i in of("slab") if ha(i).get("surface", "floor") not in SURFACES]
    rule("E-garden-data", "Plants carry form, height, spread; beds bed_type; slabs a known surface (E)",
         not bad_plant, names(bad_plant))
    stray = [i for i in role if role[i] and (
        set(ha(i)) - EXTRA_KEYS[role[i]] - {"role"} or not all(_flat(v) for v in ha(i).values()))]
    rule("E-keys", "extras.ha holds only defined keys with flat values (E)", not stray, names(stray))

    meshed = [i for i in of("anchor") if "mesh" in nodes[i]]
    rule("F-anchor", "Anchors have no geometry (F)", not meshed, names(meshed))
    slabs = {}
    for i in of("slab"):
        slabs[parent.get(i)] = slabs.get(parent.get(i), 0) + 1
    no_slab = [i for i in of("room") if slabs.get(i, 0) != 1]
    rule("F-slab", "Each room has exactly one slab (F)", not no_slab, names(no_slab))
    images = doc.get("images", [])
    odd = [im.get("mimeType") for im in images if im.get("mimeType") not in ("image/png", "image/jpeg")]
    rule("G-images", "Textures are embedded PNG or JPEG (G)", not odd, ", ".join(map(str, odd)))

    if kind == "garden":
        zero = any(ha(i).get("level") == 0 for i in floors)
        surfaces = all("surface" in ha(i) for i in of("slab"))
        pose = meta.get("dwelling")
        pose_ok = pose is None or (isinstance(pose, dict) and isinstance(pose.get("position"), list)
                                   and len(pose["position"]) == 3 and number(pose.get("rotation_deg")))
        rule("J-garden", "A garden has a level-0 floor, no ceilings, surfaces on its slabs, "
             "and a well-formed dwelling pose (J)",
             zero and not of("ceiling") and surfaces and pose_ok)

    accessors, meshes = doc.get("accessors", []), doc.get("meshes", [])
    triangles = draws = 0
    for node in nodes:
        if "mesh" not in node:
            continue
        for prim in meshes[node["mesh"]].get("primitives", []):
            draws += 1
            if prim.get("mode", 4) == 4:
                source = prim.get("indices", prim.get("attributes", {}).get("POSITION"))
                triangles += accessors[source]["count"] // 3 if source is not None else 0
    budget = {"triangles": triangles, "texture_memory_mb": 0 if not images else None,
              "draw_calls": draws, "materials": len(doc.get("materials", [])),
              "nodes": len(nodes), "file_size_mb": round(size / 1e6, 3)}
    over = [k for k, v in budget.items() if v is not None and v > BUDGET[k]]
    rule("H-budget", "The model stays within the provisional budget (H)", not over,
         ", ".join(over))
    if images:
        rule("H-textures", "Decoded texture memory stays within the budget (H)", None,
             "images are not decoded by this checker")
    for ident, text, why in UNCHECKED:
        rule(ident, text, None, why)

    failed = {r["id"] for r in rules if r["status"] == "fail"}
    loadable = not failed & {"A-container", "A-embedded", "A-scene", "A-root", "A-extensions",
                             "A-metadata", "B-translation", "D-pattern", "D-unique"}
    structured = loadable and not failed
    bound = structured and floors and all("floor_id" in ha(i) for i in floors) and all(
        "area_id" in ha(i) for i in of("room"))
    met = "bound" if bound else "structured" if structured else "loadable" if loadable else None
    claimed = meta.get("conformance")
    rule("I-level", "The claimed conformance level is the highest one the checked rules support (I)",
         claimed == met and met is not None, f"claimed {claimed!r}, checked rules support {met!r}")

    report.update(
        kind=None if kind is None else _plain(kind, 40), budget=budget, budget_limits=BUDGET,
        claimed=None if claimed is None else _plain(claimed, 40), met=met,
        identifiers=sum(1 for i in role for k in ("floor_id", "area_id", "entity_id") if k in ha(i)),
        validator=run_validator(path) if validator == "auto" else {"ran": False, "reason": "switched off"})
    v = report["validator"]
    if v["ran"]:
        rule("I-validator", "The file passes the Khronos glTF Validator without errors (I)",
             v["errors"] == 0, f"{v['errors']} error(s), {v['warnings']} warning(s)")
    else:
        rule("I-validator", "The file passes the Khronos glTF Validator without errors (I)", None,
             "validator not run: " + v["reason"])
    report["ok"] = not any(r["status"] == "fail" for r in rules)
    return report


_NODE_SCRIPT = """
const fs = require('fs');
let v;
try { v = require('gltf-validator'); } catch (e) { console.log(JSON.stringify({missing: true})); process.exit(0); }
v.validateBytes(new Uint8Array(fs.readFileSync(process.argv[1]))).then(
  r => console.log(JSON.stringify({errors: r.issues.numErrors, warnings: r.issues.numWarnings,
    infos: r.issues.numInfos, version: r.validatorVersion,
    messages: r.issues.messages.slice(0, 20).map(m => m.code + ' ' + (m.pointer || '') + ' ' + m.message)})),
  e => console.log(JSON.stringify({failed: String(e)})));
"""


def run_validator(path):
    """Runs the Khronos validator through its npm package when Node.js can resolve it."""
    node = shutil.which("node")
    if not node:
        return {"ran": False, "reason": "Node.js is not installed"}
    try:
        # Node.js resolves a bare module name from the working directory upwards. Checking a
        # file inside someone else's folder must not run that folder's node_modules, so the
        # lookup starts at this package; NODE_PATH still applies.
        out = subprocess.run([node, "-e", _NODE_SCRIPT, os.path.abspath(path)], capture_output=True,
                             text=True, timeout=120, check=False,
                             cwd=os.path.dirname(os.path.abspath(__file__)))
        result = json.loads(out.stdout.strip().splitlines()[-1])
        if not isinstance(result, dict):
            raise ValueError("unexpected output")
    except (OSError, ValueError, IndexError, subprocess.TimeoutExpired) as exc:
        return {"ran": False, "reason": _plain(f"the validator could not be started ({exc})")}
    if result.get("missing"):
        return {"ran": False, "reason": "the npm package 'gltf-validator' is not installed "
                "where this checker looks for it (set NODE_PATH to the node_modules folder "
                "that holds it; the lookup starts at the checker's own folder, not at the "
                "current directory)"}
    if "failed" in result:
        return {"ran": False, "reason": _plain("the validator failed: " + str(result["failed"]))}
    # What the validator says about a file quotes that file, so it is taken over field by field.
    try:
        counts = {k: int(result[k]) for k in ("errors", "warnings", "infos")}
        messages = [_plain(m) for m in list(result.get("messages") or [])[:20]]
    except (KeyError, TypeError, ValueError):
        return {"ran": False, "reason": "the validator returned no usable result"}
    return dict(counts, ran=True, version=_plain(result.get("version"), 40), messages=messages)


def render(report):
    """The report as Markdown."""
    lines = [f"# Check report: {_plain(report['file'], 120)}", ""]
    counts = {s: sum(1 for r in report["rules"] if r["status"] == s)
              for s in ("pass", "fail", "unchecked")}
    lines += [f"Result: **{'no checked rule failed' if report['ok'] else 'FAILED'}** — "
              f"{counts['pass']} passed, {counts['fail']} failed, {counts['unchecked']} unchecked.", ""]
    if "budget" in report:
        lines += [f"Conformance: claimed `{_plain(report['claimed'], 40)}`, checked rules support `{report['met']}`.",
                  f"Identifiers in the file: {report['identifiers']}"
                  + (" — the file reveals which entities exist and where; do not share it."
                     if report["identifiers"] else " — safe to share between installations."), ""]
    for status, title in (("fail", "Failed"), ("unchecked", "Not checked"), ("pass", "Passed")):
        rows = [r for r in report["rules"] if r["status"] == status]
        if rows:
            lines += [f"## {title}", ""]
            lines += [f"- `{r['id']}` {r['rule']}" + (f" — {r['detail']}" if r["detail"] else "")
                      for r in rows]
            lines.append("")
    if "budget" in report:
        lines += ["## Budget", "", "| Quantity | Value | Provisional budget |", "| --- | --- | --- |"]
        lines += [f"| {k} | {'not measured' if v is None else v} | {report['budget_limits'][k]} |"
                  for k, v in report["budget"].items()]
        lines.append("")
        v = report["validator"]
        lines += ["## Khronos glTF Validator", ""]
        if v["ran"]:
            lines.append(f"Ran (version {_plain(v.get('version'), 40)}): {v['errors']} error(s), "
                         f"{v['warnings']} warning(s), {v['infos']} info(s).")
            lines += [f"- {_plain(m)}" for m in v.get("messages", [])]
        else:
            lines.append(f"**Not run** — {_plain(v['reason'])}. This is not a pass.")
        lines.append("")
    return "\n".join(lines)
