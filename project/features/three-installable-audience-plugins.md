---
id: F-2
title: Three installable audience plugins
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
      target: F-4
      resolution: proceed
    - kind: overlap
      target: F-5
      resolution: proceed
    - kind: overlap
      target: F-3
      resolution: proceed
    - kind: prior-art
      target: .claude-plugin/marketplace.json
      resolution: proceed
    - kind: drift
      target: AUDIENCES.md
      resolution: proceed
    - kind: drift
      target: claude-shared spec/project/project-structure/en.md
      resolution: revisit-after F-2 acceptance-5 (layout verified against plugin docs)
---

## Description

Someone who adds this repository as a marketplace sees three plugins instead of one —
`ha-esphome`, `ha-automation`, and `ha-dev` — and installs only the one that matches what
they author. An ESPHome device-config author no longer receives integration and
Lovelace development skills; a Home Assistant power user gets automation, blueprint,
helper, and Pixoo skills without the developer skills around them.

Every skill and agent the repository ships today moves into exactly one of the three
plugins. The assignment starts from the table in issue #90 and is completed in the
repository itself, because that table predates the ESPHome skills and reviewer agents
added in #100 and #101; those belong to `ha-esphome`. Nothing ships twice, and the only
skill that leaves is the cross-domain router `ha-solution`, whose removal F-4 owns.

## Acceptance criteria

- [ ] **acceptance-1** The marketplace catalog lists exactly three plugins — `ha-esphome`, `ha-automation`, `ha-dev` — each backed by its own `plugin.json`, and no `claude-home-assistant` entry.
- [ ] **acceptance-2** Every skill and agent that exists before the restructure is shipped by exactly one plugin afterwards; the inventories match by name, and the only name allowed to be absent is `ha-solution` (removed under F-4).
- [ ] **acceptance-3** An assignment table in the repository places every skill, agent, and deprecation stub in one plugin; every `ha-esphome-*` skill and ESPHome reviewer agent is placed in `ha-esphome`, and each deprecation stub follows its renamed target.
- [ ] **acceptance-4** Loading a single plugin on its own exposes only that plugin's skills and agents, under that plugin's slash-command namespace.
- [ ] **acceptance-5** The chosen directory layout is documented together with a citation of the Claude Code plugin documentation it conforms to.
- [ ] **acceptance-6** No skill or agent text references another skill or agent by a name or namespace that doesn't resolve in the new layout.

## Test hooks

- **acceptance-1** — `jq -r '.plugins[].name' .claude-plugin/marketplace.json` plus existence of each plugin's `plugin.json` — pending
- **acceptance-2** — name-level diff of the skill and agent inventory before vs. after the move — pending
- **acceptance-3** — the in-repo assignment table compared against the per-plugin directory listing — pending
- **acceptance-4** — manual: `claude --plugin-dir <plugin dir>` per plugin, list the available skills and their namespace — pending
- **acceptance-5** — the layout decision record and its documentation citation — pending
- **acceptance-6** — grep for skill and agent names across all `SKILL.md` and agent files, resolved against the new tree; `nolte-claude-dev:skills-agents-sweep` — pending

## Consistency notes

First pass 2026-12-24 by `feature-consistency-reviewer@24ed023` against the four R-2
drafts. The criteria above were reworded after the check to draw the boundaries the
findings asked for; the check was not re-run on the reworded text.

**Overlap with F-4 (proceed).** Established: the first draft's acceptance-6 repeated
F-4's dispatch rule, and its acceptance-2 ("no entry missing") contradicted F-4's
removal of `ha-solution`, which is part of today's inventory
(`skills/ha-solution/SKILL.md`). Rationale for proceeding: the two features do
different work in a fixed order — boundaries first, routers second. acceptance-6 now
covers reference resolution only and leaves the dispatch rule to F-4; acceptance-2 names
`ha-solution` as the one planned absence.

**Overlap with F-5 (proceed).** Established: the first drafts of F-2 acceptance-1 and
F-5 both asserted the absence of the `claude-home-assistant` entry with the same `jq`
hook. Rationale: the entry can't coexist with the three new ones without shipping every
skill twice, so its removal belongs to the restructure; F-5 dropped the duplicate
criterion and keeps the migration mapping. F-2 acceptance-4, F-4 acceptance-6, and F-5
acceptance-3 share the `--plugin-dir` procedure but assert different things (namespace
isolation, router resolution, a documented command).

**Overlap with F-3 (proceed).** Established: both first drafts claimed spec-path
resolution; 56 `SKILL.md` files cite `spec/ha/{naming-conventions,upstream-docs-verification,integration-architecture}`
by path (reviewer grep, 69 hits). Rationale: acceptance-6 is now limited to skill and
agent references; spec references belong to F-3 acceptance-3.

**Prior art: the marketplace catalog (proceed).** Established:
`.claude-plugin/marketplace.json:10-17` already carries a `plugins[]` array with one
entry (`source: "."`). The feature extends that structure.

**Drift: assignment source (proceed).** Established: the in-repo table at
`AUDIENCES.md:135-137` lists two ESPHome skills while `skills/` holds nine `ha-esphome-*`
directories (`ls skills | grep -c esphome` → 9) and `agents/` two ESPHome reviewers; the
deprecation stubs (`agents/ha-integration-deploy.md:3` and siblings) appear in no table.
The feature spec treats external issues as documentation, never authoritative.
acceptance-3 therefore anchors on an in-repo table that also places the stubs.

**Drift: recognised plugin layout (revisit after acceptance-5).** Established by the
reviewer's read of claude-shared `spec/project/project-structure/en.md:100,160`: only
`.claude-plugin/` with `skills/<name>/` at the repository root is a recognised
Claude-plugin layout. Unestablished: whether `project-structure-apply` flags the new
layout — that needs the layout to exist; not checked.

## Risks

- The multi-plugin marketplace schema is unverified (R9). The layout must be verified against the Claude Code plugin documentation before any directory moves; a layout assumed earlier rests on a guess.
- `project-structure-apply` may report the per-plugin layout as drift until the hub spec recognises it.
- A1 from the requirements artifact: skill and agent names must stay unique across the three plugins.

## References

- Issue #90; `project/requirements/three-plugin-split.md` (R1, R2, R9)
- `AUDIENCES.md` §"Offene Fragen → Plugin-Schnitt"
