---
name: ha-home-solution
description: "Front door for \"I want my home or garden as a 3D dashboard\": finds out where the user stands on the path from a real dwelling or garden to a checked .glb 3D model, and dispatches the owning skill, so the user never has to pick one. Plans dwelling and garden as separate runs and routes each to ha-home-describe (interview and description file), ha-home-model-generate (generate, check, hand over), or ha-home-model-check (check any .glb). States plainly that the Lovelace card home-3d-view is specified but not built, so the path currently ends at a checked model that can be inspected in third-party viewers — not at a working dashboard. Activate on \"I want my flat as a 3D model in Home Assistant\", \"3D dashboard of my house and garden\", or equivalent German requests. Do not activate when the step is already clear (the owning skill), for building the card itself (ha-lovelace-solution), or for copying files into a live HA instance."
tags: [home-assistant, lovelace, 3d-model, orchestration]
phase: plan
summary: "Front door for a 3D model of your home or garden: finds where you are on the path to a checked .glb and dispatches the describe, generate, or check skill."
summary_de: "Einstieg für ein 3D-Modell von Wohnung oder Garten: stellt fest, wo Du auf dem Weg zum geprüften .glb stehst, und dispatcht Describe-, Generate- oder Check-Skill."
use_when:
  - "you want your flat, house, or garden as a 3D model for a Home Assistant dashboard"
  - "you have a home description or model and don't know the next step"
  - "you want dwelling and garden planned as one path"
dont_use_when:
  - situation: "You want to start or continue the interview for one description"
    alternative: ha-home-describe
  - situation: "You have a finished description and want the model"
    alternative: ha-home-model-generate
  - situation: "You have a .glb and want it checked"
    alternative: ha-home-model-check
  - situation: "You want a custom Lovelace card built"
    alternative: ha-lovelace-solution
see_also:
  - ha-home-describe
  - ha-home-model-generate
  - ha-home-model-check
  - ha-home-model-reviewer
  - ha-lovelace-solution
  - ha-solution
---

# HA Home Solution

Spec: `spec/claude/ha-home-solution/en.md` (EN canonical) / `spec/claude/ha-home-solution/de.md` (DE translation).

Grounding specs: `spec/ha/lovelace-3d-home-model-generation/en.md` (the process), `spec/ha/lovelace-3d-home-description/en.md` (the description file), `spec/ha/lovelace-3d-home-model/en.md` (the `.glb`), `spec/ha/lovelace-3d-home-view/en.md` (the card). User-facing process: `docs/en/use-cases/3d-home-dashboard.md`.

This skill is the **front door** to the home-model skill family. It produces no file itself — it locates the user on the path, plans the runs, and dispatches the owning skills, each of which owns its own rules.

**The path ends at a checked model.** The card `home-3d-view` is specified, not built. Today this family yields a description, plan drawings, a `.glb`, and a check report; the model can be opened in third-party glTF viewers. Nothing displays it in a Home Assistant dashboard yet. Say this before planning, not after.

## Why this is a skill, not an agent

- **Plan-before-dispatch gate** — which models, in which order, starting where: the user approves that before an interview starts.
- **Mid-flow interactivity** — locating the user (what exists, what they want now) is a short dialogue, and the interview it hands to is a long one.
- **Orchestrator that dispatches other skills** — the skill-orchestrates-skill default (see `skill-vs-agent`) keeps the entry point in skill form, like its `*-solution` siblings.
- Counter-dimension considered: detecting the state from files on disk is mechanical and could be an agent, but it is a few file reads followed by a decision the user makes; skill wins.

## When this skill activates

Use it when the user describes the **result** — their home or garden in 3D on a dashboard — or holds a description or a model and does not know what comes next.

## When NOT to activate

- the step is already clear → let `ha-home-describe`, `ha-home-model-generate`, or `ha-home-model-check` activate directly
- building the card `home-3d-view` → a Lovelace authoring task for `ha-lovelace-solution`, not part of this family
- copying files into a running Home Assistant instance or editing a dashboard → out of scope

## Hard rules

1. **Never work inline.** No question of the interview, no generator or checker call, no explanation of a failed rule happens here; the owning skill does it.
2. **Honest about the end of the path.** State that the card is not built before presenting the plan, and never describe the result as a working dashboard.
3. **Dwelling and garden are separate runs.** Each has its own description, its own interview, its own `.glb`. With both wanted, plan the dwelling first — the garden's `dwelling` step records where it stands on the plot.
4. **Plan before dispatch.** Present the runs in order and wait for approval.
5. **Locate from evidence, not from memory.** Read what exists on disk (rule table below) rather than trusting an account of an earlier session.
6. **The review stays independent.** `ha-home-model-reviewer` is an optional, separately triggered pass. This skill never dispatches it as a step of a run and never treats its verdict as an acceptance gate; the closing report only points at it.
7. **Stop on a stop.** If a dispatched skill stops — invalid description, unconfirmed plan, failed check — relay it and do not dispatch the next step on top.
8. **No Home Assistant facts from memory** — only what the grounding specs and the docs page state.

## Inputs

| Field | Required | Default | Notes |
| --- | --- | --- | --- |
| `requirement` | yes | — | what the user wants to see, in prose |
| `target_dir` | no | asked | where descriptions and models live or shall go |
| `scope` | no | asked | dwelling, garden, or both |

## Locating the user

Look in `target_dir` for `*.dwelling.json`, `*.garden.json`, and `*.glb`, per kind:

| What exists | Where the user is | Owning skill |
| --- | --- | --- |
| no description | start | `ha-home-describe` |
| a description with an `open` or unreached step in `progress.steps`, or a floor missing from `progress.plans_confirmed` | interview in progress | `ha-home-describe` (resumes from the file) |
| a description with every plan confirmed, no `.glb` or an older one | ready to generate | `ha-home-model-generate` |
| a `.glb` without a description, or a wish to check a file | check only | `ha-home-model-check` |
| a description to change after a handover | change | `ha-home-describe`, then `ha-home-model-generate` |

Resolve the owning skill at runtime against the live `ha-home-*` skill inventory (the runtime-lookup pattern of the `*-solution` siblings); the table is an illustrative anchor, not a frozen list.

## Workflow

### 1) Clarify and locate

Ask at most three questions — dwelling, garden, or both; where the files are or shall go; whether to begin with one floor or part — then locate the user per kind.

### 2) Plan

Present the runs as a table and wait for approval:

```markdown
| # | Model | Step | Skill | Depends on | Result |
|---|---|---|---|---|---|
| 1 | dwelling | interview | ha-home-describe | — | apartment.dwelling.json, confirmed plans |
| 2 | dwelling | generate + check | ha-home-model-generate | #1 | apartment.dwelling.glb, check report |
| 3 | garden | interview | ha-home-describe | #1 | apartment.garden.json, confirmed plan |
| 4 | garden | generate + check | ha-home-model-generate | #3 | apartment.garden.glb, check report |
```

### 3) Dispatch

Dispatch in plan order, passing `target_dir`, the kind, and the file from the previous step. Each skill keeps its own gates.

### 4) Report

List per model the files, the conformance level, and the handover the generate skill gave, relayed without re-judging. Repeat that no card displays the model yet and that it can be inspected with the open-source tools the docs page names. Point to `ha-home-model-reviewer` as an optional independent review.

## Boundaries

- Interview and description → `ha-home-describe`
- Generation, check of the generated file, handover → `ha-home-model-generate`
- Check of any `.glb` → `ha-home-model-check`
- Independent review → `ha-home-model-reviewer`, outside this flow
- The card → specified in `spec/ha/lovelace-3d-home-view/en.md`; building it is `ha-lovelace-solution` work
- Deploy to live HA → out of scope
