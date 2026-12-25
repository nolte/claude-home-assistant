"""Command line: validate, plan, generate, check, schema."""

import argparse
import json
import os
import sys

from . import check as checker
from . import description, generate, plan


def _load(path):
    try:
        model = description.load(path)
    except (OSError, ValueError) as exc:
        print(f"cannot read {path}: {exc}", file=sys.stderr)
        return None
    if model.errors:
        print(f"{path} is not a valid description:", file=sys.stderr)
        print(description.format_errors(model.errors), file=sys.stderr)
        return None
    return model


def _stem(path):
    name = os.path.basename(path)
    return name[:-5] if name.endswith(".json") else name


def main(argv=None):
    parser = argparse.ArgumentParser(prog="home3d", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name, text in (("validate", "check a description against the format"),
                       ("plan", "draw one SVG plan per floor"),
                       ("generate", "write the .glb for a description")):
        cmd = sub.add_parser(name, help=text)
        cmd.add_argument("description")
        if name != "validate":
            cmd.add_argument("-o", "--out", help="output directory (default: next to the description)")
    cmd = sub.add_parser("check", help="check a .glb against the model spec")
    cmd.add_argument("glb")
    cmd.add_argument("--json", action="store_true", help="print the report as JSON")
    cmd.add_argument("--report", help="also write the Markdown report to this file")
    cmd.add_argument("--no-validator", action="store_true", help="do not run the Khronos validator")
    sub.add_parser("schema", help="print the JSON Schema of the description format")
    args = parser.parse_args(argv)

    if args.command == "schema":
        print(json.dumps(description.json_schema(), indent=2))
        return 0
    if args.command == "check":
        try:
            report = checker.check(args.glb, "off" if args.no_validator else "auto")
        except OSError as exc:
            print(f"cannot read {args.glb}: {exc}", file=sys.stderr)
            return 2
        text = checker.render(report)
        if args.report:
            with open(args.report, "w", encoding="utf-8") as handle:
                handle.write(text)
        print(json.dumps(report, indent=2) if args.json else text)
        return 0 if report["ok"] else 1

    model = _load(args.description)
    if model is None:
        return 2
    if args.command == "validate":
        assumed = model.doc["assumed"]
        print(f"valid: {model.kind} '{model.doc['name']}', {len(model.floors)} floor(s), "
              f"{len(model.rooms)} room(s), {len(model.walls)} wall(s), "
              f"{len(model.openings)} opening(s), {len(assumed)} assumed value(s)")
        return 0
    out = args.out or os.path.dirname(os.path.abspath(args.description))
    os.makedirs(out, exist_ok=True)
    stem = _stem(args.description)
    if args.command == "plan":
        for floor, svg in plan.draw(model).items():
            path = os.path.join(out, f"{stem}.{floor}.plan.svg")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(svg)
            print(path)
        return 0
    if not model.rooms:
        print(f"{args.description} describes no room yet; there is nothing to generate",
              file=sys.stderr)
        return 2
    data, stats, warnings = generate.generate(model)
    path = os.path.join(out, stem + ".glb")
    with open(path, "wb") as handle:
        handle.write(data)
    print(path)
    for name, value in stats.items():
        print(f"  {name}: {value}")
    for warning in warnings:
        print(f"  warning: {warning}")
    if model.has_identifiers():
        print("  note: the model carries Home Assistant identifiers; a file under /local/ is "
              "served without authentication")
    return 0
