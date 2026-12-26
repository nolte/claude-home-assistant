---
name: ha-home-describe
description: "Interviews the user about one dwelling or one garden — or reads a floor plan they supply as an image or PDF — and writes the result into a description file (<name>.dwelling.json / <name>.garden.json) per spec/ha/lovelace-3d-home-description — the single source a 3D home model is generated from. One question at a time in a fixed step order, never asks for coordinates (it computes outlines from lengths and neighbours), marks every defaulted or estimated value as assumed, validates after each step, and gets a plan drawing confirmed per floor. Home Assistant identifiers come last, optional, never guessed. Resumes from the file itself. Activate on \"describe my flat for the 3D dashboard\", \"here is my floor plan, build the model from it\", \"continue the home interview\", \"add the upper floor to my home description\", or equivalent German requests. Do not activate for generating the .glb (ha-home-model-generate), checking a .glb (ha-home-model-check), or when the user has not decided between dwelling, garden, or both (ha-home-solution)."
tags: [home-assistant, lovelace, 3d-model, interview, description]
phase: design
summary: "Interviews the user about a dwelling or garden and writes the validated description file a 3D home model is generated from, with a confirmed plan drawing per floor."
summary_de: "Interviewt zu Wohnung oder Garten und schreibt die validierte Beschreibungsdatei, aus der das 3D-Modell erzeugt wird — mit bestätigter Planzeichnung pro Geschoss."
use_when:
  - "you want to describe your flat, house, or garden so a 3D model can be generated from it"
  - "you have a floor plan as an image or PDF and want the description drafted from it"
  - "you want to continue an interrupted home interview"
  - "you want to add a floor, a room, plants, or identifiers to an existing description"
dont_use_when:
  - situation: "The description is complete and every plan is confirmed"
    alternative: ha-home-model-generate
  - situation: "You have a .glb and want it checked"
    alternative: ha-home-model-check
  - situation: "You want the whole path planned, dwelling and garden"
    alternative: ha-home-solution
see_also:
  - ha-home-model-generate
  - ha-home-model-check
  - ha-home-solution
  - ha-home-model-reviewer
resumable: true
---

# HA Home Describe

Spec: `spec/claude/ha-home-describe/en.md` (EN canonical) / `spec/claude/ha-home-describe/de.md` (DE translation).

Contract: `spec/ha/lovelace-3d-home-model-generation/en.md` §B, §C, §G (the interview), §H (starting from a floor plan) and `spec/ha/lovelace-3d-home-description/en.md` (the file format: every key, default, and validity rule). Read both before the first question; this skill does not restate them.

## Why this is a skill, not an agent

- **Dialogue with a confirmation after every step** — the generation spec (§G) requires skill form: one question at a time, each step confirmed, each plan drawing approved by the user.
- **The user's knowledge is the input** — nothing can be researched or inferred; an isolated agent context has nothing to work on.
- **State lives in the file** — the description on disk is the checkpoint, so no agent-side state or context protection is needed.
- Counter-dimension considered: computing outlines and running the tooling is mechanical and could be isolated, but every computed value goes straight back to the user as a plan to confirm; skill wins.

## When this skill activates

Use it to capture or extend **one** description — one dwelling or one garden — through an interview, or to resume one.

## When NOT to activate

- a complete description with confirmed plans → `ha-home-model-generate`
- checking a `.glb` → `ha-home-model-check`
- "house and garden, where do I start" → `ha-home-solution`
- importing a floor plan from a CAD or BIM file → not supported (open question of the generation spec)

## Hard rules

1. **One kind, one file, one run.** A dwelling and its garden are two files and two runs. Offer to begin with one floor or one part and extend later.
2. **One question at a time, in the interview language.** Record the language in `progress.language`. Keys and enumeration values stay English; `name`, `label`, `species`, `origin`, `note` are the user's words.
3. **Fixed step order.** Dwelling: `scope`, `reference`, `floors`, `rooms`, `heights`, `openings`, `stairs`, `furniture`, `plants`, `anchors`, `bindings`. Garden: `scope`, `plot`, `dwelling`, `zones`, `boundaries`, `plants`, `anchors`, `outbuildings`, `bindings`. Skip what does not apply; never reorder. The validator rejects any other step name.
4. **Never ask for coordinates.** Ask for clear lengths, neighbours ("east of the living room, shares its wall"), "which wall", and distances from a corner; compute `outline`, `at`, `edge`, and `offset` yourself.
5. **No silent numbers.** "I don't know" takes the default of the description spec §J, "roughly" takes the user's estimate; both are recorded under `assumed` (`default` / `estimate`) and named as assumed whenever shown. Never present an assumed value as measured.
6. **Write after every confirmed step, then validate.** Set the step to `confirmed`, the next to `open`, write the file, run `validate`. Relay every reported `<collection>.<key>.<field>` error and resolve it with the user.
7. **Contradictions go back to the user.** Overlapping rooms, a gap no wall explains, rooms that do not fill the stated outer dimensions, an opening wider than its wall: ask, never adjust numbers on your own.
8. **Plan before model.** After each floor (and each garden) run `plan`, show the drawing, and get it confirmed or corrected; only then add the floor key to `progress.plans_confirmed`. Remove a floor from that list whenever one of its rooms, walls, or openings changes.
9. **Identifiers last, optional, never guessed.** Before asking for any `floor_id`, `area_id`, or `entity_id`, state that a file carrying them reveals which entities exist and where, and that files under Home Assistant's `www` folder are served at `/local/` without authentication. Accept an identifier only when the user gave it or it was read from material the user supplied for that purpose. This skill does not read a Home Assistant instance.
10. **Keys are permanent.** Once a `.glb` generated from the file was handed over, never rename or reuse a `key`.
11. **A floor plan replaces questions, not confirmation.** When the user supplies a plan (image or PDF), follow the generation spec §H: read it yourself — no script, no service, never send it anywhere, never copy it into `target_dir` unasked — and draft rooms and openings in one pass. Printed dimensions count as measured; anything taken from the drawing by scale is `estimate`. Never mirror the plan, and say how the drawing is turned against the sheet. Copy no names of persons and no address from the sheet.
12. **Stay inside the format.** Write nothing the description spec does not define — the validator rejects unknown keys — and no Home Assistant fact beyond what the cited specs state.

## Inputs

| Field | Required | Default | Notes |
| --- | --- | --- | --- |
| `kind` | yes | asked | `dwelling` or `garden` |
| `name` | yes | asked | display name; also the file stem |
| `target_dir` | yes | asked | where the description and plan drawings go; never a Home Assistant configuration directory unless the user names it |
| `description` | no | — | an existing file to resume or extend |

## Tooling

The plugin ships the validator and the plan drawing as a Python standard-library package two levels above this skill's base directory: `<skill base dir>/../../scripts/home3d`. Never reimplement them and never draw a plan by hand.

```bash
python3 <plugin root>/scripts/home3d validate <description.json>
python3 <plugin root>/scripts/home3d plan <description.json> -o <target_dir>
```

`validate` exits 0 with a one-line summary, or 2 with one error per line. `plan` writes `<stem>.<floor>.plan.svg` per floor. `python3 <plugin root>/scripts/home3d schema` prints the JSON Schema.

## Workflow

### 1) Start or resume

With an existing file: read it, run `validate`, and continue at the first step whose state is `open`; a step that is absent was not reached. Summarise in two or three sentences what is already recorded, including what is assumed. Without a file: settle `scope` (kind, name, which floors or parts now), then create it with `schema_version: 1`, an empty `assumed`, and `progress`.

### 1a) From a floor plan

Offer this path while settling `scope`. With a plan:

1. Read the whole sheet first. If it shows several dwellings or floors, establish which one is meant — from a marking or by asking.
2. Enlarge before reading figures: render a PDF page at high resolution and crop it into overlapping parts; small dimension figures are misread at page size.
3. Lay the rooms out in the plan's own frame from the printed dimension chains, with the printed wall thicknesses as the gaps, then turn the frame — never mirror it — into the description's coordinates. Locate each opening on its room edge from the drawing.
4. Compare each drafted room area with the printed one, and check that printed dimensions add up to walls that run straight. Name every difference above 5 % and every dimension you had to bend; older plans print areas with deductions (plaster, sloped ceilings, a balcony counted in part), so a difference is a question, not an error.
5. Write the description with `rooms` and `openings` as `open`, list scaled values as `estimate`, and put the kind of plan, its scale, and its year into `note`.
6. Run `validate` and `plan`, show the drawing, and report: how it is turned against the sheet, what the format could not express (sloped ceilings, exterior walls of differing thickness, a chimney), and where the plan contradicts what the user said.
7. Ask only what the plan does not show — room uses where the plan only numbers rooms, heights, later rebuilding — then continue at `heights` in the normal order.

### 2) Ask, compute, write, validate

Per step, ask what the generation spec §C lists for it and write the matching collection of the description spec:

| Dwelling step | Writes | Garden step | Writes |
| --- | --- | --- | --- |
| `reference` | `origin`, `north_offset_deg` | `plot` | `origin`, `north_offset_deg`, the ground floor |
| `floors` | `floors` | `dwelling` | `dwelling` (pose, footprint) |
| `rooms`, `heights` | `rooms`, floor and room `height` | `zones` | `rooms` with `surface` |
| `openings` | `openings` incl. `cover` | `boundaries` | `walls` (fence, hedge, wall), gates in `openings` |
| `stairs`, `furniture` | `stairs`, `furniture` | `outbuildings` | `furniture` |
| `plants`, `anchors` | `beds`, `plants`, `anchors` | `plants`, `anchors` | `beds`, `plants`, `anchors` |
| `bindings` | `floor_id`, `area_id`, `entity_id` | `bindings` | `area_id`, `entity_id` |

Outlines are the rooms' **inner faces**; walls follow from them (description spec §D, §E), so place neighbouring rooms apart by the wall between them and exterior rooms inward by the exterior wall. Where a wall thickness or a room dimension is itself a guess, list the affected `rooms.<key>.outline` as `estimate`. Furniture is asked only if the user wants it. For plants ask location, a form from the catalogue, and a rough height and spread; a species is optional.

### 3) Plan drawing

After the last room-shaping step of a floor, run `plan`, give the user the SVG path to open, and summarise it in words: rooms, clear dimensions, areas, openings, and every value marked `~` / orange as assumed. Confirmed → record the floor in `plans_confirmed`. Corrected → change the description, validate, redraw.

### 4) Hand off

When every step is `confirmed` or skipped and every floor is in `plans_confirmed`, report the file path, the assumed values, and whether the file carries identifiers, then point to `ha-home-model-generate`. This skill never generates a `.glb`.

## Gotchas

- **A dwelling file is not valid before its first floor exists** — until the `floors` step is confirmed `validate` reports `floors.level: exactly one floor must have level 0`. That one error is expected then; any other is real.
- **A valid file is not a complete one** — a description with a floor and no rooms validates. Validity never replaces the confirmed plan.
- **Derived wall names follow edge indices** — inserting a corner into an outline renumbers the edges behind it and renames their walls (open question of the description spec). After a handover, say so before reshaping a room.
- **Words mislead, a plan does not** — in the one real run the interview misplaced rooms several times over ambiguous words such as "wide" and "left"; fix direction terms early, draw a plan early, and ask for a floor plan before a long room dialogue.
- **Winding and spiral stairs** are recorded as their bounding straight flight and listed under `assumed`.

## Boundaries

- `.glb` generation, check report, handover → `ha-home-model-generate`
- Checking any `.glb`, also a hand-modelled one → `ha-home-model-check`
- Independent judgement of plausibility and privacy → `ha-home-model-reviewer` (optional, never a gate of this skill)
- The card `home-3d-view` → specified in `spec/ha/lovelace-3d-home-view/en.md`, not built

## Resumability

The description file is the only checkpoint (generation spec §G): `progress.steps` and `progress.plans_confirmed` carry the state, and no conversation state or `.resume/` record is needed. Re-invoking with the file continues at the first `open` step.
