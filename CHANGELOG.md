# Changelog

## 2026.12.13

- `plan close <plan>` now deletes a finished plan, its logs and their empty
  folders. `--check` only reports; `--delete` is gone.
- `plan close` also finishes a plan someone marked `done`, `closed` or
  `complete`, and `plan status` can set such a plan back to `pending`.
- A problem in one plan file no longer stops plan and log commands. Each
  command does its work, then lists the problems left to fix on stderr. The
  audit still fails on them. Two plans with the same id stop commands on that id.
- A problem in the plan's own file is listed as a `plan close` blocker.

## 2026.12.12

- Add `plan criterion list` and `plan criterion status` so plans finish with
  commands only (#38). A criterion with a step's id follows that step, and a
  plan whose steps are all done or criteria all met moves to `pending` itself.
- `plan close` names the command for each open item, and `--delete` removes the
  plan folders it leaves empty, never a configured plan root.
- Write plan and log files with LF line endings on every platform.
- Add the "Write For People" section to the documentation standard and a
  warning-only `docs.prose` audit scope that suggests plain words for process
  words such as "gate", "provenance" and "oracle".
- Move the TypeSpec template to TypeSpec 1.19.0, which uses `tar` 8 and clears
  new high-severity `tar` advisories in its dependency audit.

## 2026.10.26

- Accept one exact Cargo formatter command selecting every package in a proven
  named-root workspace with literal in-root members. Preserve isolated package
  coverage, full-all fallback, ownership boundaries and all non-format gates.
- Refuse omitted or foreign packages, duplicate selectors or members, workspace
  redirects, hidden internal dependency targets and unreadable or linked scope.
- Read only direct external Cargo package identities within fixed count/byte
  budgets, rejecting redirects that could hide automatic workspace members.
- Refresh the Lit template Vite/Vitest patch releases and both templates'
  vulnerable Undici/fast-uri resolutions so dependency audits remain enabled.

## 2026.10.22

- Use Certifi 2026.10.19 or newer for the optional PyPI freshness check,
  excluding inherited system roots and certificate environment overrides.
- Require uv 0.13.4 or newer, build isolated environments with uv, and refresh
  Linux CI certificates before dependency installation.
- Pin CI to Node 24.22.1 and ship patched Node engine floors and install guards
  in both executable templates.

## 2026.10.8

- Accept an exact owned-package Cargo formatting lane for explicitly isolated
  single-package Rust roots, preserving full formatting for other workspaces.
- Refuse ambiguous workspace scopes, internal dependency/override paths,
  additional manifests, misleading command text and unprovable filesystem or
  input-resource boundaries.
- Keep compilation, Clippy, strict hygiene, test and rustdoc gates unchanged.
- Refresh the Lit template's locked source-map-js dependency to patched 1.2.2
  so full release signoff clears GHSA-68fv-2mgg-jv7q.

## 2026.10.1

- Allow fully completed pending plans to pass the canonical
  `dev-std plan close` workflow without a direct frontmatter edit.
- Continue to block closeout for plans whose status is `blocked`, while
  preserving the existing step, exit-criterion, dependency, and explicit
  deletion checks.
- Refresh the TypeSpec reference template's transitive `undici` override to
  7.30.0 after the release audit identified new high-severity advisories.

## 2026.9.27

- Establish TypeSpec as the independent structural authority for new
  Wavenumber-owned cross-language and cross-process contracts, with opt-in
  contract-unit audits and a self-contained generated-projection template.
- Add platform-neutral activity, centralized backend-client, and preferred Lit
  application standards with accepted ADRs, traceable requirements, and public
  capability summaries.
- Ship a copy-owned Lit activity application demonstrating typed nested
  workflows, lifecycle/leave state, browser adapters, root switching, shell
  profiles, centralized transport, swappable themes, JetBrains Mono, and
  approved Wavenumber rotating backgrounds.
- Add opt-in application audits for rendering-independent activity kernels,
  centralized network construction, exact Lit pinning, strict design tokens,
  declared paths, and signoff commands.
- Add `dev-std template list` and `template copy` for version-matched TypeSpec
  and Lit references, including clean-copy executable release validation.
- Document how this repository applies its own capability guidance and provide
  complete maintainer build, live frontend, nested signoff, packaging, and
  installed-wheel validation instructions for both executable references.
- Keep a reference-only recovery control available while previewing headerless
  shell profiles, and apply dark/light color-scheme-aware styling to the shell
  selector and its native option popup.
- Exclude stock-licensed backgrounds without explicit raw public-template
  redistribution rights and enforce bundled asset checksums in release signoff.

## 2026.9.8

- Rewrite local links in generated governance HTML relative to their generated
  pages, including links to other generated governance records, ordinary
  repository files, and embedded plan-log content.
- Resolve typed metadata references to governance source documents through
  their generated HTML pages and allow ordinary ADR/requirement index README
  links without weakening the raw-governance-source policy.

## 2026.9.6

- Add `dev-std plan close` as the canonical guided closeout workflow, with
  concrete readiness blockers and explicit `--delete` removal of only the
  completed plan and its attached temporary logs.
- Allow profiles to resolve governed build, test, and signoff command roles
  through validated repository-relative paths while preserving existing
  defaults and reporting command-path failures once.

## 2026.8.12

- Add issue #28's enforceable Rust source-shape policy with pinned Clippy
  thresholds, Tree-sitter parsing, strict and ratcheted signoff, reviewed
  value-bounded exceptions, trait-qualified identities, exact test
  classification, workspace coverage, starter templates, and boundary fixtures.
- Prefer Bazel/Bzlmod for greenfield C++ builds while keeping CMake/Ninja as a
  permitted, audited compatibility option for C++ and mixed-mode projects.

## 2026.8.11

- Support normal GIL-enabled CPython 3.12 through 3.14 and validate the latest
  supported interpreter in CI and release workflows.
- Keep generated package metadata on the Twine-compatible 2.4 contract while
  the packaging toolchain adds Core Metadata 2.5 support.

## 2026.7.18

- Add release-mode artifact audit support for promoted release payload catalogs,
  bounded distribution globs, declared metadata checks, and release-channel
  signoff.
- Add greenfield TypeScript profiles with strict compiler guardrails,
  JSONC-aware local `tsconfig` inheritance, package-script checks, and
  migration/exception metadata for JavaScript ports.
- Add Rust application and firmware profiles with Cargo/rustup metadata checks,
  per-package unsafe lint governance, workspace inheritance support, embedded
  target/runner metadata, and explicit Cargo signoff lanes.
- Document TypeScript and Rust standards, update public CLI/config/interface
  contracts, and close the completed active Rust plan into durable governance
  records.

## 2026.7.16

- Delegate the `tests` audit scope to Rack native audit from
  `wn-rack>=2026.7.16` instead of maintaining a duplicate Rack manifest parser.
- Keep dev-std-owned test-suite policy for explicit configured roots, mapped
  Rack audit failures, upgrade guidance when Rack audit support is missing, and
  the `signoff` concern on configured signoff strata.
- Add CLI command governance and reusable JSON Schema contract validation for
  command manifests and future schema-backed contracts.
- Document the Rack/dev-std test-audit ownership boundary and the deferred
  strict Rack metadata migration.

## 2026.7.15

- Improve plan, log, ADR, and requirement CLI text output with padded terminal
  spacing, scan-friendly sections, wrapped descriptions, and clearer status
  summaries while keeping JSON output machine-readable.
- Add Rack-backed test-suite governance and a required
  `docs/test-strategy.html` audit so packages document their high-level test
  architecture beyond Rack manifests.
- Add required plan closeout review of new test runtime impact before external
  review, with migration guidance for existing active plans.
- Add governance-first CI guidance and wire this repository's CI/release
  workflows to run `dev-std audit .` before expensive validation.
- Expand the config schema to match the implemented config surface, including
  workspace roots, configured scopes, Rack test governance, plan ignores,
  generated governance output, compatibility pruning, and PR hygiene.
- Retire the issue-19 temporary plan chain after independent review and full
  signoff.

## 2026.7.14

- Add `standard_version` config alignment checks, configured audit scopes,
  workspace member aggregation, and optional PyPI upstream-version warnings.
- Run only the checks needed for requested audit scopes so large workspace
  audits do not pay setup cost for unrelated governance areas.
- Keep upstream-version probes warning-only when PyPI or an intermediary
  returns malformed HTTP protocol responses.
- Move browser/web policy checks into a dedicated module without changing
  their behavior.
- Document pinned PyPI `wn-dev-std` usage for downstream governance CI and
  repair the local release policy guidance.
- Add the JSON Contract Standard for root `type`/`version`, nested `kind`,
  schema-labeled compatibility files, JSON Schema artifacts, and Pydantic
  usage.
- Require active plans to include a closeout governance-doc audit and external
  review as both steps and exit criteria, and order final review after the
  design-doc/ADR/requirement alignment checkpoint.
- Fail attempted plan closeout states such as `done`, `closed`, `complete`,
  and `finished` with guidance to move durable information into design docs,
  ADRs, requirements, tests, or release notes before deleting the active plan.
- Document vendor-manifest compatibility, signoff checklist expectations,
  Python 3.12 pin rationale, and squash/no-linear-history PR policy.
- Close the completed standards-governance issues and leave release-mode
  artifact audit and CLI/config-validation tooling for follow-up slices.

## 2026.7.2

- Add durable governance audits for ADRs, requirements, domains, governed
  surfaces, traceability refs, generated governance links, artifacts, vendors,
  release channels, and build docs.
- Add canonical `docs/build.html` / `docs/build.md` build-document governance
  with required setup, invocation, output, and signoff coverage.
- Add artifact, vendor, and release governance catalogs under
  `docs/governance/`, with tracked-file-first audits that avoid local build
  output false positives.
- Add generated governance HTML and link resolution for plans, logs, ADRs,
  requirements, and governance catalogs.
- Add ADR and requirement create/list/show commands and stricter plan/log
  lifecycle checks with structured steps, exit criteria, and step-linked logs.

## 2026.7.1

- Make the `zephyr-firmware` formatter policy inherit the upstream C++
  clang-format baseline instead of using a separate Attach/right-pointer
  formatter.
- Update the Zephyr clang-format template and conformance tests so firmware
  projects use Allman braces, left pointer alignment, sorted includes, and
  preserved include blocks consistently with C++ projects.

## 2026.6.29

- Add `[documentation.plans].ignore` for project-relative legacy paths that
  should be skipped by the plan/log hygiene audit during migration.
- Keep configured plan roots strict even when an ignored path overlaps a plan
  root.
- Document the plan-ignore migration setting.

## 2026.6.28

- Add structured plan exit criteria as a first-class plan metadata surface.
- Require active/pending/blocked plans to declare `[[exit_criteria]]`.
- Report exit-criteria status from `dev-std plan list` and
  `dev-std plan show`.
- Make newly created plans include a default pending signoff exit criterion.
- Configure `wn-dev-std` as a PyPI-published package.

## 2026.6.27

- Add `dev-std log show` for reading one compliant plan work log by globally
  unique log id.
- Release the first plan/log hygiene workflow slice with stricter plan-root
  Markdown metadata checks, structured plan steps, log attachment validation,
  and read/write helper commands.
- Document package-scoped plan audits, root discovery, active plan lifecycle,
  and the intended non-destructive boundary for plan/log commands.

## 2026.6.22

- Add a public PR hygiene standard for linked issues, Conventional Commit PR
  titles and commit subjects, emoji rejection, and AI-vendor attribution
  rejection.
- Add reusable GitHub workflow and pull request template files under
  `docs/templates/github/`.
- Add an opt-in `[pr_hygiene]` conformance check that verifies downstream repos
  have installed the public PR hygiene workflow and template.

## 2026.6.14

- Allow JavaScript profiles to use a foldered canonical standard design doc at
  `docs/design/standards/javascript.html` while preserving the legacy
  `docs/design/javascript-standard.html` path.
- Add `[documentation.standard_docs].javascript` for projects with deliberate
  custom design-doc layouts.
- Document the configuration schema and add regression tests for legacy,
  foldered, configured, and missing JavaScript standard doc paths.

## 2026.6.12

- Add the `zephyr-firmware` profile with west-based build-loop expectations,
  app-owned source signoff, target-toolchain notes, and embedded C/C++
  complexity gates.
- Add reusable C/C++ and Zephyr `signoff.toml` templates.
- Make canonical native new-code complexity explicit:
  `max_cyclomatic_complexity = 10`.
- Add native signoff configuration checks for complexity, file size, function
  size, clang-format mode, clang-tidy mode, and Lizard enforcement.
- Document the Rack/signoff quality model, including the public `wn-rack` PyPI
  package and the expectation that every project has an `L99_signoff` gate.

## 2026.6.10

- Allow local root `.env` files to pass `wn-dev-std check` only when Git reports
  them as untracked and ignored.
- Require C/C++ profiles to expose a Lizard-based native complexity gate under
  `tests/`.

## 2026.6.9

- Add the C/C++ fixed-width integer spelling rule to the `cpp-library`
  standard.
- Require C/C++ profiles to configure clang-tidy `google-runtime-int` as an
  error so owned code uses `std::int32_t`, `std::uint32_t`, `std::int64_t`, and
  `std::uint64_t` instead of `short`, `long`, or `long long`.

## 2026.6.7

- Codify HTML design-doc status markers with `draft`, `proposal`,
  `accepted`, and `superseded` states.
- Add a `wn-dev-std check` design-doc status gate that fails unmarked or
  invalid HTML design docs and reports draft/proposal docs for release signoff.
- Add the documentation standard design page and mark the reference design docs
  as accepted.

## 2026.6.4

- Add the initial working `wn-dev-std` Python package and CLI.
- Define the first strict Python development baseline with Rack, Ruff, Pyright,
  Hatchling, committed lockfiles, HTML design docs, JSON contracts, and
  release metadata signoff.
- Add the initial `cpp-library` profile with CMake, Ninja, clang-format,
  clang-tidy, CTest, warnings, sanitizer, ABI, and public/private header rules.
- Add the initial `python-native-wasm` mixed-mode profile modeled on Geometer
  for packages with CMake/C++, platform wheels, and WASM artifacts.
- Add the initial `csharp-app` profile for SDK-style C# application and
  host-plugin projects.
- Add `javascript-web-app` and `python-js-app` profiles for no-build browser
  apps, CSS/JS hygiene ratchets, and FastAPI-style Python-served frontends.
- Codify checked JavaScript/JSDoc, deterministic `node:test` coverage,
  CSS custom-property tokens, owned `wn-*` Web Components, JS-to-WASM wrapper
  tests, and simple command verbs for no-build web projects.
- Add configurable compatibility-pruning checks for retired environment
  variables, setup aliases, and other legacy surfaces.
- Add CI and model release-validation workflows for public Python packages,
  without publishing `wn-dev-std` itself to PyPI.
