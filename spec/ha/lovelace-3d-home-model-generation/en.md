# HA Dashboard: 3D Home Model Generation (Interview, Generator, Checker)

Status: draft

## Context

`ha/lovelace-3d-home-model` defines what a model file for the 3D home view must look like. It does not say how a user gets one. Modelling a dwelling in a 3D tool and exporting it with the right node names and metadata is work few Home Assistant users will do; without a practical way to produce a conforming file, the view has nothing to show.

This spec defines that way: a **skill** that interviews the user about their dwelling and their garden, records the answers in a plain **description file** (`ha/lovelace-3d-home-description`), and has a deterministic **generator** turn that description into conforming `.glb` files — one for the dwelling, one for the garden — which a **checker** verifies before they are handed over. The description, not the conversation, is the source of truth: the user can read it, correct a number, and regenerate.

Plants are part of the picture on purpose. A user who manages plants in Home Assistant — with the built-in plant monitor or with a plant-management integration such as Kamerplanter — wants to see each plant where it stands, with its state. In Kamerplanter's integration a plant and a growing location are each a device with several sensor entities (observed in `kamerplanter-ha`, `custom_components/kamerplanter/sensor.py`: `PlantPhaseSensor`, `PlantDaysUntilWateringSensor`, `LocationActivePlantCountSensor`, read 2026-12-25); the model binds one entity per plant and per bed, and the card reaches the rest through that entity's device.

Where the content comes from: the target format is `ha/lovelace-3d-home-model`. That a `.glb` can be written without a 3D library was established by a trial on 2026-12-25: a 40-line Python script using only `json` and `struct` wrote a one-box model with the required metadata; three.js 0.188.0 loaded it with node names and `extras` intact, and the Khronos glTF Validator (npm package `gltf-validator`, 2.0.0-dev.3.10) reported no errors, warnings, or infos (`[R3]`). The Home Assistant facts — the `plant` domain, valve and cover positions, the unauthenticated `/local/` path — were read from the official docs (`[R4]`–`[R6]`). The interview and the geometry simplifications are **design decisions of this spec**; generator and checker exist in `scripts/home3d/` and are run by `tests/home3d/` on two made-up examples — a house with two floors and a garden —, whose models pass the checker and the Khronos glTF Validator (run 2026-12-25). One real dwelling was run on 2026-12-26: an attic flat of seven rooms and a balcony, first through the interview, then from a scanned building plan the user supplied (one PDF page, scale 1:100). The interview placed the rooms wrongly several times; the plan settled the layout, its description validated, and its model passed the checker and the Khronos glTF Validator. The plan was read by the skill's model, not by a script. That is one run on one plan: how reliably other plans are read is not established, and no garden, no stair, and no second floor of a real dwelling was run.

Boundaries: the format of the description belongs to `ha/lovelace-3d-home-description`; the structure of the output file belongs to `ha/lovelace-3d-home-model`; how the card shows it to `ha/lovelace-3d-home-view`. The general interview method for requirements belongs to the portfolio's requirements-elicitation spec; this spec fixes only what a dwelling interview must ask and record. Skill authoring rules (frontmatter, layout, review) belong to the portfolio's skill-management spec.

Readers: the author of the skill and its scripts, reviewers who judge them against the acceptance criteria, and authors of other producers who want to write the same description format.

Quality scale marker: model generation is **not part of the HA quality scale**.

## Goals

- Let a user without 3D-modelling skills get a conforming model of their dwelling and their garden from a conversation
- Keep the user's answers in a readable description file that survives the conversation and regenerates the model exactly
- Produce files that need no rework: `structured` by default, `bound` when the user provides identifiers
- Show plants, beds, and irrigation points as elements of their own, bindable to the entities that describe them
- Let a user who holds a floor plan hand it over and get the model from it, with questions only about what the plan does not show
- Never present a guess as a measurement: every assumed dimension is marked, in the description and in the report
- Prove the output: each file is checked against the model spec, and what was not checked is said

## Non-Goals

- A general 3D modelling tool or a floor-plan editor
- Importing floor plans from CAD or BIM files, and reading a plan by image processing — a plan the user supplies as an image or PDF is read by the skill itself (§H)
- Photorealism: textures, detailed furniture, botanical accuracy
- Curved walls, sloped terrain, and split levels — outside the first description format
- Reading the user's Home Assistant instance directly — the skill works from what the user provides
- Writing the dashboard — the skill hands over a configuration snippet and stops
- The card itself and its editor

## Requirements

### A. Artefacts of one run

- **MUST** produce, per model kind requested, a **description file** (`<name>.dwelling.json`, `<name>.garden.json`) and the `.glb` generated from it — the garden always as its own pair, never merged into the dwelling (`ha/lovelace-3d-home-model` §J)
- **MUST** produce a **check report** per `.glb` (§E) and a **plan drawing** per floor (§C) as SVG
- **MUST** produce a configuration snippet for the card of `ha/lovelace-3d-home-view` that references the generated files — `model` for one file, `models` for a dwelling with its garden
- **MUST** write all artefacts into one directory the user names, and **MUST NOT** write into a Home Assistant configuration directory unless the user names it
- **MUST** treat the description as the source of truth: the `.glb` is never edited by hand or by the skill, it is regenerated
- **MUST** generate deterministically: the same description and the same generator version yield a byte-identical `.glb`, so a re-run changes the file only where the description changed

### B. Description

The description format is owned by `ha/lovelace-3d-home-description`; this spec only says how the skill and its scripts use it.

- **MUST** write and read descriptions in exactly that format; the interview writes nothing the format does not define, and the generator reads nothing else
- **MUST** validate every description against that spec's schema and its rules beyond the schema before generating, and reject an invalid one with the collection, key, and field of each violation
- **MUST** keep every `key` once a `.glb` was handed over, so node names — and with them the card's placements — survive regeneration
- **MUST** record under `assumed` every value the user did not measure, as that spec defines it

### C. Interview

- **MUST** capture the description through an interview in the user's language — for rooms and openings alternatively from a floor plan the user supplies (§H) —, one question at a time, and write the description file after every confirmed step so an interrupted interview resumes from the file
- **MUST** start by settling scope — dwelling, garden, or both, and which floors — and **MUST** offer to begin with one floor or one part and extend later
- **MUST** ask in this order, skipping what does not apply: reference point and compass direction; floors; per floor the rooms with shape, clear dimensions, and how they adjoin; heights; per room the doors, windows, and their blinds; stairs; fixed furniture, only if the user wants it; beds and plants; anchors for lamps, sensors, and irrigation; Home Assistant identifiers
- **MUST**, for a garden, ask in this order: plot outline and reference corner; where the dwelling stands on it; the zones and their surfaces; fences, hedges, walls, and gates; beds, pots, and plants; water outlets and sensor positions; outbuildings
- **MUST** ask for adjacency in the user's terms ("the kitchen is east of the living room and shares its wall") and compute coordinates itself; the user is never asked for coordinates
- **MUST** accept "I don't know" and "roughly": the value is taken from the defaults or from the user's estimate and recorded under `assumed`; the skill **MUST NOT** invent a dimension silently and **MUST NOT** present an assumed value as measured
- **MUST** show, after each floor and each garden, the **plan drawing**: a top-down SVG generated from the description, with room names, clear dimensions, areas, and openings, assumed values visibly marked. The user confirms the drawing or corrects it before any `.glb` is generated
- **MUST** point out what does not add up — rooms that overlap, a gap between rooms that no wall explains, a floor whose rooms do not fill the stated outer dimensions, an opening wider than its wall — and resolve it with the user instead of adjusting numbers on its own
- **MUST** ask for plants in a way that suits a plant-management user: per plant or per uniform group its location (room, bed, or pot), a form from the catalogue, and a rough height and spread; a species name is optional and never required
- **MUST** ask for Home Assistant identifiers last and as optional, after stating that a model with identifiers reveals which entities exist and where, and that a file under Home Assistant's `www` directory is served at `/local/` without authentication [R6]
- **MUST NOT** guess an identifier. An `area_id`, `floor_id`, or `entity_id` enters the description only when the user gave it or it was read from material the user supplied for the purpose
- **SHOULD** offer, where the user manages plants in Home Assistant, to bind each plant and bed to the one entity that stands for it

### D. Generator

- **MUST** be a script shipped with the skill that reads one description and writes one `.glb`, with no network access and no interactive input; the conversation never writes geometry
- **MUST** depend on nothing beyond the standard library of its runtime — a `.glb` is a JSON chunk plus a binary buffer, and writing it needs no 3D library [R3]
- **MUST** write files that conform to `ha/lovelace-3d-home-model` at the level `structured`, or `bound` when every floor carries `floor_id` and every room `area_id`, and claim exactly that level
- **MUST** build each wall segment as a closed solid assembled from boxes around its openings — the wall beside an opening, the lintel above it, the parapet below a window — so openings are cut without boolean geometry operations
- **MUST** split walls at every corner and junction, set each wall's origin and local `X` as the model spec requires, and hang each door, window, gate, and cover below its wall with a complete `motion` object derived from `operation`, `hinge`, and `opens_into`
- **MUST** emit one `slab` per room, a `ceiling` per dwelling room unless `ceiling: false`, a `cover` for every opening that has one, and anchors without geometry
- **MUST** build furniture, beds, and plants from a fixed catalogue of stylised low-polygon shapes scaled to the stated size: one shape for every furniture type of `ha/lovelace-3d-home-description` §G and for every plant form and bed type of `ha/lovelace-3d-home-model` §E
- **MUST** emit a plant with `count` greater than one as one node holding that many copies in the row `ha/lovelace-3d-home-description` §H defines, and let plants of equal form and size share one mesh
- **MUST** use untextured materials with flat colours — one per surface kind — so a generated file carries no images
- **MUST** write `kind`, `origin`, `north_offset_deg`, the conformance level, and, for a garden, `dwelling` into `asset.extras.ha_home`
- **MUST** report the six budget quantities of `ha/lovelace-3d-home-model` §H for every file it writes
- **MAY** leave the file uncompressed; the model spec does not require compression

### E. Checker

- **MUST** be a script shipped with the skill that reads a `.glb` and reports, rule by rule, whether it meets `ha/lovelace-3d-home-model`: every rule a program can decide from the JSON chunk as passed or failed, every other rule as **unchecked** with the reason
- **MUST** check at least: container and scene, root node and `kind`, the extension allowlist, the hierarchy, name pattern and uniqueness, role metadata and its required keys, `motion` completeness, transforms of root, floor, and room nodes, absence of identifiers in a model claimed as shareable, the claimed conformance level, and the budget quantities
- **MUST** run the Khronos glTF Validator [R2] when it is available on the machine and include its result; when it is not, the report says the validator was **not run** — never that the file passed it
- **MUST** exit with a failure status when a checked rule fails, so the skill and a CI job can rely on it
- **MUST** work on any `.glb`, not only on generated ones, so a hand-modelled file can be checked with the same tool
- **MUST** treat the checked file as untrusted: a name or message taken from it enters the report as one printable line of bounded length, so the file cannot put headings or paragraphs of its own into the report, and the validator is **never** loaded from the working directory, so checking a file inside a foreign folder does not run that folder's code
- **MUST** be run by the skill on every generated file; a file whose check failed is not handed over as conforming, and the report always accompanies the file

### F. Handover

- **MUST** tell the user, in their language, what was produced and where, the conformance level each file reached, which rules were unchecked, and which dimensions are assumed
- **MUST** explain how to make the files available to Home Assistant and repeat the `/local/` warning when a file carries identifiers
- **MUST** state plainly when no card that displays the model is available to the user, instead of implying the model can be used at once
- **MUST** explain how to change the model later: edit the description or resume the interview, then regenerate — keys stay, so placements in the card stay valid
- **SHOULD** offer a way to look at the result without Home Assistant; which viewer that is, is an open question

### G. Shape of the skill

- **MUST** be delivered as a skill, not as an agent: the interview is a dialogue with a confirmation after every step, and the result is a set of files on disk
- **MUST** be resumable from the description file alone, without any state from an earlier conversation
- **MUST** keep generator and checker usable without the skill, from a command line, so a user or a CI job can regenerate and check after editing a description by hand
- **MUST** ship the JSON Schema of `ha/lovelace-3d-home-description` and validate every description against it before generating
- **MUST** carry tests that run generator and checker on example descriptions — at least one dwelling with two floors, one garden with a dwelling pose, and one description that must be rejected

### H. Starting from a floor plan

A user who holds a floor plan — a scan, a photo, a PDF — need not be asked for what is printed on it. Reading the plan replaces the room and opening questions of §C; every other rule of §C stays in force.

- **MUST** accept a floor plan the user supplies as an image or a PDF as the starting material, and **MUST** offer this path when settling scope
- **MUST** read the plan itself: the skill looks at the sheet. No script, no image-processing dependency, and no network service takes part, and the plan **MUST NOT** be sent anywhere
- **MUST**, where the sheet shows more than one dwelling or floor, establish which one is meant — from a marking on the sheet or by asking — before reading dimensions
- **MUST** draft from the plan in one pass: the rooms with their outlines, the wall thicknesses as the gaps between them, doors, windows, and a balcony or terrace, written into the description in the format of §B
- **MUST** take a dimension printed on the plan as measured, and list every value taken from the drawing by scale — a position, a depth without a printed figure — under `assumed` as `estimate`
- **MUST** check the draft against the plan's own figures before showing it: where a printed room area and the area of the drafted outline differ by more than 5 %, or printed dimensions do not add up to a wall that runs straight, the difference is named to the user
- **MUST** keep the plan's handedness: the draft may be turned against the sheet, never mirrored, and the skill says how it is turned
- **MUST** show the plan drawing of §C and have it confirmed: the steps `rooms` and `openings` stay `open`, and the floor stays out of `plans_confirmed`, until the user confirms
- **MUST** ask only for what the plan does not show — what a room is used as where the plan only numbers it, heights, what was rebuilt since the plan was drawn — and then continue with the remaining steps of §C in their order
- **MUST** name what the plan shows and the description format cannot express — for example sloped ceilings, exterior walls of differing thickness, a chimney — instead of dropping it silently
- **MUST**, where the plan contradicts what the user said, name the contradiction and ask; neither source wins silently
- **MUST NOT** copy names of persons, an address, or a land-register reference from the plan into the description; `note` records the kind of plan, its scale, and its year
- **MUST NOT** copy the plan into the output directory unless the user asks for it
- **MAY** combine both paths: a plan for one floor and the interview for another, or the interview for a room the plan does not cover

## Acceptance Criteria

These criteria roll several requirements together; every requirement above stays normative on its own.

- [ ] One run yields, per kind, a description file, a `.glb`, a check report, plan drawings, and a card configuration snippet, in a directory the user named; the garden is its own pair of files (§A)
- [ ] Regenerating from an unchanged description yields a byte-identical `.glb` (§A)
- [ ] Descriptions are written and read only in the format of `ha/lovelace-3d-home-description`, and an invalid one is rejected with collection, key, and field (§B)
- [ ] Keys stay unchanged once a `.glb` was handed over (§B)
- [ ] Every value the user did not measure is recorded under `assumed` (§B, §C)
- [ ] The interview asks one question at a time in the prescribed order, never asks for coordinates, and resumes from the description file (§C)
- [ ] The user confirms a plan drawing per floor and per garden before a `.glb` is generated, with assumed values marked (§C)
- [ ] Inconsistencies are raised with the user, not silently corrected (§C)
- [ ] Identifiers are asked for last, after the privacy statement, and none is guessed (§C)
- [ ] The generator runs without network and without dependencies beyond its runtime's standard library (§D)
- [ ] Generated files conform to the model spec at the level they claim: walls split per segment with openings assembled from boxes, complete `motion` objects, one slab per room, plants and beds from the catalogue, no images (§D)
- [ ] The six budget quantities are reported for every file (§D)
- [ ] The checker reports each rule as passed, failed, or unchecked, exits with failure on a failed rule, and works on files it did not generate (§E)
- [ ] Text from a checked file reaches the report only as one bounded line, and the validator is not loaded from the working directory (§E)
- [ ] The Khronos validator's result is included when it ran and reported as not run when it did not (§E)
- [ ] No file with a failed check is handed over as conforming (§E)
- [ ] The handover names files, levels, unchecked rules, assumed dimensions, the `/local/` warning where it applies, and whether a card is available (§F)
- [ ] Generator and checker run from a command line without the skill, a description schema exists, and the example descriptions are covered by tests (§G)
- [ ] A supplied floor plan is read by the skill without script, service, or upload; printed dimensions count as measured and scaled values as `estimate`; the draft is never mirrored, is checked against the plan's printed figures, and is confirmed as a plan drawing before a `.glb` is generated (§H)
- [ ] From a plan the skill asks only what the plan does not show, names what the format cannot express and what contradicts the user, and copies no personal data from the sheet (§H)
- [ ] Quality scale marker: not part of the HA quality scale

## References

- Sources retrieved 2026-12-25.
- [R1] Khronos Group — glTF 2.0 Specification (binary container, chunks, accessors) (P): <https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html>
- [R2] Khronos Group — glTF Validator, also published as the npm package `gltf-validator` (P): <https://github.com/KhronosGroup/glTF-Validator>
- [R3] Trial run for this spec, 2026-12-25, Python 3 standard library, Node 22, three.js 0.188.0, `gltf-validator` 2.0.0-dev.3.10 — not kept in the repository: a script using `json` and `struct` wrote a 1 012-byte `.glb` with one wall box and the model metadata; `GLTFLoader.parse` returned the nodes `home`, `floor_ground`, `wall_test` with their `extras`; the validator reported 0 errors, 0 warnings, 0 infos
- [R4] Home Assistant — Plant monitor integration (`source/_integrations/plant.markdown`, domain `plant`) (P): <https://www.home-assistant.io/integrations/plant/>
- [R5] Home Assistant Developer Docs — Valve entity and Cover entity (positions: 0 closed, 100 open) (P): <https://developers.home-assistant.io/docs/core/entity/valve/>, <https://developers.home-assistant.io/docs/core/entity/cover/>
- [R6] Home Assistant — HTTP integration, "Hosting files" (`/local/` without authentication) (P): <https://www.home-assistant.io/integrations/http/>
- `ha/lovelace-3d-home-description`
- `ha/lovelace-3d-home-devices`
- `ha/lovelace-3d-home-model`
- `ha/lovelace-3d-home-view`
- `ha/upstream-docs-verification`

## Open Questions

- **One real dwelling only**: One flat was run, by interview and from a plan (Context). A garden, a stair, and a dwelling of several floors were never run on a real case; the open points of the format itself are tracked in `ha/lovelace-3d-home-description`.
- **Preview without the card**: §F wants a way to look at the result without Home Assistant. Whether that is a small standalone viewer page shipped with the skill, an existing viewer the user is pointed to, or only the plan drawing was not decided.
- **Reading Home Assistant data**: Identifiers come from the user. Whether the skill may read them from an export or through an available Home Assistant connection, and how that fits the rule of not touching the instance, is undecided.
- **Reliability of plan reading**: §H rests on one scanned plan. How often a dimension is misread, and how a hand sketch or a photo taken at an angle fares, is unknown and would be established by reading plans of dwellings whose measurements are known. The 5 % threshold for areas is a choice of this spec; printed areas of older plans carry deductions — plaster, sloped ceilings, a balcony counted in part — that exceed it without any reading error.
- **CAD and BIM import**: Reading a plan from a CAD or BIM file was not investigated.
- **Plant appearance over time**: A plant is generated at one size. Regenerating as plants grow is possible but manual; a binding to growth phases is tracked in `ha/lovelace-3d-home-model`.
- **Runtime of the scripts**: The scripts in `scripts/home3d/` are written in Python on its standard library — on which the choice of JSON for the description rests — and their tests in `tests/home3d/` run through `task test`. They were run on Python 3.13, 3.14, and 3.15; the minimum version below that is not established, and would be by running the tests on older interpreters.
- **Plugin placement**: Which plugin of the planned three-plugin split carries the skill — it serves end users, but builds on the dashboard specs — is undecided.
