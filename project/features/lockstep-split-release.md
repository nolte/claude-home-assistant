---
id: F-5
title: Lockstep split release with migration mapping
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
      target: claude-shared spec/project/release-automation/en.md
      resolution: proceed
    - kind: overlap
      target: F-2
      resolution: proceed
    - kind: prior-art
      target: Taskfile.yml
      resolution: proceed
    - kind: drift
      target: AUDIENCES.md
      resolution: proceed
    # re-run 2026-12-25, feature-consistency-reviewer@4fd1448
    - kind: drift
      target: claude-shared spec/project/release-automation/en.md
      resolution: proceed
    - kind: overlap
      target: F-2
      resolution: proceed
    - kind: prior-art
      target: Taskfile.yml
      resolution: proceed
    - kind: drift
      target: AUDIENCES.md
      resolution: proceed
    - kind: prior-art
      target: docs/catalog-sources.yml
      resolution: proceed
    - kind: drift
      target: claude-shared spec/claude/skill-agent-catalog/en.md
      resolution: revisit-after the hub spec recognises the plugins/<name>/ layout
    - kind: drift
      target: CLAUDE.md
      resolution: proceed
    # closing cross-feature pass 2026-12-25, feature-consistency-reviewer@4fd1448
    - kind: drift
      target: claude-shared spec/project/feature/en.md
      resolution: proceed
---

## Description

The split reaches users as one release. All three plugins carry the same version, and
someone upgrading from the old single plugin finds a migration mapping that tells them,
skill by skill, which new slash-command namespace replaces `/claude-home-assistant:…`.

The documentation follows the new shape: each plugin states its own audience, and the
README and docs site list skills per plugin. For the maintainer, the local tasks and
per-plugin dogfooding work in the new layout.

## Acceptance criteria

- [ ] **acceptance-1** The three `plugin.json` files carry one identical version string, the marketplace catalog's own version equals it, and no marketplace entry repeats a plugin's version.
- [ ] **acceptance-2** The repository declares all version-bearing files, so the release publish gate refuses a release in which any of them diverges.
- [ ] **acceptance-3** `task lint`, `task test`, and `task docs` pass in the new layout.
- [ ] **acceptance-4** Each of the three plugins can be launched on its own for dogfooding through a command documented in the README and in `CLAUDE.md`.
- [ ] **acceptance-5** The README and the release notes carry a migration mapping from every old `/claude-home-assistant:<skill>` command to its new plugin namespace, including a row for `ha-solution` and for each skill merged under F-4.
- [ ] **acceptance-6** Each plugin has its own audience statement, and the root `AUDIENCES.md` is the monorepo umbrella with no open question left about shared versioning.
- [ ] **acceptance-7** The README and the docs site list skills and agents per plugin, in English and German.
- [ ] **acceptance-8** `CLAUDE.md` and the docs site description name the three plugins, their layout, and their namespaces, and neither describes a `claude-home-assistant` plugin.

## Test hooks

- **acceptance-1** — `jq -r .version` over the three `plugin.json` files, `jq -r '.metadata.version, (.plugins[] | has("version"))'` over the marketplace catalog, and `claude plugin validate` without a version-mismatch message — pending
- **acceptance-2** — `.github/release-automation.yml` lists every version-bearing file; `nolte-shared:release-publish-trigger` gate run with one file deliberately diverged — pending
- **acceptance-3** — `task lint && task test && task docs` — pending
- **acceptance-4** — manual: run the documented launch command per plugin — pending
- **acceptance-5** — the mapping's rows compared against the pre-split skill inventory — pending
- **acceptance-6** — `nolte-shared:audience-review` per plugin; read `AUDIENCES.md` for the versioning question — pending
- **acceptance-7** — `task docs` output for both languages; README skill tables — pending
- **acceptance-8** — read `CLAUDE.md` §Layout and §Dogfooding and `mkdocs.yml` `site_description`; `grep -n claude-home-assistant: CLAUDE.md` returns nothing — pending

## Consistency notes

First pass 2026-12-24 by `feature-consistency-reviewer@24ed023`. The criteria were
reworded after the check; the check was re-run on 2026-12-25 (see the dated notes below).

**Drift: version-bearing files (proceed).** Established: the inherited claude-shared
`spec/project/release-automation/en.md:69` requires a repository that deviates from the
default to "declare the full version-bearing file list at
`.github/release-automation.yml`"; that file doesn't exist (`ls` → no such file).
acceptance-2 was added for it. Unestablished: whether the gh-plumbing reusable release
workflow can read three `plugin.json` files — not checked.

**Overlap with F-2 (proceed).** Established: the first draft repeated F-2's assertion
that the `claude-home-assistant` entry is absent. Rationale: that criterion was dropped
here; F-2 acceptance-1 owns it, and this feature keeps what only a release can show —
the version, the gate, and the migration mapping.

**Prior art (proceed).** Established by the reviewer's read: `Taskfile.yml:18-37`
already defines `lint`, `test`, `docs`, and `plugin:reload`; `task test` is a
placeholder (`Taskfile.yml:23-26`), so that part of acceptance-3 passes vacuously until
a runtime test exists. Versions are aligned today at `0.1.4`
(`.claude-plugin/marketplace.json:8,15`).

**Drift: stale open question (proceed).** Established: `AUDIENCES.md:77` still lists shared-versus-separate
versioning of the three plugins as open although R4 settled lockstep
versioning. acceptance-6 closes it.

**Where a plugin version lives (2026-12-25).** Established by a read of the Claude Code
plugin documentation on that date: "Don't set `version` in both `plugin.json` and the
marketplace entry"; when both are set, `plugin.json` wins and `claude plugin validate`
reports the mismatch (host-marketplace page). The catalog's `metadata.version` is the
marketplace manifest's own version, separate from plugin versions (marketplace
reference). acceptance-1 was reworded accordingly: today's catalog repeats the version in
its one entry (`.claude-plugin/marketplace.json:15`), which the split must not carry over.
Also established: the documentation describes plugins in one repository as having
"independent version histories" and names no shared-version feature, so lockstep (R4) is
this repository's own rule and only acceptance-2's gate enforces it.

**Re-run 2026-12-25 by `feature-consistency-reviewer@4fd1448`** on the reworded
acceptance-1 and against the changed sibling drafts. The criteria were adjusted in
response to the findings below; the closing cross-feature pass at the end of this
section checked that adjustment.

**Drift: version-bearing files, re-run (proceed).** Established: the hub defaults for a
Claude plugin are the root `plugin.json` version plus the catalog's `metadata.version`
and `plugins[].version` (claude-shared `spec/project/release-automation/en.md:62-63`).
After the split the root manifest is gone and acceptance-1 forbids a version in the
entries, so the default list is wrong twice and the declared list of acceptance-2 is
required, not optional. Unestablished, as before: whether the gh-plumbing reusable
release workflow reads `.github/release-automation.yml` — that workflow lives outside
this repository and wasn't read.

**Overlap with F-2, re-run (proceed).** Established: acceptance-1 here and F-2
acceptance-1 both read the catalog and run `claude plugin validate`; acceptance-4 here
and F-2 acceptance-4 both launch a plugin with `--plugin-dir`. Rationale for proceeding:
each pair asserts different things — the version against names and sources, a
documented command against namespace isolation — and merging this feature into F-2 would
lose what only a release can show.

**Prior art: the docs catalog (proceed).** Established: `docs/catalog-sources.yml:10-16`
declares one source rooted at `.`; the generator returns an empty list when `skills/` or
`agents/` is missing (`scripts/docs/gen_catalog.py:641-642`) and already groups by plugin
when several sources exist (`:1139-1140`). `docs/en/by-task.md` and `docs/de/by-task.md`
each carry 154 hand-kept links into `skills/claude-home-assistant/…` and
`agents/claude-home-assistant/…`. acceptance-3 and acceptance-7 cover this; the silent
failure is listed under Risks. Unestablished: that `mkdocs build --strict` fails on the
broken links — the build wasn't run.

**Drift: catalog mode in the hub spec (revisit after a hub change).** Established:
claude-shared `spec/claude/skill-agent-catalog/en.md:15` defines plugin mode by a
top-level `.claude-plugin/plugin.json`, which the split removes. Nothing in the
generator enforces the mode, so this affects audits, not the build.

**Drift: `CLAUDE.md` and site metadata (proceed).** Established: `CLAUDE.md:11-14`
describes the root layout, `:19` the `/claude-home-assistant:<skill>` namespace, `:35`
`claude --plugin-dir .`, and `mkdocs.yml:1-3` says "packaged as the claude-home-assistant
plugin"; no criterion of F-2 to F-5 named either file. acceptance-8 was added and
acceptance-4 now names `CLAUDE.md`.

**Prior art and drift on `Taskfile.yml` and `AUDIENCES.md`, re-run (proceed).**
Established: both first-pass findings hold; `AUDIENCES.md:77` still lists the versioning
question as open and `:148` already asks for one audience file per plugin.

**Closing cross-feature pass 2026-12-25 by `feature-consistency-reviewer@4fd1448`** over
F-2 to F-5 after the adjustments above. It found no contradiction between this feature
and its siblings or the requirements, and its references to F-2's criteria correct.

**Drift: criterion count (proceed).** Established: this feature has eight criteria, one
more than the preferred range, after acceptance-8 was added for `CLAUDE.md`. The count
was kept. Also established by the same pass: R4's "one release tag, one release draft"
has no criterion of its own here; it is already the case today
(`.github/release-drafter.yml`, one draft per repository) and the split doesn't change it.

## Risks

- A2 from the requirements artifact: the hard cut assumes no external consumers; if one surfaces before the release, R6 has to be revisited.
- Depends on F-2, F-3, and F-4 being complete; it's the last feature of R-2.
- The docs catalog fails silently: with a stale `docs/catalog-sources.yml` the generator returns an empty catalog instead of an error, and it is vendored from the hub, so the fix has to be configuration only. Its source links are built from the skills path alone, so a source rooted at `plugins/<name>` would produce links without that prefix.
- `task plugin:reload` (`claude --plugin-dir .`) stops working once the repository root is no longer a plugin.

## References

- `project/requirements/three-plugin-split.md` (R4, R6, R8)
