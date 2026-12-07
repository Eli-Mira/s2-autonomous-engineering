# Project X — OpenCode Handoff for AI Center (Phase 1)

Produced by OpenCode (Tinsel Alpha) 2026-12-07. This document is the
Phase-1 handoff unblocking Phases 2–6 of `PROJECT_X_PLAN.md`
(originally in `/mnt/d/Projects/ai-center-output/`).

## 1. Authority & no-write boundaries

- **Read-only (never write):** ERP board files in
  `D:\Projects\ERP-Orchestration\ElsebaeyPharma\`
  (`BOARD_STATUS.md`, `STATE.md`, `FEATURE_MATRIX.md`, `PROGRESS_DAILY.md`)
  and every managed ERP repo/worktree.
- **Writable:** this workspace only (`D:\Projects\project-x`), plus each
  repo's own loop commits (HarnessXGate, fleet-router, WhatsApp tracker).
- Credentials: env-var **names** only, never values, in any document here.

## 2. AI command center source — LOST, rebuild authorized

Verified 2026-12-07: the claimed source (`/home/elilain/dev/ai-command-center`)
does not exist on disk (`AI_CENTER_DISCOVERY.json` in the ERP evidence tree
also records `NOT_FOUND`). Only its generated output survives
(`ai-center-output/dashboard.{md,html}`, 2026-10-29, registry
`/tmp/opencode/erp-projects.toml` — also missing).

**Decision taken (user, 2026-12-07):** rebuild-minimal. `aggregator/` in this
workspace is the honest replacement: stdlib-only, read-only over the board
files, writes only `snapshots/dashboard.{json,md}`. It does not pretend the
original source was wired into.

## 3. Registry & parser contracts

- Registry: `registry/erp-projects.toml` (`tomllib`, Python ≥3.11).
- Board-file rule (explicit, heuristic-labelled): the aggregator reports
  sha256/size/mtime/line-count per board file and extracts the *first*
  `NN/MM` fraction as `heuristic_first_fraction` — it is **not** presented
  as authoritative done/total. The previous snapshot's 49/72 came from a
  different (now broken) worktree and is not reproduced.
- Git status per project is captured as findings, never crashes
  (the old `erp-i1-20261026` worktree gitdir is broken; recorded, not hidden).

## 4. S2 import (Phase 2) — done via evidence clone

- Source: ERP evidence clone
  `evidence/integration-20261029/s2-independent-tests-v3/input/source/`
  (git HEAD `da79088`, branch `task/TEST`, origin
  `github.com/Eli-Mira/s2-autonomous-engineering`). Copied — never moved —
  to `vendor/s2/` excluding `.git`, `output/`, `task_store/`, `export/`,
  `__pycache__`. Provenance: `MANIFEST.json`.
- Patches confined to the copy: `OPENCODE_BIN` env / `shutil.which`,
  `QUALIFIED_VERSIONS` allowlist (2.1.2 historical; 2.4.5 **unqualified
  pending fresh canary**), native POSIX `linux_path`/invoke, sandbox
  workspace env, skills-root env. No personal usernames remain in `tools/`.
- Fresh `git clone` remains the preferred future import once credentials
  are available (`gh` is not installed on this host).

## 5. OpenCode qualification decision

Installed: `opencode v2.4.5` (`/home/EliLain/.opencode/bin/opencode`).
S2's guard historically qualifies only `v2.1.2`. **2.4.5 is unqualified**
until a new deny-by-default canary packet passes on this install (model:
`OpenCodeDiagnostics/session2-supervised-bridge-20261022/`). Setting
`S2_QUALIFIED_OPENCODE_VERSIONS="opencode v2.4.5"` before that canary
would falsify the guard — do not.

## 6. Model/skill snapshot (Phase 3 wiring)

`aggregator/` probes S2 in a subprocess (never imports it in-process):
`ModelRouter().health()` → routes with `live` flags (all currently
`is_live=False` — simulated, labelled as such), `SkillRouter` discovery
count, opencode binary + qualified versions. Output:
`snapshots/dashboard.json` (+ `.md`).

## 7. Test counting (Phase 4) — no more "121/121" without a rule

- `vendor/s2/tests/` pytest-style: **31** test functions.
- Legacy `test_s2_*.py` scripts use a home-grown `check()` helper
  (133 static checks; best independent evidence 107/108, Docker exit 1).
- A defensible total requires running both suites in the copy and summing
  *executed* checks. Recorded in `snapshots/` run notes, never invented.

## 8. Acceptance for Phases 4–6

1. `python3 aggregator/aggregate.py --check-readonly` exits 0 and board
   hashes are unchanged across the run.
2. S2 suites run in `vendor/s2` copy only (scheduler/e2e scripts mutate
   their cwd — sandbox copy discipline).
3. Docker sandbox only after socket access + `verify-isolation:latest`
   are confirmed by the user.
4. E2E: synthetic task_state transition in the copy + dashboard regen +
   no-write hash assertion over the 4 board files.
