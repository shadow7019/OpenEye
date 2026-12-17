# OpenEye — Rebrand Log

This documents the rebrand of the upstream project `freefall`
(https://github.com/walidboulanouar/freefall) into **OpenEye**. Every occurrence
of the project name was replaced; no logic, styling, dependencies, or project
structure was altered beyond the rename and the file/directory renames required
to carry it.

## 1. Naming rules applied

The project used three casing variants (no `FreeFall`, `free-fall`, or
`free_fall` variants exist). Each was mapped to the OpenEye equivalent:

| Original  | Rebrand   |
|-----------|-----------|
| `FREEFALL` | `OPENEYE` |
| `Freefall` | `OpenEye` |
| `freefall` | `openeye` |

A second pass replaced deliberately case-mangled adversarial inputs in the
safety-gate test fixture (e.g. `fREEFALL`, `FrEefall`) with `openeye`, because
the gate matches the literal app name case-insensitively (`re.I`) and leaving
them would have changed test outcomes.

Totals: **497 files** edited, **6415** textual replacements (6408 exact-casing
+ 7 mixed-case), **25** files renamed, **10** directories renamed.

## 2. Directory renames (old → new)

```
src/freefall                              -> src/openeye
app/Sources/FreefallApp                   -> app/Sources/OpenEyeApp
app/Sources/FreefallClient                -> app/Sources/OpenEyeClient
app/Sources/FreefallCore                  -> app/Sources/OpenEyeCore
app/Sources/freefall-client               -> app/Sources/openeye-client
app/Tests/FreefallAppTests                -> app/Tests/OpenEyeAppTests
app/Tests/FreefallClientTests             -> app/Tests/OpenEyeClientTests
app/Tests/FreefallCoreTests               -> app/Tests/OpenEyeCoreTests
docs/freefall-vs-openai-skydive           -> docs/openeye-vs-openai-skydive
docs/freefall-vs-opensky                  -> docs/openeye-vs-opensky
```

## 3. File renames (old → new)

```
protocol/freefall-protocol.v1.json        -> protocol/openeye-protocol.v1.json
app/Resources/Freefall-Info.plist         -> app/Resources/OpenEye-Info.plist
app/Resources/Freefall.entitlements       -> app/Resources/OpenEye.entitlements
clients/linux/packaging/freefall.desktop  -> clients/linux/packaging/openeye.desktop
clients/linux/packaging/freefall.svg      -> clients/linux/packaging/openeye.svg
clients/windows/packaging/Freefall.wxs    -> clients/windows/packaging/OpenEye.wxs
clients/windows/packaging/freefall.cmd    -> clients/windows/packaging/openeye.cmd
clients/windows/packaging/freefall-brain.cmd        -> clients/windows/packaging/openeye-brain.cmd
clients/windows/packaging/bin/freefall-brain.cmd    -> clients/windows/packaging/bin/openeye-brain.cmd
assets/freefall-app-confirm-light.png     -> assets/openeye-app-confirm-light.png
assets/freefall-app-onboarding-light.png  -> assets/openeye-app-onboarding-light.png
assets/freefall-app-popover-dark.png      -> assets/openeye-app-popover-dark.png
assets/freefall-app-popover-light.png     -> assets/openeye-app-popover-light.png
assets/freefall-app-states-dark.png       -> assets/openeye-app-states-dark.png
assets/freefall-feature-compare.png       -> assets/openeye-feature-compare.png
assets/freefall-feature-how-it-works.png  -> assets/openeye-feature-how-it-works.png
assets/freefall-feature-modes.png         -> assets/openeye-feature-modes.png
assets/freefall-hook-talk-small.gif       -> assets/openeye-hook-talk-small.gif
assets/freefall-logo-dark.png             -> assets/openeye-logo-dark.png
assets/freefall-logo-light.png            -> assets/openeye-logo-light.png
assets/freefall-readme-hero-dark.png      -> assets/openeye-readme-hero-dark.png
assets/freefall-readme-hero-light.png     -> assets/openeye-readme-hero-light.png
docs/assets/freefall-hook-talk-small.gif  -> docs/assets/openeye-hook-talk-small.gif
docs/assets/freefall-logo-dark.png        -> docs/assets/openeye-logo-dark.png
docs/assets/freefall-logo-light.png       -> docs/assets/openeye-logo-light.png
```

## 4. Where the name changed in content (by category)

- **Project metadata** — `pyproject.toml` (`name`, `authors`, `[project.scripts]`,
  `[tool.setuptools.package-data]`, `[tool.mypy] files`, `[tool.coverage] source`);
  `app/Package.swift` (package + product/target names); `clients/Cargo.toml`
  (workspace + crate names); `clients/Cargo.lock` (all 13 local crate entries).
- **Python package** — `src/openeye/` (renamed); every `import freefall` /
  `from freefall import` / `freefall.<x>` reference in `src/`, `tests/`,
  `scripts/`, `clients/scripts/`.
- **Rust crates** — crate `name =` fields and every `use freefall_*` /
  dependency reference in `clients/`.
- **Swift modules** — target dirs renamed; every `import FreefallCore/Client/App`
  reference updated.
- **Environment variables** — `FREEFALL_*` → `OPENEYE_*` (`.env.example`,
  Makefile, install/bundle scripts, CI workflows).
- **Build/run scripts** — Makefile, `scripts/install.sh`, `scripts/build_dmg.sh`,
  `app/scripts/bundle.sh`, MSI/AppImage packaging, GitHub Actions workflows.
- **macOS app branding** — `OpenEye-Info.plist` (display name, executable,
  bundle id `ai.openeye.app`, usage descriptions), entitlements.
- **Protocol** — `openeye-protocol.v1.json` (`$id: urn:openeye:protocol:v1`,
  title) and all path references in tests/scripts.
- **Safety gate** — `src/openeye/safety/gate.py` literal agent-name patterns
  (`-m openeye.cli`, `openeye.exe`, `starts_openeye_agent`) and the matching
  adversarial inputs in `clients/brain/gate/tests/fixtures/gate_cases.json`.
- **Docs & README** — titles, prose, alt text, on-page branding, internal links,
  sitemap, robots, llms.txt, release notes.

## 5. Intentionally left unchanged (and why)

- **Upstream repository URLs** — `https://github.com/walidboulanouar/freefall`
  (and `/actions`, `/releases`, `/raw`, release-asset filenames such as
  `Freefall-macOS.dmg` inside those URLs) and `https://walidboulanouar.github.io/freefall`.
  These point at real resources on the original upstream and would break if
  rewritten; they are placeholders to update when OpenEye is published to its
  own repository.
- **`utm_source=freefall`** in the third-party looot sponsor URL — external
  tracking parameter, left verbatim.
- **`.github/CODEOWNERS`** — `* @walidboulanouar` (a GitHub user handle, not the
  project name).
- **Third-party dependency/package names** — none contained the project name;
  all pins and versions are byte-for-byte unchanged.
- **LICENSE** — MIT terms unchanged; only the copyright line
  `Freefall contributors` → `OpenEye contributors` (generic holder, not a
  person).
- **`.git/` directory** — removed from the deliverable. It held the original
  upstream commit history and `origin` remote, which reference the old name
  throughout and cannot be rebranded without destructively rewriting history.
  Run `git init` to start OpenEye's own version control.

## 6. Verification performed

- No occurrence of `freefall`/`Freefall`/`FREEFALL` (any case) remains anywhere
  in the tree outside the protected upstream URLs and `utm_source=freefall`
  listed above.
- No stale `import freefall` / `from freefall` / `use freefall_*` references.
- Rust crate names (`openeye-*`) consistent across `Cargo.toml`, `Cargo.lock`,
  Makefile, and CI; Python package paths consistent across `pyproject.toml`,
  mypy, coverage, scripts, and tests; Swift target names match their
  `Sources/` directories and `import` sites.
- The full Python tree (`src/openeye`, `tests`, `scripts`, `clients/scripts`,
  `scripts/ci`) byte-compiles cleanly (`python -m compileall` exit 0) — the
  textual rename introduced no syntax errors.

## 7. Debugging pass follow-ups (see the report of that pass)

- **Evasion-mangled name strings**: the parity fixtures and test lists contained
  separator-mangled spellings of the old name (`fr''eefall`,
  `f<soft-hyphen>reefall`) that a substring rename cannot match. All of them
  were re-mapped letter-by-letter to the new name with separators and case
  preserved (`op''eneye`, `o<soft-hyphen>peneye`), and one normalization record
  that an earlier case-insensitive rename had lower-cased (`FrEefall` →
  `openeye`) was restored to its case-preserving form (`OpEneye`). Every gate
  fixture tuple (23187 texts, 11740 rule cases) and lines session (332) replays
  green against the fixtures.
- **Grammar**: `a OpenEye` → `an OpenEye` in 7 places (upstream said
  `a Freefall`; the article must change with the new name), including one
  user-visible Swift message and its test assertion.
- **Upstream drift integrated**: upstream commit `9f629e4941` (pushed after the
  clone this replica was made from) was folded in across 46 files — 5 new files
  (`InjectedInput.swift`, `ConfirmPillTests.swift`, `clients/windows/src/brain.rs`,
  `clients/windows/tests/brain_connection_hint.rs`, `tests/test_planner_chat_return.py`)
  and 41 updated ones — rebranded with the same rules, protected URLs kept.
- **Additive test file**: `tests/test_stress_and_edges.py` pins the fixed
  behaviour (self-launch refusal under name mangling, type-text length
  boundary, redact guarantees, LineParser chunk invariance, config env errors,
  thread safety) plus fuzz and speed budgets.

## 8. Verification & lint pass (this session)

The rebranded tree was built and run with the project's own commands
(`make …`, `cargo …` at the pinned 1.98.1 toolchain) on Linux; every failure
that surfaced was fixed. Four real ones appeared, all in or around the
previously added `tests/test_stress_and_edges.py` — none touched shipped
logic:

- **`make ci-leaks` failed (2 findings)** — the leak scanner allowlists only
  bare `example.com/org/net` e-mail domains, but the test's dummy URLs used
  `user:p%40ss@api.example.com` (the match starts at `40ss@api…`, so the
  allowlist anchor misses) and `user:topsecret@host.example`. Both hosts were
  changed to `example.com`; the redaction assertions still exercise the same
  URL-credentials shape.
- **`ruff check` failed (F401)** — an unused `import json` in the same file;
  removed.
- **`ruff format --check` failed on 3 files** — the rename *shortened*
  strings (`FREEFALL_RING_SIZE` → `OPENEYE_RING_SIZE`,
  `Freefall-macOS.dmg` → `OpenEye.dmg`), so wrapped lines that were over the
  120-column limit upstream now fit and the formatter wants them collapsed;
  plus the added test file had never been formatted. `ruff format` applied
  (3 files reformatted, 304 already clean; formatting only, no logic).
- **`ci-secrets` (gitleaks) failed (1 finding, rule `jwt`)** — the test
  carried a JWT-shaped literal. Upstream's own practice
  (`tests/test_redact.py`, `FAKE_PASS`: "built at runtime, not a literal
  credential") is to assemble such tokens at runtime, so the token is now
  built with `".".join([...])` exactly like `test_redact.py`; the redaction
  assertions are unchanged and pass. A `.gitleaksignore` entry (the
  mechanism the Makefile documents for one reviewed false positive) covers
  the historical commit that still contains the old literal.

### Verification matrix

| Command (original) | Result |
|---|---|
| `make venv` | ok — repo-local `.venv`, `-e '.[dev]'` install |
| `.venv/bin/python -m openeye.cli --version` | `openeye 0.2.0` |
| `make test-brain` | **4246 passed, 45 skipped** (exit 0) |
| `make ci-python` (coverage, floor 0 on Linux) | ok — **line coverage 88.59%**, above even the 80.11% macOS floor |
| `cargo test --locked` (workspace, OPENEYE_PYTHON set) | **235 tests, 29 suites, 0 failed** |
| `cargo clippy --workspace --all-targets -D warnings` | ok (native) |
| `cargo clippy … --target x86_64-pc-windows-msvc` | ok (Windows backends type-check) |
| `cargo test --release -p openeye-gate --test backtracking` | ok (deny-pattern timing guard) |
| `cargo fmt --all --check` | ok |
| `ruff check .` / `ruff format --check .` | ok (pinned tools in `.tools/`) |
| `make ci-leaks` / `ci-conflicts` / `ci-swift-lint` | ok |
| `gitleaks detect` (pinned 8.30.1) | no leaks found |
| `ci-deps`: `pip-audit` × 3 + `cargo-deny check` | ok — advisories, bans, licenses, sources all ok |
| `ci-workflows` | ok — actionlint (explicit paths), zizmor "no findings", policy gate ok; raw `make ci-workflows` needs a standalone git root for actionlint's repo discovery (this sandbox nests the project inside a parent repo) |
| `make bench-speed ARGS="--runs 5"` | **25/25 runs ok** (5 scenarios × 5), screen-free pipeline on Linux |
| mypy (report-only, `ci-types`) | 127 errors in 33 files — the documented pre-existing baseline, not a gate |
| `make test-swift` / `make demo` / `make app` / `make dmg` | macOS-gated by upstream design (`install.sh` refuses non-Darwin; `run` needs Quartz/Win32 display enumeration) — not runnable on Linux, no logic changed to force it |

The visual-identity assets were re-verified with PIL/cairosvg: every PNG/SVG
reopens at the exact documented dimensions, `AppIcon.icns` carries the full
`TOC, ic07–ic14` entry set, and a rendered contact sheet confirms the eye
mark, wordmark and tagline on light and dark variants.
