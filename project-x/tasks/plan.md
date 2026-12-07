# Unified Dev Loop — 2026-12-07

Decisions (user, 2026-12-07): fleet-router = standalone repo + HarnessXGate pointer;
WhatsApp stays in place; Project X = handoff + skeleton + aggregator, S2 marked
blocked-until-import-verified; commit locally per verified loop, no push.

## Loop A — HarnessXGate (`/mnt/d/Projects/HarnessXGate`)
- [ ] P0: dashboard POST token/Origin/Content-Type checks; `--auto` only when agentic; dashboard workdir sandbox default
- [ ] P1: getpass + chmod 600 config; prompt/reply preview hashed-or-truncated in state/log (opt-in full); overall ask deadline; explicit-engine failover honesty; cross-process state lock + unique tmp; drop bogus freellmapi ladder rung for opencode; FREELLMAPI key fallback restriction; Copilot auth JSON parse
- [ ] P2: 404 for unknown /api/*; watch KeyError guards; mcp isError fixed
- [ ] Tests: extend unittest suite; run `python3 -m unittest discover -s tests -v`
- [ ] Pointer doc `docs/FLEET_ROUTER.md` -> standalone fleet-router repo
- [ ] Commit

## Loop B — fleet-router (`/mnt/d/Projects/fleet-router`, git init)
- [ ] .gitignore (state/log/pycache/secrets) BEFORE first commit; .gitattributes LF
- [ ] P0: stale-run reaper in get_fleet_status; per-process tmp state; _win_to_wsl_path POSIX fix
- [ ] P1: dashboard argparse (--help/--port/--host), stdin=DEVNULL subprocess, Content-Length guard; MCP non-dict msg guard; float(started_ts) guards; DeepAI agentic shell-injection fix (argv/env, not sh -c interpolation)
- [ ] Tests: unittest (stale reaper, win path, dashboard help exits)
- [ ] README + regenerate/drop stale *.sha256 (relative paths)
- [ ] git init + commit

## Loop C — Project X (`/mnt/d/Projects/project-x`)
- [ ] Phase 1: HANDOFF_OPENCODE_AI_CENTER.md (decisions: ai-center source lost->rebuild authorized by skeleton; OpenCode 2.4.5 needs new canary)
- [ ] Phase 2: vendor/s2 copy from evidence clone da79088 (exclude .git), patches in copy only (OPENCODE_BIN env, version allowlist w/ 2.4.5=unqualified-pending-canary label, native paths); MANIFEST.json with provenance hashes
- [ ] Phase 3: registry/erp-projects.toml (read-only ElsebaeyPharma board) + stdlib aggregator -> snapshots/dashboard.{json,md}; --check-readonly hash assertion
- [ ] Phase 4: run S2 tests as available (31 pytest-style; legacy check() scripts in copy only); record honest counts, no 121 claim
- [ ] Phase 6: E2E-ish verify: aggregator run + board hashes unchanged
- [ ] git init project-x + commit

## Loop D — WhatsApp tracker (in place, Desktop path)
- [ ] Baseline: npm install (root+client), tsc --noEmit both; fix @hapi/boom type import
- [ ] P0: HOST env bind; auth volume path auth_info_baileys; SIGNAL_API_URL=http://signal-api:8080 + signal volume; compose env passthrough (NTFY_*, TRACK_*, etc.); .dockerignore auth fix
- [ ] P0: tracker listener cleanup (store refs, stopTracking removes, isTracking guards, presenceUnsubscribe); add-contact validation + in-flight dedupe; DOM observer async fix; frontend chart cap 300
- [ ] P1: graceful shutdown; GET /health; intEnv validation helper; signal probe timeout-before-send race fix (scoped); CLI backoff shared helper (scoped)
- [ ] Tests: npm run typecheck; fix/replace stale App.test.tsx; add backend unit tests for config + median logic if feasible w/o WA
- [ ] Commit (never commit .env/auth_info_baileys/node_modules)

## Checkpoint per loop
- [ ] Tests pass, builds clean, `git status` shows only intended files, secrets untouched

## Completion 2026-12-07
All loops A-D committed and re-verified green (HXG 11/11, fleet 7/7, project-x 3/3 + readonly-ok, WhatsApp tsc/build/test + live /health). Follow-ups: Docker socket access for S2 sandbox suites; fresh OpenCode 2.4.5 canary before qualifying; sync-or-retire MIRA_HUB HarnessXGate_Fleet mirror; relocate WhatsApp repo into MIRA_HUB in a separate careful step.
