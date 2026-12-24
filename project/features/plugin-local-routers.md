---
id: F-4
title: One plugin-local router per plugin
status: draft
roadmap_item: R-2
sprint: null
created: 2026-12-24
ended: null
verifies_sprint_value: null
consistency_check:
  performed_at: 2026-12-24
  agent_version: feature-consistency-reviewer@24ed023
  findings:
    - kind: overlap
      target: F-2
      resolution: proceed
    - kind: drift
      target: spec/claude/ha-solution/en.md
      resolution: proceed
    - kind: drift
      target: spec/claude/ha-esphome-solution/en.md
      resolution: proceed
    - kind: prior-art
      target: skills/ha-esphome-solution/SKILL.md
      resolution: proceed
---

## Description

Each of the three plugins has one obvious entry point. Someone who doesn't know which
skill they need invokes their plugin's router, describes what they want, and is sent to
the right skill or agent inside that plugin. The cross-domain meta-router `ha-solution`
is gone, and the per-family solution skills are no longer separate advertised entry
points.

A router never dispatches into one of the other two Home Assistant plugins. When a
request belongs to another audience's plugin, the router says which plugin covers it and
stops. Dispatching shared portfolio skills such as `requirements-elicit` stays as it is.

## Acceptance criteria

- [ ] **acceptance-1** Each plugin advertises exactly one router skill as its entry point.
- [ ] **acceptance-2** The `ha-solution` skill and its design spec `spec/claude/ha-solution/` no longer exist.
- [ ] **acceptance-3** `ha-automation-solution`, `ha-pixoo-solution`, `ha-integration-solution`, and `ha-lovelace-solution` are no longer advertised entry points; each is either merged into its plugin's router or reachable only as an internal sub-orchestrator.
- [ ] **acceptance-4** A router never dispatches a skill or agent shipped by one of the other two Home Assistant plugins, and its runtime inventory lookup is scoped to its own plugin.
- [ ] **acceptance-5** Given a request that belongs to another plugin's domain, a router names that plugin as a pointer and performs no dispatch.
- [ ] **acceptance-6** With only one plugin installed, that plugin's router completes a routing request without an unresolved skill or agent target.
- [ ] **acceptance-7** The closed `*-solution` front-door list in `spec/README.md` names exactly the routers that exist after the rework.

## Test hooks

- **acceptance-1** — skill descriptions per plugin: exactly one advertises routing — pending
- **acceptance-2** — `find . -type d -name ha-solution` returns nothing — pending
- **acceptance-3** — the four skills' frontmatter descriptions and the per-plugin skill catalog — pending
- **acceptance-4** — each router's dispatch table and inventory-lookup scope read against its plugin's inventory — pending
- **acceptance-5** — manual: ask each router for an artefact owned by another plugin — pending
- **acceptance-6** — manual: `claude --plugin-dir <plugin dir>`, one routing request per plugin — pending
- **acceptance-7** — the list in `spec/README.md` compared against `*-solution` skill directories — pending

## Consistency notes

First pass 2026-12-24 by `feature-consistency-reviewer@24ed023`. The criteria were
reworded after the check; the check was not re-run on the reworded text.

**Overlap with F-2 (proceed).** Established: F-2's first draft repeated the dispatch
rule and contradicted the removal of `ha-solution`. Rationale: this feature owns the
dispatch rule and the removal outright; F-2 acceptance-6 was cut back to reference
resolution and F-2 acceptance-2 carries the matching carve-out.

**Drift: the spec side of `ha-solution` (proceed).** Established:
`spec/claude/ha-solution/en.md:34` is a MUST for a cross-domain router, and
`spec/README.md:7` holds a closed exception list naming the `*-solution` front doors.
Removing the skill alone would leave a MUST-level spec for a deleted skill, so
acceptance-2 now includes the spec and acceptance-7 covers the list.

**Drift: dispatches outside the plugin (proceed).** Established: the solution specs
require dispatching `requirements-elicit` from `nolte-shared`
(`spec/claude/ha-solution/en.md:47`; reviewer: `spec/claude/ha-esphome-solution/en.md:36`).
acceptance-4 therefore excludes the two sibling Home Assistant plugins, not every other
plugin.

**Prior art (proceed).** Established by the reviewer's read:
`skills/ha-esphome-solution/SKILL.md:86` already resolves the plugin's `ha-esphome-*`
skills at runtime and `:69` keeps the reviewer agents out of the generation pass. The
`ha-esphome` router largely exists; the new work is the `ha-automation` and `ha-dev`
routers and rescoping the lookups.

## Risks

- The fold-in shape (merge vs. internal sub-orchestrators) is deliberately open per R3 and is decided per plugin at implementation time.
- `ha-esphome-solution` must keep only pointing at the ESPHome reviewer agents, never using them as an in-flow gate.
- Depends on F-2: a router can't be scoped to a plugin before the plugin boundaries exist.

## Open questions

- `ha-solution` threads identity across domains. Does that survive inside `ha-dev` (integration → Lovelace), where both families land in one plugin?

## References

- `project/requirements/three-plugin-split.md` (R3)
