---
id: F-3
title: Shared spec base via inherits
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
---

## Description

Whichever of the three plugins someone installs, the skills in it rely on the same
shared rules — naming conventions, the upstream-docs verification rule, and the shared
architecture foundations — without those specs being copied into each plugin. The base
specs live once in the monorepo `spec/` tree.

Requirement R5 names the `inherits:` mechanism as the way plugins reference the base.
The consistency check found that the mechanism as specified today doesn't cover this
shape (see Consistency notes), so how a plugin reaches the base is an open question this
feature has to settle before it can leave `draft`. The English-canonical plus
German-translation contract stays intact for every spec the restructure touches.

## Acceptance criteria

- [ ] **acceptance-1** Each base spec (`naming-conventions`, `upstream-docs-verification`, and the shared architecture foundations) exists exactly once in the monorepo `spec/` tree.
- [ ] **acceptance-2** The list of which specs form the base and which are owned by a single plugin is documented in one place.
- [ ] **acceptance-3** With only one plugin installed, every spec reference made by that plugin's skills and agents resolves, including references to base specs.
- [ ] **acceptance-4** No plugin's source tree contains a hand-maintained copy of a base spec.
- [ ] **acceptance-5** Every spec touched by the restructure still has its `en.md` and `de.md`, and the translation drift check reports no drift.

## Test hooks

- **acceptance-1** — `find` for each base-spec topic directory across the tree — pending
- **acceptance-2** — the base-spec list in the spec configuration or `spec/README.md` — pending
- **acceptance-3** — resolve every `spec/...` reference in each plugin's `SKILL.md` and agent files against what that plugin can reach when installed alone — pending
- **acceptance-4** — content-hash comparison of base specs against each plugin's source tree — pending
- **acceptance-5** — `nolte-shared:spec` drift check over `spec/` — pending

## Consistency notes

First pass 2026-12-24 by `feature-consistency-reviewer@24ed023`. The criteria were
reworded after the check; the check was not re-run on the reworded text.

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

## Risks

- R5 as confirmed ("spec-only `inherits:`, no fourth marketplace entry") may be unsatisfiable under the mechanism spec; the requirement may have to go back through `requirements-elicit`.
- "Shared architecture foundations" isn't enumerated in the requirements; acceptance-2 forces the list to be decided.
- Depends on F-2: the layout verification decides which options below are available.

## Open questions

- How does a plugin installed alone reach the base specs? Candidates: extend the hub's inherited-spec-layer spec to allow an in-monorepo layer; ship the base as a fourth, spec-only marketplace entry (reverses part of R5); or generate the base into each plugin payload at release time from the single source (the source stays single, the payload carries a generated copy).

## References

- `project/requirements/three-plugin-split.md` (R5, R7)
- claude-shared `spec/project/portfolio-inherited-spec-layer/en.md`
