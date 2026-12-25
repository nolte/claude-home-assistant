# Skill: `ha-home-describe`

Status: draft

## Context

A 3D home model is generated from a description file (`ha/lovelace-3d-home-description`). Nobody writes that file by hand: it holds room outlines as coordinates, wall-relative offsets, and bookkeeping about assumed values. `ha/lovelace-3d-home-model-generation` §C specifies an interview that produces it; this skill is that interview. It was drafted on 2026-12-25 and has not been run in a real session.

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
- Reading a Home Assistant instance, or importing a plan from an image, PDF, or CAD file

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
- [ ] Identifiers are asked last, after the `/local/` warning, and none is guessed
- [ ] Re-invoking with the file continues at the first open step

## Open questions

- **Never run**: No real interview was held; how many questions a typical flat takes, and where users give up, is unknown and would be established by running the skill on a real dwelling.
- **Resume record**: The skill keeps its state in the description file and writes no `.resume/` record. Whether that satisfies the inherited `claude/resumable-work` contract was not checked against that spec.
