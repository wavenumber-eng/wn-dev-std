# wn-dev-std

`wn-dev-std` is a development standards reference package. It gives projects
strict baselines for packaging, tests, documentation, governance, release
hygiene, and agent-readable repo structure.

The repository is also a working example. It installs as a Python package and
exposes a small CLI whose code, docs, contracts, tests, and release metadata are
kept in sync by Rack signoff.

## Status

This repository is a model/reference package and is published to PyPI as
`wn-dev-std`. Python, C++, C#, JavaScript, TypeScript, Rust, mixed
Python/native/WASM, and Zephyr profiles are present. Future C profiles will
reuse the same base rules when added.

## Start Here

Agents and maintainers should start with the design docs, not by inferring
policy from source layout:

- [Audit Standard](docs/design/audit-standard.html): signoff scopes and how
  `dev-std audit` is intended to fail.
- [Documentation Standard](docs/design/documentation-standard.html): ADR,
  requirement, plan, log, domain, surface, fixture, and generated HTML rules.
- [CLI Standard](docs/design/cli-standard.html): command inventory,
  parser/design parity, and CLI contract governance.
- [CLI Design](docs/design/cli.html): this package's public command surface.
- [CI Standard](docs/design/ci-standard.html): governance-first CI gating for
  GitHub Actions and GitLab CI.
- [Artifact And Vendor Governance](docs/design/artifact-vendor-governance.html):
  build outputs, release channels, vendored code, and generated source.
- [JSON Contract Standard](docs/design/json-contract-standard.html): JSON
  object identity, schema-labeled files, JSON Schema artifacts, and Pydantic
  usage.
- [TypeSpec Contract Standard](docs/design/typespec-contract-standard.html):
  independent contract authority, projections, compatibility, and conformance.
- [Activity Application Standard](docs/design/activity-application-standard.html):
  platform-neutral typed workflows, lifecycle, state, and registration.
- [Backend Client Standard](docs/design/backend-client-standard.html): centralized
  transports, semantic clients, HTTP, SSE, WebSockets, and polling.
- [Web Application Standard](docs/design/web-application-standard.html): preferred
  Lit shell, design language, theme, and background model.
- [Architecture](docs/architecture.html): Rack, strata, and release signoff
  model.

Every package that adopts this standard should run `dev-std audit .` from its
package signoff path. In Rack-based repositories, wire that invocation into
`L99_signoff` so local testing and CI fail when governance or documentation
drifts.

## Install

For normal tool use:

```bash
uv tool install git+https://github.com/wavenumber-eng/wn-dev-std.git
dev-std --version
```

or from PyPI:

```bash
uv tool install wn-dev-std
dev-std --version
```

For one-shot use:

```bash
uvx --from git+https://github.com/wavenumber-eng/wn-dev-std.git dev-std --help
```

For local development:

```bash
uv sync --all-extras
uv run dev-std audit .
uv run rack run --all
```

The repository also contains independently runnable TypeSpec and Lit reference
projects. Maintainers changing either template must run its local
`npm run signoff`; the complete commands, live Vite workflow, packaging model,
and release checks are in [Build Documentation](docs/build.html).

The installed command is `dev-std`. The older `wn-dev-std` command remains as a
compatibility alias for existing repositories and CI jobs.

This package supports normal GIL-enabled CPython 3.12 through 3.14. CI exercises
the newest supported interpreter while release signoff also checks clean
installation on the lower supported minors. Free-threaded Python builds are not
currently part of the support contract.

## Rack Model

Projects using this standard should use the Rack model for validation structure.
Rack keeps test and signoff intent explicit through suite manifests, ordered
strata, lanes, concerns, dependencies, and durable result artifacts.

The public Rack package is [`wn-rack`](https://pypi.org/project/wn-rack/). The
distribution name is `wn-rack`; the command is `rack`.

Python projects should add `wn-rack` to their development or test dependency
group, then commit a `tests/rack.toml` suite manifest:

```bash
uv add --dev wn-rack
```

Non-Python projects should still follow the same model: keep `tests/rack.toml`
and stratum manifests in the repository, then run Rack from the project's
standard Python/tooling environment or CI image.

In this repository, the working Rack/signoff example lives under `tests/`, with
the suite manifest at `tests/rack.toml`.

Every project needs a signoff gate. In Rack suites this is generally an
`L99_signoff` stratum that runs the release-facing checks for the repository.
The exact checks vary by profile, but signoff should include measurable gates
such as complexity, file size, function size, formatting, static analysis,
documentation status, contract checks, release metadata, and any project-local
ratchets. `dev-std audit .` should be one of those gates for any package using
dev-std governance.

## Use Cases

- Start a new strict Python package with known development-standard defaults.
- Check whether a repository has required public project hygiene files.
- Provide agents with a concrete example of Rack, signoff, docs, contracts, and
  release metadata working together.
- Explain the quality model behind Rack orchestration and release signoff.
- Serve as the base vocabulary for future C/C++/C#/JS/Rust/Zephyr standards.
- Start contract-bearing and workflow-oriented applications from executable,
  version-matched TypeSpec and Lit activity templates.

## CLI Examples

Show version and major internal dependency versions:

```bash
dev-std version
dev-std --version
```

Print the current Python standard summary:

```bash
dev-std standard
dev-std standard --format json
dev-std standard --profile cpp-library
dev-std standard --profile python-native-wasm
dev-std standard --profile csharp-app
dev-std standard --profile javascript-web-app
dev-std standard --profile python-js-app
dev-std standard --profile typescript-web-app
dev-std standard --profile python-ts-app
dev-std standard --profile rust-app
dev-std standard --profile rust-firmware
dev-std standard --profile zephyr-firmware
dev-std standard --capability typespec-contracts
dev-std standard --capability activity-application
dev-std standard --capability backend-integration
dev-std standard --capability lit-web-application
```

List or copy the project-owned references shipped with the installed version:

```bash
dev-std template list
dev-std template copy typespec-contract ./contracts
dev-std template copy lit-activity-web ./frontend
```

Run the repository audit checks against the current repo:

```bash
dev-std audit .
dev-std audit . --format json
dev-std audit . --scope docs.release --mode release
dev-std audit . --scope docs.plans
dev-std audit . --scope docs.cli
dev-std audit . --scope docs.test_strategy
dev-std audit . --scope tests
dev-std audit . --scope contracts
dev-std audit . --scope application
dev-std audit . --check-upstream-version
```

Configured repositories must declare the standard version they target:

```toml
standard_version = "2026.10.1"
profile = "python-package"

[tests]
roots = ["tests"]
signoff_strata = ["L99_signoff"]
```

When the config has `enabled_scopes`, `dev-std audit .` runs those scopes by
default and still runs the unfiltered config-version check. Passing a targeted
scope set is partial governance adoption, not full profile conformance:

```toml
standard_version = "2026.10.1"
profile = "zephyr-firmware"
enabled_scopes = ["docs.plans"]
```

Workspace roots aggregate explicitly registered package/application policy
boundaries. Members are policy boundaries, not every build target:

```toml
standard_version = "2026.10.1"
kind = "workspace"

[workspace]
members = ["bom_cruncher", "lib_cruncher", "panel-monkey"]
```

Profiles may keep governed command entrypoints below the repository root:

```toml
[commands]
build = "scripts/build/build.ps1"
test = "scripts/test/test.ps1"
signoff = "scripts/signoff.ps1"
```

Each configured command must be a normalized relative path to a file inside
the audited repository. Absolute paths, parent traversal, directories, missing
files, backslash separators, and non-normalized paths fail with a single
`command entrypoints` diagnostic. Omitted roles retain profile defaults; for
example, `csharp-app` continues to use root `build.ps1` unless `build` is set.

GitHub Actions should run this governance gate before expensive platform jobs,
and every expensive job should be gated on that first result. GitLab pipelines
should use the same shape with a first `governance` stage and later jobs using
`needs: ["governance"]`. Use a pinned PyPI release that matches
`standard_version`:

```bash
uvx --from wn-dev-std==2026.10.1 dev-std audit .
```

The `check` command is a compatibility alias for `audit`:

```bash
dev-std check .
```

Read and update compliant active plans and attached logs from anywhere inside a
package:

```bash
dev-std plan list
dev-std plan show pcb-a0
dev-std plan create pcb-a0 --title "PCB A0"
dev-std plan status pcb-a0 blocked
dev-std plan close pcb-a0 --check
dev-std plan close pcb-a0
dev-std plan step add pcb-a0 audit --title "Audit old plans"
dev-std plan step list pcb-a0
dev-std log list
dev-std log list pcb-a0
dev-std log show pcb-a0-2026-06-27-001
dev-std log create pcb-a0 audit --body "Captured cleanup notes."
dev-std log create pcb-a0 audit --body-file notes.md
dev-std adr create core-adr-0001 --domain core --title "Record Decisions"
dev-std requirement create core-req-0001 --domain core --title "Audit Requirements"
```

CLI output leaves a blank padding line before the first content line and a
blank padding line after the final content line, including JSON and help output.

ADR and requirement text reads follow the same pretty-print conventions as plan
lists: `adr list` and `requirement list` start with the discovered root, an
indented status summary, status sections, and record entries with colored TTY
status badges and record ids. Titles and paths render on indented continuation
lines to keep terminal rows narrow, while JSON output remains the stable
machine-readable form.

Generate governance browse pages and resolve stable governance refs in
hand-authored HTML docs:

```bash
dev-std gov html --output docs/generated/governance
dev-std gov resolve --output docs/generated/governance --write
dev-std audit . --scope docs.links
```

## Python Baseline

Pure Python packages use:

- `uv` for environment, locking, and tool workflows
- `wn-rack` from PyPI as the standard test/signoff orchestrator
- committed `uv.lock`
- `pyproject.toml` with Hatchling
- Rack for test orchestration
- Ruff and Pyright
- strict typing
- HTML design docs with explicit `data-doc-status` markers and JSON contracts
- JSON object contracts with root `type` plus `version` for durable payloads,
  `kind` for nested variants, and documented JSON Schema artifacts
- date-based releases
- GitHub Release published events for release validation
- optional PyPI trusted publishing for projects that choose that distribution
- CI on Ubuntu, Windows, and macOS

## C++ Baseline

The first native profile is `cpp-library`, modeled on the Geometer and
`altium_monkey_cpp` C++ conventions.

C++ projects use:

- Bazel as the preferred greenfield build option, using Bzlmod,
  `MODULE.bazel.lock`, `.bazelversion`, `.bazelrc`, and owned `BUILD.bazel`
  targets
- Rack lanes for `bazel build //...`, `bazel test //...`, and
  `compile_commands.json` generation
- CMake, CTest, and `CMakePresets.json` as a permitted compatibility option;
  CMake projects use Ninja and `CMAKE_EXPORT_COMPILE_COMMANDS=ON`
- committed `.clang-format` and `.clang-tidy`
- clang-format style based on LLVM, Allman braces, 4-space indentation, 100
  columns, left pointer alignment, sorted includes, and preserved include
  blocks
- fixed-width integer spellings in owned C/C++ code
  (`std::int32_t`, `std::uint32_t`, `std::int64_t`, `std::uint64_t`) instead
  of `short`, `long`, or `long long`
- compiler warnings on owned code, with release-facing CI treating warnings as
  errors where feasible
- Rack strata for native foundation, algorithms, CLI/API integration, and L99
  release signoff

## Zephyr Firmware Baseline

The first embedded profile is `zephyr-firmware`. It inherits the C/C++ native
rules and adds Zephyr-specific build-loop expectations:

- app-local `build` scripts that enable `CMAKE_EXPORT_COMPILE_COMMANDS=ON`
- application-owned source roots checked first, excluding Zephyr, west modules,
  generated files, vendor code, and build outputs
- `signoff.toml` with Lizard as the failing complexity gate
- canonical new-code `max_cyclomatic_complexity = 10`
- clang-format in the prebuild report/fail lane
- clang-tidy in the postbuild report/fail lane using the active compile
  database
- documented target-toolchain gaps, such as Xtensa clang-tidy support

## Mixed-Mode Baseline

The first mixed-mode profile is `python-native-wasm`, modeled on Geometer-style
packages that combine Python wrappers, Bazel- or CMake-owned C++ native builds, platform wheels,
and WASM runtime artifacts.

Mixed-mode packages add:

- Bazel as the preferred native graph, or CMake and CTest as the permitted
  compatibility graph
- grouped committed runtime artifacts under `dist/native/<platform>/` and
  `dist/wasm/<target>/`
- documented custom wheel hooks when platform wheels bundle executables
- native validation before package validation
- installed-wheel smoke tests that prove the bundled executable is used
- separate CI lanes for Python, native, platform wheels, WASM, and release
  validation

## TypeSpec Contract Authority

TypeSpec is an independent, cross-cutting capability rather than a web or
language-pair profile. New Wavenumber-owned contracts that cross a process or
language boundary require a TypeSpec authority unless a reviewed exception
identifies an upstream authority, unsupported/lossy construct, and review
trigger. This includes HTTP and event APIs, configuration files, command
envelopes, persisted interchange objects, worker protocols, and native/local
service boundaries.

Generated JSON Schema, OpenAPI, Python, Rust, TypeScript, or other artifacts are
projections, not competing definitions. Projects generate only the projections
their consumers use, pin compiler and emitter versions, keep generated files
read-only, check freshness, and prove required projections with real consumer
evidence. TypeSpec owns structure; handwritten domain code owns behavior,
effects, transactions, and non-structural invariants.

Declare contract units under `[contracts]` and audit them independently with
`dev-std audit . --scope contracts`. The copy-owned reference is
`docs/templates/typespec-contract/` or `dev-std template copy
typespec-contract <destination>`.

## Activity-Oriented Applications

The preferred workflow model is a small platform-neutral
`Activity<Input, Output>` stack: `push` retains a caller and passes typed input,
`pop` returns a typed result, cancellation is distinct from success, and root
switching has no return path. Activities own frame-local state and resources,
register only at a composition root, communicate through public definitions and
results, and never reach into sibling implementations, stores, views, or DOM.
This concept applies to web, native desktop, terminal, and other hosts.

For new TypeScript applications that need reusable stateful components, Lit is
the preferred—not mandatory—web component choice. The canonical web reference
adds centralized backend clients, browser adapters, shell profiles, a swappable
token/theme module, JetBrains Mono, and approved Wavenumber rotating
backgrounds. Raw network construction stays in transports; raw design values
stay in governed theme primitives. Declare `[web_application]` and use
`dev-std audit . --scope application` for strict greenfield enforcement.

The executable reference is `docs/templates/web/lit-activity/` or
`dev-std template copy lit-activity-web <destination>`. Its guides explain the
activity lifecycle, state ownership, adding an activity, backend protocols,
shell profiles, host navigation, theming, and asset provenance without
requiring prior study of ALX.

## JavaScript Web Baseline

The first browser profile is `javascript-web-app`, with `python-js-app` for
FastAPI-style packages that serve the browser runtime. These are compatibility
profiles for no-build browser apps and existing checked-JavaScript ports. New
browser and JavaScript-facing library projects should start from the TypeScript
profiles below.

Web apps use:

- no-build HTML, CSS, and browser JavaScript by default
- optional Node tooling only when dependencies, bundling, or browser test
  infrastructure justify it
- checked JavaScript through `jsconfig.json`, `tsconfig.json`, JSDoc, or
  per-file `// @ts-check`
- deterministic `node:test` coverage for algorithmic JavaScript, parsers, CAD
  state, and data transforms
- CSS custom properties for design constants before hard-coded color, spacing,
  z-index, radius, or typography values spread through files
- owned `wn-*` Web Components for repeated stateful UI primitives such as
  dialogs, toast regions, panels, toolbars, and property rows
- JS-to-WASM wrapper tests for browser-facing WebAssembly, with Wasmer or
  Wasmtime optional for core WASM checks when useful
- standard command verbs: `install`, `update`, `build`, `test`, and `signoff`
- explicit ES module or manifest-ordered IIFE ownership
- isolated `vendor/`, `lib/`, `_build/`, `node_modules/`, and minified assets
- JS and CSS hygiene ratchets for file size, complexity, nesting, generated
  asset placement, and whitespace
- Rack signoff for browser smoke tests and Python-to-browser API contracts

## TypeScript Greenfield Baseline

New browser, frontend, and JavaScript-facing library projects use
`typescript-web-app` by default. Python packages or services that serve a
TypeScript browser runtime use `python-ts-app`.

TypeScript projects add:

- owned `.ts` or `.tsx` implementation source under `src/`
- `package.json` plus a committed package-manager lockfile
- `tsconfig.json` or a configured typecheck config
- strict compiler guardrails including `strict`,
  `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`,
  `noPropertyAccessFromIndexSignature`, `noImplicitOverride`,
  `noImplicitReturns`, `isolatedModules`, `verbatimModuleSyntax`, and `noEmit`
  for the typecheck lane
- explicit public function, callback, event, async-result, config, service
  payload, and package-export types
- external JSON, browser, storage, and message payloads treated as `unknown`
  until narrowed by a guard, parser, schema, or equivalent validator
- discriminated unions, literal unions, `readonly`, `as const`, and
  `satisfies` for state, action, event, protocol, and configuration shapes
- package scripts for `build`, `typecheck`, `lint`, `test`, and `signoff`,
  with package-manager install/update verbs handled outside npm lifecycle
  scripts and signoff invoking typecheck, lint, and tests
- local-file `tsconfig` inheritance for auditable guardrails; package-based
  `extends` requires `[typescript.exceptions].package_extends`
- `allowJs: true` and owned JavaScript only with `[typescript.migration]`
- `skipLibCheck: true` only with `[typescript.exceptions].skip_lib_check`

Example migration metadata:

```toml
[typescript.migration]
allow_js = true
tracking_ref = "docs/plans/typescript-port/plan.md"
remove_when = "All owned src JavaScript has been converted to TypeScript."

[typescript.exceptions]
skip_lib_check = "docs/design/third-party-types.html"
package_extends = "wavenumber-eng/example#42"
```

## Rust Baseline

New host-side Rust applications, services, CLIs, and ordinary Rust libraries use
`rust-app`. Embedded Rust firmware uses `rust-firmware` so cross-compilation,
`no_std` intent, linker/memory layout, flashing, panic, allocator, and hardware
signoff do not get hidden inside a host profile.

Rust projects add:

- `Cargo.toml` and `Cargo.lock` in the audited root
- `rust-toolchain.toml` with stable channel, `rustfmt`, and `clippy`, unless
  `[rust.exceptions].ambient_toolchain` documents an ambient stable policy
- `edition` and `rust-version` metadata in package or workspace metadata
- `clippy.toml` pinning argument, function-length, and cognitive-complexity
  thresholds, plus inherited Cargo lint policy that denies structural lints
- `rust-hygiene.toml` with Tree-sitter-based syntax-aware signoff for at most
  7 parameters, 100 production-function lines, 150 test-function lines, 1000
  owned-file lines, cyclomatic complexity 10, and nesting depth 4
- owned `.rs` source under `src/` or a configured polyglot root such as
  `src/rs` or `src/rust`
- `lints.rust.unsafe_code = "forbid"` for `rust-app`; embedded projects may
  use reviewed unsafe boundaries with `[rust.exceptions].unsafe`
- Rack or equivalent signoff commands for `cargo fmt --all -- --check`,
  `cargo check --locked`, `cargo clippy --locked -- -D warnings`,
  `cargo test --locked`, `cargo test --doc --locked`, and
  `RUSTDOCFLAGS="-D warnings" cargo doc --locked`, plus the failing
  `dev-std audit . --scope language` structural lane
- workspace `resolver`, shared package metadata, workspace dependencies, and
  workspace lints for multi-crate projects; member packages that inherit
  `edition`, `rust-version`, or workspace lints must opt in with
  `edition.workspace = true`, `rust-version.workspace = true`, and
  `[lints] workspace = true`; local member lint overrides must still use the
  profile's allowed unsafe lint level
- `workspace.exclude` for intentionally excluded member-glob matches; member
  globs are treated as package-directory globs, not arbitrary file globs
- strict hard-fail policy for greenfield code; checked-in non-growing JSON
  ratchets for existing debt; reviewed exceptions with exact item scope,
  rationale, and review trigger; stale exceptions fail signoff

Polyglot repositories can keep Rust beside other language implementations:

```toml
[rust]
source_root = "src/rs"

[rust.hygiene]
config = "rust-hygiene.toml"
```

Starter policy, Clippy, Cargo-lint, Rack, and baseline files live under
`docs/templates/rust/`.

```toml
schema = 1
mode = "ratchet"
baseline = "rust-hygiene-baseline.json"

[limits]
max_parameters = 7
max_function_lines = 100
max_test_function_lines = 150
max_file_lines = 1000
max_cyclomatic_complexity = 10
max_nesting = 4

[[exceptions]]
id = "reviewed-boundary"
path = "src/ffi.rs"
item = "invoke"
rule = "max_parameters"
max_value = 8
reason = "The external ABI fixes this signature."
review_trigger = "Remove when ABI v2 is required."
```

Embedded Rust projects add:

- `[rust.firmware] target = "..."`
- `.cargo/config.toml`
- memory/linker artifacts such as `memory.x` or a documented `link.x` provider
- runner/flashing config such as `Embed.toml`, `probe-rs`, `cargo-embed`, or a
  project wrapper
- local docs for `no_std`, panic strategy, allocator policy, hardware setup,
  flashing/debugging, and host-test split
- a host-buildable crate, feature split, or wrapper surface for host
  `cargo test`, doctest, and rustdoc lanes when the board binary is pure
  `no_std`

Tokio is the recommended default for host async/network/service Rust when a
project needs async I/O, timers, scheduling, or a service runtime. Embassy is
the recommended default for embedded async firmware when target and HAL support
are mature enough. Both are scenario defaults, not mandatory dependencies.

## Compatibility Pruning

Projects that are retiring old names, environment variables, setup shims, or
compatibility aliases can opt into a repository scan in `dev-std.toml`:

```toml
[compatibility_pruning]
root = ".."
forbidden_patterns = [
  "\\bWN_LIBZ_ROOT\\b",
  "\\bwn_pcb\\b",
]
excluded_parts = ["test_cases", "fixtures"]
```

The check is intentionally configurable because legacy cleanup is project
specific. It should be part of L99 signoff when a repo has known old surfaces to
prune, with generated files and captured fixtures excluded explicitly.

## Public PR Hygiene

Public repositories can opt into the shared PR hygiene gate by copying:

- `docs/templates/github/pr-hygiene.yml` to
  `.github/workflows/pr-hygiene.yml`
- `docs/templates/github/pull_request_template.md` to
  `.github/pull_request_template.md`

Then enable local conformance validation:

```toml
[pr_hygiene]
enabled = true
```

In `pyproject.toml`, use `[tool.wn_dev_std.pr_hygiene]` instead. The workflow
requires a filled `Linked issue:` line that points at an existing same-repo
issue, Conventional Commit form for PR titles and commit subjects, commit
subjects of 72 characters or fewer, and no `WIP`, emoji, or AI-vendor
attribution in PR metadata or commit messages.

Public repos should merge through reviewed PRs with required CI and a squash
merge into `main`. Do not use merge commits or accumulated local branch history
to create a non-linear public `main` history unless a project-specific release
exception documents why the history must be preserved.

## Design Doc Status

HTML design docs under `docs/design` must declare `data-doc-status` with one of
`draft`, `proposal`, `accepted`, or `superseded`. The check fails unmarked or
invalid design docs and reports draft/proposal pages for release review.

JavaScript, TypeScript, and Rust profiles accept either the root standard
design doc or the foldered `docs/design/standards/<language>.html` path for the
canonical standard design doc. Projects with a different deliberate layout may
configure it:

```toml
[documentation.standard_docs]
javascript = "docs/design/standards/javascript.html"
typescript = "docs/design/standards/typescript.html"
rust = "docs/design/standards/rust.html"
```

## Plan And Log Hygiene

Active plans and attached work logs are temporary Markdown documents with TOML
front matter. The `docs.plans` audit scope checks approved plan roots, plan/log
metadata, dependency references, orphan logs, and rogue plan-like or log-like
files outside approved roots. Approved roots are allowed locations, not required
folders, so packages with no active plans do not need empty placeholders. Plan
documents use `type = "plan"` and work logs use `type = "plan_log"`.
Plans must declare `[[exit_criteria]]` entries so closeout state is
machine-readable.
Every active/pending/blocked plan must include `design-doc-intent-audit`,
`test-runtime-impact-audit`, and `external-review` as both `[[steps]]` ids and
`[[exit_criteria]]` ids. The design-doc audit step verifies required design docs
still match the user's intent and the implemented behavior. The runtime-impact
audit step lists new or changed tests, reviews `docs/test-strategy.html`, and
records optimization or slower-lane decisions when new tests add meaningful
runtime. Its matching exit criterion is `New tests are listed and runtime
impact is reviewed`. The external-review step records independent review after
those closeout checks.
This is a current-standard migration requirement: existing active plans must add
the runtime-impact step and exit criterion before `docs.plans` or full audit
passes with this tool version. Repositories that cannot migrate immediately
should keep CI pinned to the previous reviewed `wn-dev-std` release or defer the
`docs.plans` scope until their active plan catalog is updated.
Markdown names with a standalone `log` token, such as `v1_1_log.md`, are treated
as log-like and must either be compliant `plan_log` files or be renamed and
classified as durable documentation. Completed work is closed out into durable
artifacts and removed; `complete` is not a valid resting status for active plan
files.
Multi-step plans may declare `[[steps]]` metadata with `pending`, `active`,
`blocked`, or `done` status values.
Exit criteria use `pending`, `met`, or `blocked` status values. Steps describe
execution progress; exit criteria describe the conditions that must be true
before the plan can be retired. `dev-std plan list` groups the text view into
current, dependency-waiting, parked/pending, and blocked sections, with TTY
color unless `NO_COLOR` is set. Section headings have divider rules, official
states render as background-color badges in TTY output, plan ids render as black
text on white, and step ids use a different treatment so dependency chains and
step lists are easier to scan. The text view starts with the discovered root,
then a blank line, then an indented summary block with one state count per line.
Each plan item shows the plan id and official state, created date, nested latest
attached log detail with its step id, supporting path, nested dependency detail,
grouped step lists with colored headings, step titles on indented continuation
lines, nested step-dependency bullets, and explicit exit-criteria status counts.
`dev-std plan list --format json` remains the stable
machine-readable form. `dev-std plan list` and `dev-std plan show` report
exit-criterion status, and `docs.plans` fails active plans with no exit criteria
or plans whose criteria are all met while the plan still remains active.
`dev-std plan close <plan-id>` finishes a plan. It checks that every step is
done, every exit criterion is met and no other plan depends on it, then deletes
the plan, its logs and the folders they leave empty. If anything is left, it
lists it with the command to run and deletes nothing. Move lasting notes into
design docs, ADRs, requirements, tests, contracts or release notes first.
`--check` only reports. A plan someone marked `done`, `closed` or `complete`
closes the same way.

```toml
[documentation.plans]
roots = ["docs/plans"]
ignore = ["docs/work_tickets", "src/fum_bringup"]
```

`ignore` entries are project-relative files or directories that the
plan/log audit skips while legacy material is being migrated. Ignore entries do
not suppress checks inside configured plan roots; active plan roots remain
strict.

The `plan` and `log` commands discover the package root by walking upward to
`dev-std.toml`, legacy `wn-dev-std.toml`, a `pyproject.toml` with
`[tool.wn_dev_std]`, or a `.git` fallback boundary. A problem in one plan file
never stops these commands: they do their work, then list the problems left to
fix on stderr. `dev-std audit` still fails until they are fixed. Two plans with
the same id stop any command on that id. The commands create plans, set plan
status, add/update step status, list step ids, and create step-attached logs.
Use `log create <plan-id> <step-id> --body` for short one-line notes. Use
`--body-file` for longer Markdown bodies so shell command-line length, newline,
and quoting limits do not shape the log content. Bare `log list` lists logs
across all plans, grouped by plan and then by step; `log list <plan-id>` keeps a
focused per-plan view grouped by step. Both text views include an indented
summary, nested log entries, wrapped path fields, and TTY color for plan, step,
and log ids unless `NO_COLOR` is set. `log show` reads one attached log body by
globally unique log id and renders its metadata as a compact nested block before
the body. Plan deletion, retirement, and migration
helpers are intentionally left for a later tool pass.

## Documentation

- [Setup](docs/setup.html)
- [Architecture](docs/architecture.html), including the Rack/signoff quality model
- [CLI Design](docs/design/cli.html)
- [CI Standard](docs/design/ci-standard.html)
- [Audit Standard](docs/design/audit-standard.html)
- [Documentation Standard](docs/design/documentation-standard.html)
- [Artifact And Vendor Governance](docs/design/artifact-vendor-governance.html)
- [JSON Contract Standard](docs/design/json-contract-standard.html)
- [TypeSpec Contract Standard](docs/design/typespec-contract-standard.html)
- [Activity Application Standard](docs/design/activity-application-standard.html)
- [Backend Client Standard](docs/design/backend-client-standard.html)
- [Web Application Standard](docs/design/web-application-standard.html)
- [Build Documentation](docs/build.html)
- [Test Strategy](docs/test-strategy.html)
- [Python Standard Design](docs/design/python-standard.html)
- [C++ Standard](docs/design/cpp-standard.html)
- [Mixed Mode Standard](docs/design/mixed-mode.html)
- [JavaScript Web App Standard](docs/design/javascript-standard.html)
- [TypeScript Standard](docs/design/typescript-standard.html)
- [Rust Standard](docs/design/rust-standard.html)
- [Release Notes](docs/releases/2026-10-01.md)

## License

MIT. See [LICENSE](LICENSE).
