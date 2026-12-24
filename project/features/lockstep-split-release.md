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
  performed_at: 2026-12-24
  agent_version: feature-consistency-reviewer@24ed023
  findings:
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
---

## Description

The split reaches users as one release. All three plugins carry the same version, and
someone upgrading from the old single plugin finds a migration mapping that tells them,
skill by skill, which new slash-command namespace replaces `/claude-home-assistant:…`.

The documentation follows the new shape: each plugin states its own audience, and the
README and docs site list skills per plugin. For the maintainer, the local tasks and
per-plugin dogfooding work in the new layout.

## Acceptance criteria

- [ ] **acceptance-1** The three `plugin.json` files and the marketplace catalog carry one identical version string.
- [ ] **acceptance-2** The repository declares all version-bearing files, so the release publish gate refuses a release in which any of them diverges.
- [ ] **acceptance-3** `task lint`, `task test`, and `task docs` pass in the new layout.
- [ ] **acceptance-4** Each of the three plugins can be launched on its own for dogfooding through a documented command.
- [ ] **acceptance-5** The README and the release notes carry a migration mapping from every old `/claude-home-assistant:<skill>` command to its new plugin namespace.
- [ ] **acceptance-6** Each plugin has its own audience statement, and the root `AUDIENCES.md` is the monorepo umbrella with no open question left about shared versioning.
- [ ] **acceptance-7** The README and the docs site list skills and agents per plugin, in English and German.

## Test hooks

- **acceptance-1** — `jq -r .version` over the three `plugin.json` files and the marketplace catalog — pending
- **acceptance-2** — `.github/release-automation.yml` lists every version-bearing file; `nolte-shared:release-publish-trigger` gate run with one file deliberately diverged — pending
- **acceptance-3** — `task lint && task test && task docs` — pending
- **acceptance-4** — manual: run the documented launch command per plugin — pending
- **acceptance-5** — the mapping's rows compared against the pre-split skill inventory — pending
- **acceptance-6** — `nolte-shared:audience-review` per plugin; read `AUDIENCES.md` for the versioning question — pending
- **acceptance-7** — `task docs` output for both languages; README skill tables — pending

## Consistency notes

First pass 2026-12-24 by `feature-consistency-reviewer@24ed023`. The criteria were
reworded after the check; the check was not re-run on the reworded text.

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

## Risks

- A2 from the requirements artifact: the hard cut assumes no external consumers; if one surfaces before the release, R6 has to be revisited.
- Depends on F-2, F-3, and F-4 being complete; it's the last feature of R-2.

## References

- `project/requirements/three-plugin-split.md` (R4, R6, R8)
