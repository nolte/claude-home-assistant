# Skill: `ha-home-model-generate`

Status: draft

## Context

`scripts/home3d generate` turns a description into a `.glb`, and `check` verifies it. Run bare, the generator knows nothing about the interview: it ignores `progress` and would build a model from a description whose plans nobody confirmed. `ha/lovelace-3d-home-model-generation` §D–§F put a gate and a handover around it; this skill is that wrapper. Drafted 2026-12-25, not run in a real session.

## Scope

One description per run: validate, confirm the plan gate, generate, check, hand over.

## Goals

- Generate only from a valid description whose plans are all confirmed
- Report budget, conformance level, warnings, unchecked rules, and validator status as they are
- Hand the result over with what the user needs to know before the file goes near Home Assistant

## Non-Goals

- The interview, or any change to the description — `ha-home-describe`
- Checking a `.glb` that was not just generated — `ha-home-model-check`
- Copying files into Home Assistant or editing a dashboard

## Requirements

### Activation triggers

- **MUST** activate on "generate the 3D model from my description", "build the glb", "regenerate my home model", „erzeuge das 3D-Modell aus meiner Beschreibung"

### Inputs

- **MUST** capture `description`, the path of one description file
- **MAY** capture `target_dir`; default is the description's directory

### Pre-flight (in order, stop on first failure)

- **MUST** run `validate` and stop on any error, relaying it
- **MUST** stop and point to `ha-home-describe` when a floor is missing from `progress.plans_confirmed` or a step is open

### Generate and check

- **MUST** run `generate`, then `check` on the written file
- **MUST NOT** edit a `.glb`; a correction goes into the description and the model is regenerated
- **MUST** treat a failed checked rule as a stop: the file is not handed over as usable

### Handover

- **MUST** report the six budget quantities, the conformance level, every generator warning, the rules the checker left unchecked, and whether the Khronos validator ran; "not run" is never reported as a pass
- **MUST**, when the model carries identifiers, repeat that a file under `/local/` is served without authentication
- **MUST** state that the card `home-3d-view` is not built, mark any card configuration it shows as being for that unbuilt card, and name the viewers of the docs page for looking at the model

### Prohibitions

- **MUST NOT** change the description
- **MUST NOT** write into a Home Assistant configuration directory unless the user names it

## Acceptance criteria

- [ ] A description with an unconfirmed plan is not generated
- [ ] A failed checked rule stops the handover
- [ ] The report separates passed, failed, and unchecked rules and states whether the validator ran
- [ ] A model with identifiers triggers the `/local/` warning
- [ ] The handover says the card is not built

## Open questions

- **Never run**: The skill was not executed in a session; the tooling it wraps is tested, the wrapper is not.
- **Validator availability**: The Khronos validator runs only where Node.js resolves the npm package `gltf-validator`. Whether the skill should offer to install it was not decided.
