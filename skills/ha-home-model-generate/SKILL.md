---
name: ha-home-model-generate
description: "Generates the .glb 3D home model from one finished description file (<name>.dwelling.json / <name>.garden.json) with the plugin's deterministic generator, checks the result, and hands it over. Validates the description, refuses to generate while a floor's plan drawing is unconfirmed, runs the checker on the generated file, and reports the six budget quantities, the conformance level, warnings, unchecked rules, assumed dimensions, and whether the Khronos validator actually ran. Explains where the file goes, the /local/ warning for models with identifiers, and how to open the model in third-party viewers. Never edits a .glb; fixes go into the description. Activate on \"generate the 3D model from my description\", \"regenerate the model\", or equivalent German requests. Do not activate for capturing or correcting the description (ha-home-describe) or for checking a .glb that was not just generated (ha-home-model-check)."
tags: [home-assistant, lovelace, 3d-model, gltf, generation]
phase: build
summary: "Generates the .glb 3D home model from a confirmed description file, checks it, and hands it over with budget, conformance level, unchecked rules, and validator status."
summary_de: "Erzeugt das .glb-3D-Modell aus einer bestätigten Beschreibungsdatei, prüft es und übergibt es mit Budget, Konformitätsstufe, ungeprüften Regeln und Validator-Status."
use_when:
  - "you have a finished home or garden description and want the .glb model"
  - "you changed the description and want the model regenerated"
dont_use_when:
  - situation: "The description is missing, incomplete, or a plan is unconfirmed"
    alternative: ha-home-describe
  - situation: "You want an existing or hand-modelled .glb checked"
    alternative: ha-home-model-check
  - situation: "You want the whole path planned, dwelling and garden"
    alternative: ha-home-solution
see_also:
  - ha-home-describe
  - ha-home-model-check
  - ha-home-solution
  - ha-home-model-reviewer
---

# HA Home Model Generate

Spec: `spec/claude/ha-home-model-generate/en.md` (EN canonical) / `spec/claude/ha-home-model-generate/de.md` (DE translation).

Contract: `spec/ha/lovelace-3d-home-model-generation/en.md` §A, §D, §E, §F. Target format: `spec/ha/lovelace-3d-home-model/en.md`. Source format: `spec/ha/lovelace-3d-home-description/en.md`.

## Why this is a skill, not an agent

- **Human-visible handover** — the result is a report the user must read and act on: assumed dimensions, unchecked rules, the privacy warning, what cannot be used yet.
- **Mid-flow gate** — an unconfirmed plan or a failed check stops the run and hands the decision back to the user.
- **Thin and bounded** — three commands and a report; there is no read volume to isolate.
- Counter-dimension considered: a deterministic generate-and-check run would fit an agent's fire-and-forget shape, but the generation spec (§G) fixes skill form and the handover belongs in the user's context; skill wins.

## When this skill activates

Use it to turn **one** description into its `.glb`, for the first time or after the description changed.

## When NOT to activate

- no description, an interview still open, a plan unconfirmed, a number to correct → `ha-home-describe`
- a `.glb` from elsewhere (a modelling tool, an older run) → `ha-home-model-check`
- copying files into a Home Assistant instance or writing a dashboard → out of scope; this skill explains and stops

## Hard rules

1. **One description, one model, one run.** Dwelling and garden are generated separately, never merged.
2. **Never write geometry and never edit a `.glb`.** Only the shipped generator writes the file. Every fix goes into the description, then regenerate.
3. **Validate first.** A description `validate` rejects is not generated; relay each `<collection>.<key>.<field>` error.
4. **No model without confirmed plans.** The generator ignores `progress` and would run anyway — this skill is the gate. Generate only when every floor key is in `progress.plans_confirmed` and the description has rooms; otherwise name the missing floors and point to `ha-home-describe`.
5. **Check every generated file.** A file with a failed rule is not handed over as conforming, and the report always accompanies the file.
6. **Report what was not proven.** Unchecked rules stay unchecked, and a validator that did not run is "not run" — never a pass.
7. **Write only where the user said.** All artifacts go into one directory the user names; never into a Home Assistant configuration directory unless the user names it.
8. **Do not promise a dashboard.** The card `home-3d-view` (`spec/ha/lovelace-3d-home-view/en.md`) is specified, not built. Say so in every handover.
9. **No Home Assistant facts from memory** — only what the cited specs and `docs/en/use-cases/3d-home-dashboard.md` state.

## Inputs

| Field | Required | Default | Notes |
| --- | --- | --- | --- |
| `description` | yes | — | `<name>.dwelling.json` or `<name>.garden.json` |
| `output_dir` | no | the description's directory, stated | where the `.glb` and the report go |

## Tooling

The generator and checker are a Python standard-library package two levels above this skill's base directory: `<skill base dir>/../../scripts/home3d`. They run without the skill, so a user or a CI job can repeat every step.

```bash
python3 <plugin root>/scripts/home3d validate <description.json>
python3 <plugin root>/scripts/home3d generate <description.json> -o <output_dir>
python3 <plugin root>/scripts/home3d check <output_dir>/<stem>.glb --report <output_dir>/<stem>.check.md
```

`generate` writes `<stem>.glb` and prints the six budget quantities, the conformance level, warnings, and a note when the model carries identifiers; the same description yields a byte-identical file. `check` exits 1 when a checked rule fails.

## Workflow

### 1) Validate and gate

Run `validate`. Then read `progress.plans_confirmed` and compare it with `floors`. On a rejected description, an unconfirmed floor, or a description without rooms: report and stop (rules 3 and 4).

### 2) Generate

Run `generate`. Keep its output for the report.

### 3) Check

Run `check` with `--report`. Exit 1 → list the failed rules, say that the file is not conforming, and route the fix to the description. Do not hand the file over as usable.

### 4) Hand over (generation spec §F), in the user's language

- **What and where** — description, `.glb`, check report, plan drawings, with paths.
- **Level** — the claimed conformance level and the level the checked rules support (`structured` without identifiers; `bound` only when every floor carries `floor_id` and every room `area_id`).
- **Budget** — the six quantities against the provisional budget of the model spec §H; for a dwelling shown together with its garden the budget applies to the sum.
- **Not checked** — every unchecked rule with its reason, and the Khronos validator's status exactly as reported. When it says not run, say that the model spec §I requires that validator to pass and that this was not established.
- **Assumed** — every entry of the description's `assumed`, as default or estimate.
- **Identifiers** — when the file carries any: it reveals which entities exist and where, and a file under Home Assistant's `www` folder is served at `/local/` without authentication. Offer regenerating without identifiers.
- **Getting it into Home Assistant** — the `.glb` goes into the `www` folder of the configuration and is then reachable under `/local/…`. Add the card snippet of the generation spec §A (`model` for one file, `models` for a dwelling with its garden, per the view spec §N) and label it as prepared for a card that does not exist yet.
- **Looking at it now** — a `.glb` is a standard glTF 2.0 file. Name the open-source tools of `docs/en/use-cases/3d-home-dashboard.md` ("Testing and opening the model yourself"): glTF Viewer, three.js editor, Khronos glTF Validator and Sample Viewer, Blender, F3D, glTF Transform CLI. For a model with identifiers recommend the local ones (Blender, F3D, command line).
- **Changing it later** — edit the description or resume `ha-home-describe`, then regenerate; keys stay, so node names stay.

### 5) Stop

Mention `ha-home-model-reviewer` as an optional, separately triggered independent review. Never dispatch it as a step of this run and never wait for its verdict.

## Boundaries

- Capturing or correcting the description, plan confirmation → `ha-home-describe`
- Checking a `.glb` this run did not generate → `ha-home-model-check`
- Independent review → `ha-home-model-reviewer` (optional, outside this run)
- Building the card → not available; a future `ha-lovelace-solution` task
- Copying into a live Home Assistant instance → out of scope
