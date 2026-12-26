"""Top-down plan drawings (SVG), one per floor, for the user to confirm."""

from xml.sax.saxutils import escape

from . import geometry as g

SCALE = 60   # pixels per metre, reduced for large plans
LONGEST = 900  # pixels for the longer side of a plan, at most
MARGIN = 60  # pixels around the plan
WARN = "#d9730d"
OPENING_COLOURS = {"door": "#8a5a2b", "gate": "#8a5a2b", "window": "#3b8fd0", "passage": "#ffffff"}


def _poly(points, fx, style):
    return f'<polygon points="{" ".join(f"{fx(p)[0]:.1f},{fx(p)[1]:.1f}" for p in points)}" {style}/>'


def _text(pos, text, size=12, colour="#222", anchor="middle"):
    return (f'<text x="{pos[0]:.1f}" y="{pos[1]:.1f}" font-size="{size}" fill="{colour}" '
            f'text-anchor="{anchor}" font-family="sans-serif">{escape(text)}</text>')


def _rect(at, w, d, rot):
    corners = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    return [g.add(tuple(at), g.rotate(c, rot)) for c in corners]


def draw(model):
    """Returns {floor key: svg text}."""
    assumed = model.doc["assumed"]

    def is_assumed(coll, key, field=None):
        prefix = f"{coll}.{key}." + (field or "")
        return any(path.startswith(prefix) if field is None else path == prefix for path in assumed)

    out = {}
    for fkey, floor in model.floors.items():
        rooms = [r for r in model.rooms.values() if r["floor"] == fkey]
        walls = [w for w in model.walls.values() if w["floor"] == fkey]
        pts = [p for r in rooms for p in r["outline"]]
        for w in walls:
            pts += [model.wall_point(w, x, z) for x in (w["x0"], w["x1"]) for z in (w["z0"], w["z1"])]
        if not pts:
            continue
        x0, z0 = min(p[0] for p in pts), min(p[1] for p in pts)
        x1, z1 = max(p[0] for p in pts), max(p[1] for p in pts)
        scale = min(SCALE, LONGEST / max(x1 - x0, z1 - z0))
        fx = lambda p: ((p[0] - x0) * scale + MARGIN, (p[1] - z0) * scale + MARGIN + 30)  # noqa: E731
        width, height = (x1 - x0) * scale + 2 * MARGIN, (z1 - z0) * scale + 2 * MARGIN + 50
        mark = " ~" if is_assumed("floors", fkey, "height") else ""
        body = [_text((MARGIN, 28), f"{model.doc['name']} — {floor['name']} "
                      f"(height {floor['height']:g} m{mark})", 16, anchor="start")]
        for r in rooms:
            body.append(_poly(r["outline"], fx, 'fill="#f4efe6" stroke="#bbb" stroke-width="1"'))
        for w in walls:
            corners = [model.wall_point(w, w["x0"], w["z0"]), model.wall_point(w, w["x1"], w["z0"]),
                       model.wall_point(w, w["x1"], w["z1"]), model.wall_point(w, w["x0"], w["z1"])]
            fill = {"hedge": "#3c7a36", "fence": "#8a6a4a"}.get(w["look"], "#444")
            body.append(_poly(corners, fx, f'fill="{fill}"'))
            for o in w["openings"]:
                a, b = o["x"] - o["width"] / 2, o["x"] + o["width"] / 2
                box = [model.wall_point(w, a, w["z0"]), model.wall_point(w, b, w["z0"]),
                       model.wall_point(w, b, w["z1"]), model.wall_point(w, a, w["z1"])]
                stroke = WARN if is_assumed("openings", o["key"]) else "#222"
                body.append(_poly(box, fx, f'fill="{OPENING_COLOURS[o["type"]]}" stroke="{stroke}" '
                                           'stroke-width="1.5"'))
                label = fx(model.wall_point(w, o["x"], w["z0"] - 16 / scale if o["side"] < 0
                                            else w["z1"] + 16 / scale))
                label = (label[0], label[1] + 4)
                body.append(_text(label, f"{o['width']:g}" + (" ~" if is_assumed("openings", o["key"]) else ""),
                                  10, stroke))
        for r in rooms:
            n = len(r["outline"])
            inward = -1 if g.area2(r["outline"]) > 0 else 1
            for i in range(n):
                p, q = r["outline"][i], r["outline"][(i + 1) % n]
                d = g.unit(g.sub(q, p))
                normal = g.mul((d[1], -d[0]), inward * 38 / scale)
                mid = fx(g.add(g.add(p, g.mul(g.sub(q, p), 0.3)), normal))
                body.append(_text((mid[0], mid[1] + 4), f"{g.length(g.sub(q, p)):.2f}", 10, "#666"))
            centre = fx(g.interior_point(r["outline"]))
            warn = is_assumed("rooms", r["key"])
            body.append(_text(centre, r["name"] + (" ~" if warn else ""), 13, WARN if warn else "#222"))
            body.append(_text((centre[0], centre[1] + 15), f"{g.area(r['outline']):.1f} m²", 10, "#666"))
        for coll, style in (("furniture", 'fill="none" stroke="#888"'),
                            ("beds", 'fill="#c9b08f" stroke="#7a5c3a"')):
            for item in model.items[coll].values():
                if model.rooms[item["room"]]["floor"] == fkey:
                    body.append(_poly(_rect(item["at"], item["size"][0], item["size"][2],
                                            item.get("rotation_deg", 0)), fx, style))
        for s in model.items["stairs"].values():
            if fkey in (s["from"], s["to"]):
                w, run = s["size"]
                rect = [g.add(tuple(s["at"]), g.rotate(c, s.get("rotation_deg", 0)))
                        for c in ((-w / 2, 0), (w / 2, 0), (w / 2, -run), (-w / 2, -run))]
                body.append(_poly(rect, fx, 'fill="none" stroke="#555" stroke-dasharray="4 3"'))
                body.append(_text(fx(g.centroid(rect)), "stair", 10, "#555"))
        for p in model.items["plants"].values():
            if "bed" in p:
                bed = model.items["beds"][p["bed"]]
                at = g.add(tuple(bed["at"]), g.rotate(tuple(p["at"]), bed.get("rotation_deg", 0)))
                room = bed["room"]
            else:
                at, room = tuple(p["at"]), p["room"]
            if model.rooms[room]["floor"] != fkey:
                continue
            count, spacing = p.get("count", 1), p.get("spacing", p["spread"])
            for n in range(count):
                c = fx(g.add(at, g.rotate(((n - (count - 1) / 2) * spacing, 0), p.get("rotation_deg", 0))))
                stroke = WARN if is_assumed("plants", p["key"]) else "#1f5a22"
                body.append(f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="{p["spread"] / 2 * scale:.1f}" '
                            f'fill="#5fae5a" fill-opacity="0.6" stroke="{stroke}"/>')
        foot = model.doc.get("dwelling", {}).get("footprint")
        if foot:
            foot = [tuple(q) for q in foot]
            body.append(_poly(foot, fx, 'fill="#ddd" stroke="#555" stroke-dasharray="6 4"'))
            body.append(_text(fx(g.centroid(foot)), "dwelling", 12, "#555"))
        body.append(_text((MARGIN, height - 12), "Dimensions in metres, clear between walls.  "
                          "~ and orange: assumed, not measured.", 11, "#666", "start"))
        out[fkey] = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.0f}" height="{height:.0f}" '
                     f'viewBox="0 0 {width:.0f} {height:.0f}">\n<rect width="100%" height="100%" fill="#fff"/>\n'
                     + "\n".join(body) + "\n</svg>\n")
    return out
