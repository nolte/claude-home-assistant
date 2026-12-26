# Skill: `ha-home-describe`

Status: draft

## Context

A 3D home model is generated from a description file (`ha/lovelace-3d-home-description`). Nobody writes that file by hand: it holds room outlines as coordinates, wall-relative offsets, and bookkeeping about assumed values. `ha/lovelace-3d-home-model-generation` §C specifies an interview that produces it; this skill is that interview, and §H of that spec lets it start from a floor plan the user supplies. It was drafted on 2026-12-25. Its procedure was followed once in a working session on 2026-12-26 for one real flat, by interview and from a plan; the skill was not run as a loaded plugin skill.

## Scope

One description — one dwelling or one garden — per run: created, extended, or resumed. The skill asks, computes coordinates, writes the file, validates it, and draws the plan per floor with `scripts/home3d`.

## Goals

- Capture a dwelling or garden through questions a resident can answer without a tape measure in every corner
- Keep measured, estimated, and defaulted values apart in the file and in everything shown
- Get every floor's plan drawing confirmed before a model is generated
- Resume from the description file alone

## Non-Goals

- Generating or checking a `.glb` — `ha-home-model-generate`, `ha-home-model-check`
- Deciding between dwelling, garden, or both — `ha-home-solution`
- Reading a Home Assistant instance, or importing a plan from a CAD or BIM file

## Requirements

### Activation triggers

- **MUST** activate on "describe my flat / house / garden for the 3D dashboard", "continue the home interview", "add the upper floor to my home description", „beschreibe meine Wohnung für das 3D-Dashboard", „mach mit dem Wohnungs-Interview weiter"

### Inputs

- **MUST** capture `kind` (`dwelling` or `garden`), `name`, and `target_dir`
- **MAY** capture `description`, an existing file to resume or extend

### Interview

- **MUST** follow `ha/lovelace-3d-home-model-generation` §C: one question at a time, in the user's language, in the step order of `ha/lovelace-3d-home-description` §J
- **MUST NOT** ask the user for coordinates; it computes outlines, positions, edges, and offsets from lengths, neighbours, and distances from a corner
- **MUST** record every defaulted or estimated value under `assumed` and name it as assumed whenever it is shown
- **MUST** write the file after every confirmed step and run `validate`; the one error a dwelling file shows before its first floor exists is expected until the `floors` step
- **MUST** return contradictions to the user instead of adjusting numbers
- **MUST** draw the plan with `plan` after each floor, get it confirmed, and only then list the floor in `progress.plans_confirmed`; a later change to a room, wall, or opening of that floor removes it again
- **MUST** ask for `floor_id`, `area_id`, and `entity_id` last, as optional, after stating that a file carrying them reveals which entities exist and that files under `/local/` are served without authentication; it **MUST NOT** guess an identifier

### Floor plan

- **MUST** offer, when settling scope, to start from a floor plan the user supplies as an image or PDF, and follow `ha/lovelace-3d-home-model-generation` §H when the user does
- **MUST** read the plan itself, without a script or a service, and **MUST NOT** send it anywhere or copy it into the target directory unasked
- **MUST** draft rooms and openings from the plan in one pass, take printed dimensions as measured, list scaled values under `assumed` as `estimate`, and never mirror the plan
- **MUST** name differences against the plan's printed figures, what the format cannot express, and contradictions to what the user said, and leave `rooms` and `openings` open until the user confirms the plan drawing
- **MUST NOT** copy names of persons or an address from the plan into the description

### Report

- **MUST** name the file path, the assumed values, and whether the file carries identifiers, and point to `ha-home-model-generate`

### Prohibitions

- **MUST NOT** generate a `.glb`
- **MUST NOT** rename or reuse a key once a model generated from the file was handed over
- **MUST NOT** write keys the description format does not define

## Acceptance criteria

- [ ] The interview asks one question at a time and never asks for a coordinate
- [ ] Every defaulted or estimated value appears under `assumed`
- [ ] The file validates after each step from `floors` on
- [ ] No floor is listed in `plans_confirmed` without the user having confirmed its drawing
- [ ] From a supplied floor plan the rooms and openings are drafted without asking for them, scaled values are listed as `estimate`, and nothing is generated before the user confirms the plan drawing
- [ ] Identifiers are asked last, after the `/local/` warning, and none is guessed
- [ ] Re-invoking with the file continues at the first open step

## Open questions

- **Run once, not as a loaded skill**: One real flat was captured by following this procedure in a working session; the interview misplaced rooms several times until a plan settled them. How many questions a typical flat takes, where users give up, and how the skill behaves when loaded from the plugin is unknown and would be established by running it as a skill on further dwellings.
- **Resume record**: The skill keeps its state in the description file and writes no `.resume/` record. Whether that satisfies the inherited `claude/resumable-work` contract was not checked against that spec.
