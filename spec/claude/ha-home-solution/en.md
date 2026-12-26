# Skill: `ha-home-solution`

Status: draft

## Context

The path from a home to a 3D model has three skills — `ha-home-describe`, `ha-home-model-generate`, `ha-home-model-check` — and two kinds of model, dwelling and garden, each with its own file and its own run. A user who says "I want my house on the dashboard in 3D" should not have to know which of them comes first. This skill is the front door of that family, shaped like its `*-solution` siblings. The card that would display the model, `home-3d-view`, is specified in `ha/lovelace-3d-home-view` and not built; the family therefore ends at a checked `.glb`. Drafted 2026-12-25, not run in a real session.

## Scope

Locating the user on the path from the files that exist, planning the runs per model, and dispatching the owning skills. The skill produces no file itself.

## Goals

- Let the user start from the result they want, without choosing a skill
- Plan dwelling and garden as separate runs in a sensible order
- Be honest, before planning, that no card displays the model yet

## Non-Goals

- Asking interview questions, generating, or checking — the owning skills do that
- Building the card `home-3d-view` — Lovelace authoring work for `ha-lovelace-solution`
- Deploying to a running Home Assistant instance
- Routing from the top-level `ha-solution`, which does not know this family yet

## Requirements

### Activation triggers

- **MUST** activate on "I want my flat / house / garden as a 3D dashboard", "what do I do next with my home description", „ich möchte meine Wohnung als 3D-Dashboard", „wie komme ich zu einem 3D-Modell meines Gartens"

### Inputs

- **MUST** capture `requirement`, what the user wants to see, in prose
- **MAY** capture `target_dir` and `scope` (dwelling, garden, or both); it asks for what is missing

### Locating

- **MUST** state that the card is not built before presenting a plan
- **MUST** determine per kind where the user stands from the files in `target_dir` — no description, an interview in progress, ready to generate, a model to check — rather than from an account of an earlier session

### Plan and dispatch

- **MUST** plan a dwelling and a garden as separate runs and, where both are wanted, the dwelling first
- **MUST** present the runs in order and wait for approval before dispatching
- **MUST** resolve the owning skill at runtime from the live `ha-home-*` inventory
- **MUST** stop when a dispatched skill stops, and relay why
- **MUST NOT** dispatch `ha-home-model-reviewer` as a step of a run or treat its verdict as a gate; the closing report may point at it as an optional, independent review

### Report

- **MUST** list per model the files and the conformance level as the generating skill reported them, and repeat that no card displays the model yet

### Prohibitions

- **MUST NOT** do the work of an owning skill inline
- **MUST NOT** describe the result as a working dashboard

## Acceptance criteria

- [ ] The user is told the card is not built before a plan is shown
- [ ] Dwelling and garden appear as separate runs, dwelling first
- [ ] Nothing is dispatched before the plan is approved
- [ ] A stop in a dispatched skill ends the run
- [ ] The reviewer agent is never dispatched in-flow

## Open questions

- **Never run**: The skill was not executed in a session.
- **Top-level routing**: `ha-solution` classifies into five domains and does not route here. Whether the home-model family becomes a sixth entry there, or stays reachable by its own triggers only, is undecided.
- **Plugin placement**: Which plugin of the planned three-plugin split carries the family is undecided, as recorded in `ha/lovelace-3d-home-model-generation`.
- **After the card exists**: A further skill that brings the files into Home Assistant and configures the card belongs to this family once `home-3d-view` is built; it is not specified.
