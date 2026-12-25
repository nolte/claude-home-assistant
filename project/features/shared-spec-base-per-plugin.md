---
id: F-3
title: Shared spec base reachable from every plugin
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
    - kind: drift
      target: claude-shared spec/project/portfolio-inherited-spec-layer/en.md
      resolution: revisit-after hub decision on a second inheritance layer
    - kind: drift
      target: claude-shared spec/project/portfolio-inherited-spec-layer/en.md
      resolution: revisit-after F-2 acceptance-5 (layout verified against plugin docs)
    - kind: drift
      target: spec/.spec-config.yml
      resolution: proceed
    - kind: prior-art
      target: spec/.spec-config.yml
      resolution: proceed
    - kind: overlap
      target: F-2
      resolution: proceed
    # re-run 2026-12-25, feature-consistency-reviewer@4fd1448
    - kind: drift
      target: project/requirements/three-plugin-split.md
      resolution: revisit-after R5 amended (mechanism name and payload-copy clause)
    - kind: drift
      target: project/roadmap.md
      resolution: revisit-after roadmap-refine on R-2
    - kind: drift
      target: project/features/shared-spec-base-per-plugin.md
      resolution: proceed
    - kind: drift
      target: skills/ and agents/ (hub-inherited spec references)
      resolution: proceed
    - kind: drift
      target: spec/README.md
      resolution: proceed
    - kind: drift
      target: claude-shared spec/project/feature/en.md
      resolution: proceed
    - kind: prior-art
      target: spec/.spec-config.yml
      resolution: proceed
    - kind: overlap
      target: F-2
      resolution: proceed
    # closing cross-feature pass 2026-12-25, feature-consistency-reviewer@4fd1448
    - kind: drift
      target: project/requirements/three-plugin-split.md
      resolution: proceed
    - kind: drift
      target: claude-shared spec/project/feature/en.md
      resolution: proceed
---

## Description

Whichever of the three plugins someone installs, the skills in it rely on the same
shared rules — naming conventions, the upstream-docs verification rule, and the shared
architecture foundations — without those specs being copied into each plugin. The base
specs live once in the monorepo `spec/` tree.

Each plugin directory carries one symbolic link, `spec`, to the whole monorepo `spec/`
tree; the tree stays a single one, as issue #90 asks. When a plugin is installed from the
git-hosted marketplace, the installer replaces the link with the linked content, so the
installed plugin carries the specs without a second copy existing in the repository. Requirement R5 named the `inherits:` mechanism
for this; the consistency check found that the mechanism as specified doesn't cover an
in-monorepo base (see Consistency notes), and the operator chose the link on 2026-12-25.
R5 was amended to this mechanism on 2026-12-25. `inherits:` keeps its existing job of
referencing the `nolte-shared` hub. The English-canonical plus
German-translation contract stays intact for every spec the restructure touches.

## Acceptance criteria

- [ ] **acceptance-1** Each spec on the documented base list exists exactly once in the repository, in the monorepo `spec/` tree.
- [ ] **acceptance-2** `spec/README.md` lists which specs form the base — `naming-conventions`, `upstream-docs-verification`, and the shared architecture foundations by name — and which plugin owns each other spec.
- [ ] **acceptance-3** With only one plugin installed, every reference its skills and agents make to a spec of this repository's `spec/` tree resolves.
- [ ] **acceptance-4** No plugin directory in the repository contains a spec as a regular file.
- [ ] **acceptance-5** Every spec touched by the restructure still has its `en.md` and `de.md`, and the translation drift check reports no drift.
- [ ] **acceptance-6** After a clean install of a single plugin from the git-hosted marketplace, the installed plugin contains the base specs as regular files.
- [ ] **acceptance-7** A plugin launched from the working copy for dogfooding resolves every spec reference that acceptance-3 checks for the installed one.
- [ ] **acceptance-8** Each plugin directory holds exactly one symbolic link, `spec`, and it resolves to the monorepo `spec/` tree.

## Test hooks

- **acceptance-1** — `find . -type d -name <topic>` for each topic on the base list returns one path under `spec/` — pending
- **acceptance-2** — the base and ownership lists in `spec/README.md` compared against the topic directories under `spec/` — pending
- **acceptance-3** — every `spec/...` reference in the plugin's `SKILL.md` and agent files that names a topic of this repository, resolved against the plugin cache directory of the acceptance-6 install — pending
- **acceptance-4** — `find plugins -type f -path '*/spec/*'` returns nothing — pending
- **acceptance-5** — `nolte-shared:spec` drift check over `spec/` — pending
- **acceptance-6** — manual: add the marketplace from its git URL on a pushed branch, install one plugin, list the base-spec files in the plugin cache directory — pending
- **acceptance-7** — the acceptance-3 reference list resolved against `plugins/<name>/spec/` in the working copy, plus one manual `claude --plugin-dir plugins/<name>` launch per plugin — pending
- **acceptance-8** — `find plugins -type l` lists one `spec` link per plugin and `readlink -f` of each equals the repository's `spec/` — pending

## Consistency notes

First pass 2026-12-24 by `feature-consistency-reviewer@24ed023`. The criteria were
reworded after the check; the check was re-run on 2026-12-25 (see the dated notes below).

**Drift: a second inheritance layer (revisit after a hub decision).** Established:
claude-shared `spec/project/portfolio-inherited-spec-layer/en.md:127-128` requires
"exactly one hub layer plus one consumer layer" and puts "a consumer that's itself a hub
for a third repository" out of scope. This repository already is a consumer
(`spec/.spec-config.yml`, `inherits: nolte-shared@v0.1.9`), so plugin → monorepo base →
hub would be a second hop.

**Drift: where the resolver reads from (revisit after F-2 acceptance-5).** Established:
the same spec fixes the resolver at the installed hub plugin's `${CLAUDE_PLUGIN_ROOT}/spec/`
(`en.md:164`) and defines `source` as a plugin or marketplace name (`en.md:47`). R5 chose
spec-only `inherits:` without a fourth marketplace entry, so no installed payload would
carry the base; today it resolves only because the single plugin's source is the
repository root (`.claude-plugin/marketplace.json:13`). Unestablished: whether a
sub-directory plugin's payload can include a shared `spec/` directory at all — that is
what the R9 documentation check in F-2 settles; not checked here. Until then
acceptance-3 and acceptance-4 can't both be shown to hold under `inherits:` as specified.

**Drift: citation of the mechanism spec (proceed).** Established: R5 cites
`spec/project/portfolio-inherited-spec-layer/`, which is not in this repository's
inherited cluster (`spec/.spec-config.yml:17-20`), so the path resolves neither locally
nor through `inherits:`. It is cited here as a claude-shared reference.

**Prior art (proceed).** Established: `spec/ha/naming-conventions/` and
`spec/ha/upstream-docs-verification/` each exist exactly once today, and `inherits:` is
already declared in `spec/.spec-config.yml`. acceptance-1 and acceptance-5 are
regression guards for the restructure, not new behaviour.

**Overlap with F-2 (proceed).** Established: both first drafts claimed spec-path
resolution. Rationale: F-2 acceptance-6 is now limited to skill and agent references;
spec-path resolution is owned here by acceptance-3.

**Operator decision: symbolic link per plugin (2026-12-25).** Established by a read of
the Claude Code plugin documentation on that date: an installed marketplace plugin is a
copy of its own directory ("Files outside the plugin directory aren't copied", plugin
loading reference), so a `../../spec` path can't resolve; a symbolic link whose target
lies "elsewhere within the same marketplace" is dereferenced and "the target's content is
copied into the cache in its place" (host-marketplace page, "Share files within a
marketplace with symlinks"). A plugin dependency was ruled out: `dependencies` installs a
sibling plugin, but nothing documented lets a skill cite that sibling's files by path.
This settles the two `revisit-after` findings of the first pass: no second inheritance
hop and no resolver change are needed, because the base never travels through
`inherits:`. Unestablished: that the dereferencing applies to a linked directory and not
only to linked files — the documentation's example links a `skills/` directory but
doesn't state the rule for directories in general, and no install was run; acceptance-6
is that observation. Also established from the same page: for a plugin installed from a
local-path marketplace "Claude Code preserves only symlinks that resolve within the
plugin's own directory and skips all others", which is why acceptance-7 covers the
working-copy launch separately.

**Re-run 2026-12-25 by `feature-consistency-reviewer@4fd1448`** on the text carrying the
link decision. The criteria were adjusted once more in response to its findings, as
described per finding below; the closing cross-feature pass at the end of this section
checked that adjustment. The two `revisit-after` findings of the first
pass are settled by the decision note above.

**Drift: requirement R5 (revisit after R5 is amended).** Established:
`project/requirements/three-plugin-split.md:68-70` says "a verbatim copy in a plugin
payload remains a Critical finding" and names `inherits:`; acceptance-6 requires the
installed plugin to contain the specs as regular files. The feature can't reinterpret a
requirement confirmed by teach-back, so the contradiction stands until R5 is amended
through `requirements-elicit`. The first-pass finding on R5's citation of a spec outside
the inherited cluster folds into the same amendment.

**Drift: roadmap wording (revisit after `roadmap-refine`).** Established:
`project/roadmap.md:53-54` and `:64` describe the base as "referenced via `inherits:`".
The roadmap isn't hand-edited; the wording follows the R5 amendment.

**Drift: title and slug (proceed).** Established: title and slug named `inherits`, the
mechanism this feature no longer uses. A slug can't change after `draft`, so both were
renamed in this pass (`shared-spec-base-inherits` → `shared-spec-base-per-plugin`); no
other file referenced the old slug (`grep -rn shared-spec-base-inherits` → the feature
file only).

**Drift: hub spec references (proceed).** Established: skills and agents also cite hub
specs that aren't in this repository's tree (`agents/ha-integration-reviewer.md:52` cites
`spec/claude/agent-management`), which no link can deliver. acceptance-3 was scoped to
specs of this repository's tree; hub specs keep resolving through the installed
`nolte-shared` plugin as they do today.

**Drift: one spec tree (proceed).** Established: `spec/.spec-config.yml:3`
(`spec_root: spec`), `spec/README.md`, the acceptance-5 hook, and F-4 acceptance-2 and
acceptance-7 all assume a single tree. The open question whether plugin-owned specs move
into the plugin directories was therefore closed in favour of one link to the whole
tree; moving specs would have taken them out of the drift check.

**Drift: criterion contract (proceed).** Established: the hub feature spec requires an
atomic criterion (claude-shared `spec/project/feature/en.md:64`); the earlier
acceptance-4 joined two checks. It was split into acceptance-4 and acceptance-8, the
acceptance-2 hook names `spec/README.md`, and acceptance-7 checks the same reference list
as acceptance-3. acceptance-3 presupposes the install of acceptance-6.

**Prior art and overlap with F-2, re-run (proceed).** Established: both first-pass
findings hold unchanged; no `plugins/` directory or link exists yet, so acceptance-4,
acceptance-6, acceptance-7, and acceptance-8 are new work. Rationale for proceeding on
the F-2 overlap: F-2 acceptance-6 covers skill and agent references and this feature's
acceptance-3 covers spec references, so no criterion is shared.

**Closing cross-feature pass 2026-12-25 by `feature-consistency-reviewer@4fd1448`** over
F-2 to F-5 after the adjustments above. It found no contradiction between this feature
and its siblings.

**Drift: requirement R5, closed (proceed).** Established: R5 was amended on 2026-12-25
through a `requirements-elicit` revisit with teach-back
(`project/requirements/three-plugin-split.md`, R5 `_amended_` note). It now requires the
`spec` link, keeps a spec committed inside a plugin directory as a Critical finding, and
allows the copy the installer materialises. The contradiction recorded in the re-run note
above no longer exists. The roadmap wording (`project/roadmap.md:53-54`, `:64`) still
says `inherits:` and stays open for `roadmap-refine`.

**Drift: criterion count (proceed).** Established: this feature has eight criteria, one
more than the preferred range, as a result of splitting acceptance-4 for atomicity. The
count was kept; splitting the feature would separate checks that one install observes.

## Risks

- If acceptance-6 fails for linked directories, the fallback is generating the base into each plugin directory from the single source, with a drift check; that would rewrite acceptance-4 and violate R5 as amended, so it needs another requirements revisit first.
- A marketplace added from a local path skips the links, so that install route delivers plugins without base specs; only the git-hosted install and the working-copy launch are supported routes.
- Windows checkouts without symlink support materialise the links as text files.
- "Shared architecture foundations" isn't enumerated in the requirements; acceptance-2 forces the list to be decided.
- Depends on F-2: the links can't exist before the `plugins/<name>/` directories do.
- Every plugin ships every spec, including those owned by another plugin; that is the price of keeping one spec tree.
- How `task lint` and `task docs` treat the linked directories is unchecked; a hook that follows links would process each spec four times.

## Open questions

- Which specs count as "shared architecture foundations"? acceptance-2 forces the list; `spec/ha/integration-architecture` is the one candidate that 56 `SKILL.md` files cite today.

## References

- `project/requirements/three-plugin-split.md` (R5, R7)
- claude-shared `spec/project/portfolio-inherited-spec-layer/en.md`
- Claude Code plugin documentation, read 2026-12-25: `https://code.claude.com/docs/en/plugins/loading.md`, `https://code.claude.com/docs/en/plugins/host-marketplace.md`, `https://code.claude.com/docs/en/plugins/dependencies.md`
