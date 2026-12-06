# VIOLATIONS.md
# fid — Violations Register
# Append only. No violation is ever removed. A violation may be marked
# RESOLVED with date and commit reference.
#
# Severity (eng-principles ENG-STD-006 §2.3):
#   CRITICAL — a MUST is broken now · HIGH — a MUST is degraded
#   MEDIUM — a SHOULD is broken · LOW — debt
# Severities confirmed by the governor on 2026-11-16: HIGH, as for the same
# gaps in phasectl (proposed CRITICAL by the literal §2.3 wording).
#
# IDs: V-ENG-<standard>-<NN> = violation of an eng-principles standard.
#      V-<SPEC>-<NN>         = violation of a fid SPEC (none exist yet).
#
# Evidence is read at main bff71b4 (2026-11-15), before adoption.

## Summary (2026-11-15)

| ID | Standard | Severity | Status |
|----|----------|---------------------|--------|
| V-ENG-002-01 | ENG-STD-002 §1.1 | HIGH | RESOLVED (forward only) |
| V-ENG-004-01 | ENG-STD-004 §6.1 | HIGH | RESOLVED |
| V-ENG-004-02 | ENG-STD-004 §6.1 (JavaScript, shell) | HIGH | RESOLVED |
| V-ENG-005-01 | ENG-STD-005 §1.3, §2.2 | HIGH | RESOLVED (forward only) |
| V-ENG-005-02 | ENG-STD-005 §1.4 | HIGH | RESOLVED (forward only) |
| V-ENG-005-03 | ENG-STD-005 §2.6 | MEDIUM | RESOLVED |
| V-ENG-006-01 | ENG-STD-006 §1 | HIGH | RESOLVED |
| V-ENG-008-01 | ENG-STD-008 §2 (MUST checks) | HIGH (per item, ENG-DEC-013) | RESOLVED |
| V-ENG-008-03 | ENG-STD-008 §2 (`docs`) | MEDIUM | RESOLVED |
| V-ENG-008-02 | ENG-STD-008 §2 (`dependabot`) | HIGH (OpenSSF Scorecard) | RESOLVED |


---

### V-ENG-002-01
SPEC says : ENG-STD-002 §1.1 — "All work passes through five gates, in order. A gate MUST NOT open until the previous one is closed." §4.1 — work that bypassed a gate gets a CRITICAL violation.
Code does : fid ships stamp, check, chain, ttl, calibrate and drift (src/main.rs, `enum Commands`), released as fidmeter 0.1.0 and 0.1.1 (tags v0.1.0, v0.1.1). No RFC or SPEC exists at bff71b4: `git ls-tree -r --name-only bff71b4 | grep -iE 'rfc|spec'` prints nothing. conformance/README.md specifies the scoring formula, with test vectors, but has no RFC, no INV ids, and no RFC 2119 keywords: `grep -cE '\b(MUST|SHOULD|MAY)\b' conformance/README.md` → 0. MILESTONE.md and docs/DISCOVERY.md describe intent but are not gated specs.
Severity  : HIGH (governor, 2026-11-16; proposed CRITICAL). A MUST is broken now, and §4.1 names CRITICAL for this case.
Impact    : The tests (tests/*.rs, bindings/python/tests) have no SPEC invariants to trace to. A change in behaviour cannot be checked against a contract.
Fix       : Backfill (ENG-STD-002 §4.1). Done in #7 (main c3768e1): spec/draft-kumar-fid-00.md describes what was built and is fid's RFC and SPEC (DECISION-001). Every section with MUST, SHOULD, SHALL or REQUIRED is tested or listed as a gap with an issue: spec/traceability.py, 31 sections, spec/TRACEABILITY.md. CI fails if any is untraced, and `spec-ref` requires behaviour changes to cite the draft. Code the draft does not specify was taken out before merge (#19, per-entity baselines, #14).
When      : Before the next feature.
Status    : RESOLVED — 2026-11-15, c3768e1 (#7). Forward only: releases v0.1.0 and v0.1.1 shipped before the gate.
Anchor    : DECISION-001

### V-ENG-004-01
SPEC says : ENG-STD-004 §6.1 — "Each project MUST pin one formatter and one linter per language and run them in CI."
Code does : .github/workflows/ci.yml runs `cargo test`, a vector-drift check, and the Python unittest suite. No formatter or linter is pinned or run, for Rust or for Python. `grep -nE 'fmt|clippy|ruff|black|flake8'` over .github/workflows/*.yml, Cargo.toml and bindings/python/pyproject.toml prints nothing, and there is no rustfmt.toml.
Severity  : HIGH (governor, 2026-11-16; proposed CRITICAL). The MUST is not met at all.
Impact    : Style and lint regressions are caught only if someone runs the tools by hand.
Fix       : The `lint` job in .github/workflows/ci.yml runs rustfmt and clippy (`-D warnings`) from the pinned toolchain 1.99.0, for both crates, and ruff 0.17.5 (check and format) with the rules in ruff.toml. The ruleset `main-branch-integrity` requires `lint`.
When      : 2026-11-17
Status    : RESOLVED
Anchor    : DECISION-001

### V-ENG-005-01
SPEC says : ENG-STD-005 §1.3 — "Every commit MUST carry at least one anchor that resolves to a governed entry". §2.2 — "The default branch is protected. No direct pushes, no force-pushes."
Code does : None of the 43 non-merge commits up to bff71b4 carries an anchor (`git log --no-merges --format=%s bff71b4`), e.g. fe44784 "fid: stamp and check commands, fidelity envelope". 20 non-merge commits went straight to main, the last being 2d30e81 on 2026-10-18 (`git log --first-parent --no-merges bff71b4`). No hooks were installed. GitHub ruleset `main-branch-integrity` (deletion, non_fast_forward, pull_request) has been active since 2026-10-20 (`gh api repos/praveenprk/fid/rulesets/25491223`).
Severity  : HIGH (governor, 2026-11-16; proposed CRITICAL). §1.3 is broken for every commit before adoption.
Impact    : No machine can trace the reasons for changes made before adoption.
Fix       : The `commit-check` workflow (scripts/commit_check.py) checks the PR title and every commit a PR brings to main: format and resolving anchors (DECISION-001). The ruleset requires it once this change is on main. Host protection is already in place. History is not rewritten (append-only). The 33 commits of #7, rebased onto main on 2026-11-15 before this check existed, are free-form like the rest of the history before adoption.
When      : This change.
Status    : RESOLVED (forward only) — 2026-11-16. The ruleset `main-branch-integrity` requires the host check: `commit-check` from fid #18 (99ff3c6), then eng-principles' shared check `commit-check / check` (ENG-DEC-009, DECISION-006). Commits before it remain unanchored.
Anchor    : DECISION-001

### V-ENG-005-02
SPEC says : ENG-STD-005 §1.4 — "Commits MUST NOT carry AI co-author or attribution lines."
Code does : 23 commit messages up to bff71b4 carry a Co-authored-by line (`git log --format=%B bff71b4 | grep -ciE 'co-authored-by'` → 23), e.g. 4ce9c3a, 34f87d0, f369c37 (`Co-authored-by: Claude …`).
Severity  : HIGH (governor, 2026-11-16; proposed CRITICAL). A MUST NOT is broken in 23 commits.
Impact    : The record shows an automated co-author where accountability must rest with the human who signs (ENG-P-11).
Fix       : The `commit-check` workflow refuses a co-author or tool attribution line in any commit a PR brings to main and in the PR description, which a squash merge turns into the commit body (this change). PR descriptions written by an automated contributor end with `Session-Id: <id>` instead (AGENTS.md). History is not rewritten.
When      : This change.
Status    : RESOLVED (forward only) — 2026-11-16. The required host check refuses co-author and tool attribution lines in commits and PR descriptions (fid #18, then ENG-DEC-009, DECISION-006). The 23 commits remain as they are.
Anchor    : DECISION-001

### V-ENG-006-01
SPEC says : ENG-STD-006 §1 — "Every project MUST keep three registers": DECISIONS, VIOLATIONS, and an ICS.
Code does : None existed at bff71b4 (`git ls-tree -r --name-only bff71b4 | grep -iE 'decision|violation|ics'` prints nothing).
Severity  : HIGH (governor, 2026-11-16; proposed CRITICAL). The MUST was not met at all.
Impact    : Decisions and known defects could not be found in one place.
Fix       : Create docs/DECISIONS.md (with DECISION-002..004 backfilled), this register, and docs/conformance/fid-ICS.md.
When      : This change.
Status    : RESOLVED — 2026-11-15, adoption change on branch chore/DECISION-001-adopt-eng-principles (takes effect on merge)
Anchor    : DECISION-001

### V-ENG-008-01
SPEC says : ENG-STD-008 §2 (eng-principles ENG-DEC-011) — MUST checks `contributing`, `security`, `changelog`, `signed`, `msrv`, `py_min`. §3.3 — "A failing MUST is a gap. A project registers its gaps as violations".
Code does : The first audit (eng-principles audit/audit.py, 2026-11-19, main 132746d) fails these six:
            no CONTRIBUTING.md; no SECURITY.md, so no private way to report a vulnerability; no CHANGELOG.md;
            tag v0.2.0 annotated but not signed (`gh api repos/praveenprk/fid/git/tags/<sha>` → verification.verified false);
            rust-version 1.80 in Cargo.toml, but no workflow builds with 1.80;
            requires-python >=3.9 (and abi3-py39 wheels on PyPI), but CI runs only 3.12.
Severity  : Per item, by eng-principles ENG-DEC-013 (governor, 2026-11-22; replaces the MEDIUM ruling of 2026-11-21):
            contributing HIGH (OpenSSF Best Practices MUST); security HIGH (security floor); changelog HIGH (Best Practices MUST, release_notes);
            signed HIGH (OpenSSF Scorecard Signed-Releases); msrv MEDIUM and py_min MEDIUM (ours, no behaviour change). The entry is HIGH, its highest item.
Impact    : An outside contributor finds no contribution or disclosure route. Users cannot verify a release came from the maintainer. The minimum Rust and Python versions are claimed without evidence.
Fix       : contributing, security, changelog: this change (with private vulnerability reporting turned on, 2026-11-19).
            msrv, py_min: CI jobs `msrv` and `python-min` build and test on the declared minimums. 1.80 does not build
            with the locked dependencies (clap 4.6 and indexmap 2.14 need 1.85), so rust-version becomes 1.85 (Q-004).
            signed: the next release tag is signed (AGENTS.md, Releases; Q-002). v0.2.0 is not re-tagged.
            signed, enforced (#30): the `check` job of .github/workflows/release.yml, which every publishing job needs,
            fails unless the tag is annotated and GitHub verifies its signature, so an unsigned tag publishes nothing.
When      : contributing, security, changelog: this change. msrv, py_min: 2026-11-19. signed: next release.
Status    : RESOLVED — 2026-11-25, 6b8c6ad (#32). contributing, security, changelog in #24 (5dbcf7b), msrv and
            py_min in #25 (7ee0817), signed in #32 (6b8c6ad), the last item to close.
Anchor    : ENG-DEC-011

### V-ENG-008-03
SPEC says : ENG-STD-008 §2 — check `docs`: "Public API documented (missing_docs)" (SHOULD; Rust API Guidelines C-CRATE-DOC; severity MEDIUM, ours).
Code does : The eng-principles audit (report 2026-11-22T23:29Z, issue #30) fails `docs` for fid: "public API docs not enforced". At main a460eab, src/lib.rs has no crate doc and no `missing_docs` lint; `RUSTFLAGS="-W missing_docs" cargo check --lib` reports 99 undocumented public items (the crate, and fields, methods, constants and types in calibrate, check, compute, drift, echo, envelope, fast, registry and stamp).
Severity  : MEDIUM (ENG-DEC-013 c: our rule, no behaviour change). Proposed; PK confirms.
Impact    : A user of the fidmeter crate reads the source, not the docs, to learn a field's unit or meaning (e.g. whether a half-life is in seconds, or what a missing baseline means).
Fix       : src/lib.rs gains a crate doc and `#![warn(missing_docs)]`; the 98 items gain doc comments. The `lint` job runs clippy with `-D warnings`, so a new undocumented public item fails CI.
When      : 2026-11-25
Status    : RESOLVED — 2026-11-25, e1882ed (#33)
Anchor    : ENG-DEC-011

### V-ENG-008-02
SPEC says : ENG-STD-008 §2 — check `dependabot`: "Automated dependency updates" (SHOULD; severity HIGH by OpenSSF Scorecard Dependency-Update-Tool, ENG-DEC-013). ENG-DEC-015: a failing HIGH check is fixed or registered as a violation.
Code does : The eng-principles audit (report 2026-11-22T23:29Z, issue #30) fails `dependabot` for fid: "no automated dependency updates". At main a460eab there is no .github/dependabot.yml and no renovate config (`git ls-tree -r --name-only a460eab | grep -iE 'dependabot|renovate'` prints nothing).
Severity  : HIGH (OpenSSF Scorecard: Dependency-Update-Tool, High; ENG-DEC-013 a). Proposed; PK confirms.
Impact    : A fixed version of a Rust crate, the maturin build backend or a pinned action reaches fid only if someone notices it by hand. `cargo audit` (CI job `supply-chain`) reports known advisories but proposes no update.
Fix       : .github/dependabot.yml proposes weekly updates for cargo (/ and /bindings/python), pip (/bindings/python, the build requirements in pyproject.toml), npm (/, the CI lint tools of #34) and github-actions. Updates arrive as pull requests into `main`; PK merges them (security-related).
When      : 2026-11-25
Status    : RESOLVED — 2026-11-25, f5ccafc (#31)
Anchor    : ENG-DEC-011

### V-ENG-004-02
SPEC says : ENG-STD-004 §6.1 — "Each project MUST pin one formatter and one linter per language and run them in CI." ENG-DEC-015 (Q-003): code is any executable text, inline `<script>` included; the audit's `fmt_lint` check asks for a formatter and a linter for each language found.
Code does : The eng-principles audit (report 2026-11-22T23:29Z, issue #30) fails `fmt_lint` for fid: JavaScript is detected in the inline `<script>` blocks of site/page.html and site/shell.html, and no JavaScript formatter or linter runs in CI. spec/build.sh (POSIX sh) is not checked either: at main a460eab, `grep -nE 'prettier|eslint|biome|shellcheck|shfmt' .github/workflows/*.yml` prints nothing. Rust and Python are covered (V-ENG-004-01).
Severity  : HIGH (OpenSSF Best Practices MUST: warnings; ENG-DEC-013 b). Proposed; PK confirms.
Impact    : A broken or careless change to the site's scripts or the draft's build script is caught only by eye. Running the tools found one shellcheck warning in spec/build.sh (SC2100, an unquoted assignment shellcheck reads as arithmetic).
Fix       : The `lint` job in .github/workflows/ci.yml runs, pinned: shellcheck 0.10.0 and shfmt 3.12.0 on spec/build.sh (as eng-principles pins them); Prettier 3.10.1 on site/*.html (.prettierrc.json) and ESLint 10.15.0 with eslint-plugin-html 8.2.1 on their inline scripts (eslint.config.mjs, ESLint's recommended rules). The npm tools and every transitive dependency are pinned by package.json and package-lock.json and installed with `npm ci`. The pages are reformatted once by Prettier; the scripts' syntax trees are unchanged. spec/build.sh quotes the assignment.
When      : This change.
Status    : RESOLVED — on merge of this change (#30).
Anchor    : ENG-DEC-015

### V-ENG-005-03
SPEC says : ENG-STD-005 §2.6 (ENG-DEC-015, Q-005, Q-007) — "A release (a promotion to `stable` and its tag) MUST NOT happen without a release record stating: the commit released; every required check's result at that commit; the open violations; and who authorised the release." "A project's AGENTS.md MUST record which roles, human or automated, may merge into `main` and which may release." §2.3 restates who may merge into `main` in role-neutral words.
Code does : At main 6b8c6ad, AGENTS.md Releases has no release record step; its tag message lists only the release name and anchors. AGENTS.md Roles says only "an automated contributor may merge its own pull request", not the role-neutral rule, and does not say that an automated contributor never releases. CONTRIBUTING.md does not say who merges. No release has happened since ENG-DEC-015 (v0.2.0 predates it), so no release lacks a record yet.
Severity  : MEDIUM (ENG-DEC-013 c: our rule, no behaviour change, no release affected yet). Proposed; PK confirms.
Impact    : The next release could be promoted and tagged with no record of what was checked, which violations were open, or who signed it off.
Fix       : AGENTS.md Roles states who may merge into `main` and who may release, in ENG-DEC-015's words. Releases gains the release record (docs/templates/release-record.md): drafted in the promotion pull request, approved there by PK, and used as the signed tag's message and on the release page. Promotion goes through a pull request from `main` (§2.4). CONTRIBUTING.md says who merges.
When      : This change.
Status    : RESOLVED — on merge of this change.
Anchor    : ENG-DEC-015
