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
  performed_at: 2026-12-25
  agent_version: feature-consistency-reviewer@4fd1448
  findings:
    # first pass 2026-12-24, feature-consistency-reviewer@24ed023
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
    # re-run 2026-12-25, feature-consistency-reviewer@4fd1448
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
      target: project/requirements/three-plugin-split.md
      resolution: revisit-after R2 amended to name the in-repo assignment table
    - kind: drift
      target: claude-shared spec/project/project-structure/en.md
      resolution: revisit-after the hub spec recognises the plugins/<name>/ layout
    # closing cross-feature pass 2026-12-25, feature-consistency-reviewer@4fd1448
    - kind: overlap
      target: F-4
      resolution: proceed
    - kind: drift
      target: project/features/three-installable-audience-plugins.md
      resolution: proceed
    # requirements revisit 2026-12-25 (no reviewer run)
    - kind: drift
      target: project/requirements/three-plugin-split.md
      resolution: proceed
---

## Description

Someone who adds this repository as a marketplace sees three plugins instead of one —
`ha-esphome`, `ha-automation`, and `ha-dev` — and installs only the one that matches what
they author. An ESPHome device-config author no longer receives integration and
Lovelace development skills; a Home Assistant power user gets automation, blueprint,
helper, and Pixoo skills without the developer skills around them.

Every skill and agent the repository ships today moves into exactly one of the three
plugins. Each plugin has its own directory under `plugins/<name>/` with its own
`.claude-plugin/plugin.json`, `skills/`, and `agents/`; the marketplace catalog at the
repository root points at each one by relative path. The assignment starts from the table in issue #90 and is completed in the
repository itself, because that table predates the ESPHome skills and reviewer agents
added in #100 and #101; those belong to `ha-esphome`. Nothing ships twice, and the only
skill that leaves is the cross-domain router `ha-solution`, whose removal F-4 owns.

## Acceptance criteria

- [ ] **acceptance-1** The marketplace catalog lists exactly three plugins — `ha-esphome`, `ha-automation`, `ha-dev` — each with a relative source `./plugins/<name>` backed by its own `plugin.json`; no `claude-home-assistant` entry and no `plugin.json` at the repository root remain.
- [ ] **acceptance-2** Directly after the directory move and before the router rework of F-4, every skill and agent that existed before the restructure, except `ha-solution`, is shipped by exactly one plugin, and the inventories match by name.
- [ ] **acceptance-3** An assignment table in the repository places every skill, agent, and deprecation stub in one plugin and marks `ha-solution` as removed under F-4; every `ha-esphome-*` skill and ESPHome reviewer agent is placed in `ha-esphome`, and each deprecation stub follows its renamed target.
- [ ] **acceptance-4** Loading a single plugin on its own exposes only that plugin's skills and agents, under that plugin's slash-command namespace.
- [ ] **acceptance-5** The chosen directory layout is documented together with a citation of the Claude Code plugin documentation it conforms to.
- [ ] **acceptance-6** Directly after the directory move, every reference in a skill or agent text to another skill or agent, other than a reference to `ha-solution`, either names one shipped by the same plugin or is qualified with the plugin that ships it (`<plugin>:<name>`).

## Test hooks

- **acceptance-1** — `jq -r '.plugins[] | .name + " " + .source' .claude-plugin/marketplace.json`, existence of each `plugins/<name>/.claude-plugin/plugin.json`, and `claude plugin validate` without errors — pending
- **acceptance-2** — name-level diff of the skill and agent inventory before vs. after the move — pending
- **acceptance-3** — the in-repo assignment table compared against the per-plugin directory listing — pending
- **acceptance-4** — manual: `claude --plugin-dir <plugin dir>` per plugin, list the available skills and their namespace — pending
- **acceptance-5** — the layout decision record and its documentation citation — pending
- **acceptance-6** — grep for skill and agent names across each plugin's `SKILL.md` and agent files, each hit resolved against that plugin's own inventory or checked for a plugin qualifier; `nolte-claude-dev:skills-agents-sweep` — pending

## Consistency notes

First pass 2026-12-24 by `feature-consistency-reviewer@24ed023` against the four R-2
drafts. The criteria above were reworded after the check to draw the boundaries the
findings asked for; the check was re-run on 2026-12-25 (see the dated notes below).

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
criterion and keeps the migration mapping. F-2 acceptance-4, F-3 acceptance-7, F-4 acceptance-6, and F-5
acceptance-4 share the `--plugin-dir` procedure but assert different things (namespace
isolation, spec reference resolution, router resolution, a documented command).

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

**Layout verification against the plugin documentation (2026-12-25, R9).** Established
by a read of the Claude Code plugin documentation on that date: one marketplace catalog
may list several plugins whose `source` is a relative directory, resolved from the
marketplace root and starting with `./` (marketplace reference: "every relative plugin
source resolves from it, not from `.claude-plugin/`"; "A path containing `..` fails
validation"). Each plugin keeps `.claude-plugin/plugin.json` under its own root and every
other component beside it (manifest reference, "Standard layout"); a component path that
resolves outside the plugin root doesn't load ("Every component path must resolve inside
the plugin root and must exist"). The plugin name is the prefix of its skills and agents
(`/<plugin>:<skill>`), so equal skill names in two plugins don't collide. Unestablished:
the behaviour of a real install of this repository's three plugins — no layout exists
yet, so `claude plugin validate` and a clean install weren't run; acceptance-1 and
acceptance-4 carry them.

**Re-run 2026-12-25 by `feature-consistency-reviewer@4fd1448`** on the text after the
layout change. The criteria were adjusted once more in response to its findings, as
described per finding below; the closing cross-feature pass at the end of this section
checked that adjustment.

**Overlap with F-4, re-run (proceed).** Established: the earlier acceptance-2 allowed
only `ha-solution` to be absent, while F-4 acceptance-3 may merge the four family
solution skills into a router and adds a router to `ha-dev`; measured after F-4 the name
comparison would fail. Rationale for proceeding: the two features still do different
work in a fixed order. acceptance-2 is now measured directly after the directory move
and before F-4, and the assignment table marks `ha-solution` instead of placing it.
Established as well: skills reference skills that land in another plugin
(`skills/ha-esphome-binding-add/SKILL.md:21` names `ha-automation-solution`,
`skills/ha-automation-author/SKILL.md:20` names `ha-integration-scaffold`), and F-4
rules cross-plugin pointers only for routers. acceptance-6 now says what resolving means
for such a reference: a plugin-qualified name. Unestablished: whether those references
are dispatch targets or pointers — the reviewer didn't classify them.

**Overlap with F-5, re-run (proceed).** Established: F-5 no longer asserts the absence
of the legacy entry; both features read the marketplace catalog but assert different
things (entries and sources here, the version there). Rationale for proceeding: the
restructure and the release are separate work, and neither criterion can stand in for
the other. The stale cross-reference to
"F-5 acceptance-3" in the first-pass note was corrected to acceptance-4.

**Overlap with F-3, re-run (proceed).** Established: F-3 places a symbolic link to the
monorepo `spec/` tree in each plugin directory, so "self-contained" was the wrong word
for the directory and was dropped. Rationale: spec reachability stays F-3's; this
feature owns the directory and its components. Unestablished: whether
`claude plugin validate` accepts a plugin directory containing that link — no layout
exists to run it on; F-3 acceptance-6 and this feature's acceptance-1 hook observe it.

**Prior art, re-run (proceed).** Established: `.claude-plugin/plugin.json` exists at the
repository root beside the catalog and `Taskfile.yml:37` launches `claude --plugin-dir .`.
No criterion said what happens to the root manifest; acceptance-1 now requires its
removal, and the launch command is F-5 acceptance-4's.

**Drift: requirement R2 (revisit after R2 is amended).** Established:
`project/requirements/three-plugin-split.md:52-54` still binds the assignment to the
table in issue #90, while acceptance-3 anchors on an in-repo table. The requirement text
was not changed in this pass.

**Drift: recognised plugin layout, re-run (revisit after a hub change).** Established:
claude-shared `spec/project/project-structure/en.md:100,160` recognises only
`.claude-plugin/` with `skills/<name>/` at the repository root, and the layout fixed here
puts both under `plugins/<name>/`. The first-pass trigger (acceptance-5's documentation
check) has happened; the open event is now a hub spec change.

**Closing cross-feature pass 2026-12-25 by `feature-consistency-reviewer@4fd1448`** over
F-2 to F-5 after the adjustments above. It found the mutual `acceptance-<n>` references
and the order F-2 → F-3/F-4 → F-5 consistent, and one remaining overlap.

**Overlap with F-4, closing pass (proceed).** Established: acceptance-6 had no point in
time, unlike acceptance-2, and couldn't hold directly after the move because
`skills/ha-esphome-solution/SKILL.md:28` and `skills/ha-pixoo-solution/SKILL.md:23` name
`ha-solution`, which no plugin ships by then. Rationale for proceeding: the reference
check is needed twice, once per feature, and each feature can only vouch for its own
step. acceptance-6 is now measured directly after the move and leaves `ha-solution`
references out; F-4 acceptance-2 took over the check that nothing names a removed or
merged skill. The wording changes made in response to this closing pass were not checked again. Two thin spots in the notes above were filled in the same pass (the
four-way `--plugin-dir` comparison and the rationale for the F-5 overlap).

**Drift: requirement R2, closed (proceed).** Established: R2 was amended on 2026-12-25
through a `requirements-elicit` revisit with teach-back. It now names an assignment table
kept in the repository, excepts `ha-solution`, and leaves removals and merges of router
skills to R3, which is what acceptance-2 and acceptance-3 assume. No reviewer ran on this
note.

## Risks

- The layout rests on a documentation read, not on an install: `claude plugin validate` and a per-plugin clean install are the first checks after the directory move.
- `project-structure-apply` may report the per-plugin layout as drift until the hub spec recognises it.
- A1 from the requirements artifact: skill and agent names stay unique across the three plugins. The plugin system doesn't require it (names are prefixed per plugin); the rule is this repository's own, so that the migration mapping stays unambiguous.

## References

- Issue #90; `project/requirements/three-plugin-split.md` (R1, R2, R9)
- `AUDIENCES.md` §"Offene Fragen → Plugin-Schnitt"
- Claude Code plugin documentation, read 2026-12-25: `https://code.claude.com/docs/en/plugins/marketplace-reference.md`, `https://code.claude.com/docs/en/plugins/manifest-reference.md`, `https://code.claude.com/docs/en/plugins/create.md`
