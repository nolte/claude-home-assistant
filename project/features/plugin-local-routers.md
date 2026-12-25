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
  performed_at: 2026-12-25
  agent_version: feature-consistency-reviewer@4fd1448
  findings:
    # first pass 2026-12-24, feature-consistency-reviewer@24ed023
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
    # re-run 2026-12-25, feature-consistency-reviewer@4fd1448
    - kind: overlap
      target: F-2
      resolution: proceed
    - kind: drift
      target: spec/README.md
      resolution: proceed
    - kind: drift
      target: spec/claude/ha-integration-solution/en.md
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
    # closing cross-feature pass 2026-12-25, feature-consistency-reviewer@4fd1448
    - kind: overlap
      target: F-2
      resolution: proceed
    - kind: drift
      target: project/requirements/three-plugin-split.md
      resolution: revisit-after R3 amended to exclude only the sibling Home Assistant plugins
    - kind: drift
      target: claude-shared spec/project/feature/en.md
      resolution: proceed
    # requirements revisit 2026-12-25 (no reviewer run)
    - kind: drift
      target: project/requirements/three-plugin-split.md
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
- [ ] **acceptance-2** The `ha-solution` skill and its design spec `spec/claude/ha-solution/` no longer exist, and no skill or agent text names `ha-solution` or a skill merged into a router.
- [ ] **acceptance-3** `ha-automation-solution`, `ha-pixoo-solution`, `ha-integration-solution`, and `ha-lovelace-solution` are no longer advertised entry points; each is either merged into its plugin's router or reachable only as an internal sub-orchestrator.
- [ ] **acceptance-4** A router never dispatches a skill or agent shipped by one of the other two Home Assistant plugins, and its runtime inventory lookup is scoped to its own plugin.
- [ ] **acceptance-5** Given a request that belongs to another plugin's domain, a router names that plugin as a pointer and performs no dispatch.
- [ ] **acceptance-6** With only one plugin installed, that plugin's router completes a routing request without an unresolved skill or agent target.
- [ ] **acceptance-7** The closed `*-solution` list in `spec/README.md` names exactly the `*-solution` skills that exist after the rework.
- [ ] **acceptance-8** No design spec under `spec/claude/` requires a skill that is no longer an advertised entry point to activate on user requests, and each router has a design spec.

## Test hooks

- **acceptance-1** — skill descriptions per plugin: exactly one advertises routing — pending
- **acceptance-2** — `find . -type d -name ha-solution` returns nothing; grep for `ha-solution` and each merged skill name across all `SKILL.md` and agent files returns nothing — pending
- **acceptance-3** — the four skills' frontmatter descriptions and the per-plugin skill catalog — pending
- **acceptance-4** — each router's dispatch table and inventory-lookup scope read against its plugin's inventory — pending
- **acceptance-5** — manual: ask each router for an artefact owned by another plugin — pending
- **acceptance-6** — manual: `claude --plugin-dir <plugin dir>`, one routing request per plugin — pending
- **acceptance-7** — the list in `spec/README.md` compared against `*-solution` skill directories — pending
- **acceptance-8** — grep the activation MUSTs in `spec/claude/ha-*-solution/en.md` against the advertised routers; one `spec/claude/<router>/` directory per router — pending

## Consistency notes

First pass 2026-12-24 by `feature-consistency-reviewer@24ed023`. The criteria were
reworded after the check; the check was re-run on 2026-12-25 (see the dated notes below).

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

**Re-run 2026-12-25 by `feature-consistency-reviewer@4fd1448`**, after the sibling drafts
changed (F-2: `plugins/<name>/` directories; F-3: one `spec` link per plugin; F-5:
version in `plugin.json` only). None of the three contradicts this feature. The criteria
were adjusted in response to the findings below; the closing cross-feature pass at the
end of this section checked that adjustment.

**Overlap with F-2, re-run (proceed).** Established: acceptance-3 lets a family solution
skill be merged into its plugin's router, so its name disappears, while F-2's earlier
acceptance-2 allowed only `ha-solution` to be absent. Rationale for proceeding: the work
differs and the order is fixed. F-2 acceptance-2 is now measured directly after the
directory move and before this feature, so a later merge here no longer contradicts it.

**Drift: the closed list in `spec/README.md` (proceed).** Established: `spec/README.md:7`
treats every `*-solution` name missing from its list as a finding, while the earlier
acceptance-7 demanded "exactly the routers" and acceptance-3 lets `*-solution`
sub-orchestrators live on — the three couldn't hold together. acceptance-7 now names the
`*-solution` skills that exist, which is what its hook compares.

**Drift: design specs of the family solution skills (proceed).** Established:
`spec/claude/ha-integration-solution/en.md:37` is a MUST to activate on composite
requests, with the same rule at `ha-automation-solution/en.md:34`,
`ha-lovelace-solution/en.md:34`, and `ha-pixoo-solution/en.md:34`; acceptance-3 takes
the entry-point role away from those four skills, and acceptance-2 removed only the
`ha-solution` spec. acceptance-8 was added so the specs follow the skills, and so each
new router gets the design spec `spec/README.md:5` asks for.

**Drift on `ha-solution` and `ha-esphome-solution` specs, prior art, re-run (proceed).**
Established: all three first-pass findings hold and are covered by the current wording
of acceptance-2 and acceptance-4. Also established: the family skills already limit
their lookup to "this plugin's" skills (`skills/ha-automation-solution/SKILL.md:58`), and
the one cross-domain dispatcher is `skills/ha-solution/SKILL.md:78`.

**Closing cross-feature pass 2026-12-25 by `feature-consistency-reviewer@4fd1448`** over
F-2 to F-5 after the adjustments above.

**Overlap with F-2, closing pass (proceed).** Established: F-2 acceptance-6 checks
references directly after the directory move, when `ha-solution` still exists in the
texts of `skills/ha-esphome-solution/SKILL.md:28` and `skills/ha-pixoo-solution/SKILL.md:23`;
once this feature removes `ha-solution` or merges a family solution skill, references
such as `skills/ha-esphome-binding-add/SKILL.md:21` to `ha-automation-solution` would
dangle, and acceptance-6 here checks only the router's own targets. Rationale for
proceeding: each feature vouches for its own step. acceptance-2 now also requires that
no text names a removed or merged skill. The wording changes made in response to this closing pass were not checked again.

**Drift: requirement R3 (revisit after R3 is amended).** Established: R3 says a plugin
router "SHALL dispatch only within its own plugin (no cross-plugin routing or fallback)"
(`project/requirements/three-plugin-split.md:59-60`), while acceptance-4 excludes only
the two sibling Home Assistant plugins and the description keeps the dispatch of
`requirements-elicit` from `nolte-shared`. Read literally, R3 forbids that dispatch. The
requirement was not changed in this pass; until it is, this feature and a confirmed
requirement disagree on shared portfolio skills.

**Drift: criterion contract (proceed).** Established: this feature has eight criteria,
and acceptance-8 joins two checks (no stale activation rule; a design spec per router).
Both were kept as they are: the two halves are read off the same spec files in one pass,
and splitting would raise the count to nine.

**Drift: requirement R3, closed (proceed).** Established: the dispatch sentence of R3 was
amended on 2026-12-25 through a `requirements-elicit` revisit with teach-back. It now
forbids dispatch into the other two Home Assistant plugins, requires the router to name
the owning plugin and stop, and allows shared portfolio skills from `nolte-shared`,
matching acceptance-4 and acceptance-5. No reviewer ran on this note.

## Risks

- The fold-in shape (merge vs. internal sub-orchestrators) is deliberately open per R3 and is decided per plugin at implementation time.
- `ha-esphome-solution` must keep only pointing at the ESPHome reviewer agents, never using them as an in-flow gate.
- Depends on F-2: a router can't be scoped to a plugin before the plugin boundaries exist.

## Open questions

- `ha-solution` threads identity across domains. Does that survive inside `ha-dev` (integration → Lovelace), where both families land in one plugin?

## References

- `project/requirements/three-plugin-split.md` (R3)
