#!/usr/bin/env python3
"""Project X read-only aggregator (stdlib only).

Reads the ERP board files + S2 vendor copy, writes snapshots/dashboard.{json,md}
under this workspace ONLY. Never writes to managed repos. S2 is probed in a
subprocess (never imported in-process) so import-time side effects stay in the copy.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import pathlib
import re
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "registry" / "erp-projects.toml"
SNAPSHOTS = ROOT / "snapshots"
VENDOR_S2 = ROOT / "vendor" / "s2"

_FRACTION_RE = re.compile(r"(\d+)\s*/\s*(\d+)")


def _sha256(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def file_record(path: pathlib.Path) -> dict:
    st = path.stat()
    text = path.read_text(encoding="utf-8", errors="replace")
    m = _FRACTION_RE.search(text)
    return {
        "path": str(path),
        "sha256": _sha256(path),
        "size_bytes": st.st_size,
        "mtime_utc": _dt.datetime.fromtimestamp(st.st_mtime, tz=_dt.timezone.utc).isoformat(),
        "lines": text.count("\n") + 1,
        # Heuristic only: first NN/MM in the file. NOT an authoritative done/total.
        "heuristic_first_fraction": ({"done": int(m.group(1)), "total": int(m.group(2))} if m else None),
    }


def git_findings(path: pathlib.Path) -> dict:
    out: dict = {"path": str(path)}
    for label, args in (
        ("branch", ["git", "-C", str(path), "rev-parse", "--abbrev-ref", "HEAD"]),
        ("head", ["git", "-C", str(path), "log", "-1", "--oneline"]),
        ("dirty_count", ["git", "-C", str(path), "status", "--porcelain"]),
    ):
        try:
            proc = subprocess.run(args, capture_output=True, text=True, timeout=10)
            if proc.returncode != 0:
                out[label] = None
                out[f"{label}_error"] = (proc.stderr or proc.stdout).strip()[:200]
            elif label == "dirty_count":
                out[label] = len([l for l in proc.stdout.splitlines() if l.strip()])
            else:
                out[label] = proc.stdout.strip()[:200]
        except Exception as exc:  # noqa: BLE001 - findings, never crash
            out[label] = None
            out[f"{label}_error"] = str(exc)[:200]
    return out


_S2_PROBE = """
import json, shutil, subprocess, sys
sys.path.insert(0, ".")
result = {}
try:
    from model_router import ModelRouter
    result["model_routes"] = ModelRouter().health()
except Exception as exc:
    result["model_routes_error"] = f"{type(exc).__name__}: {exc}"[:300]
try:
    from skill_router import SkillRouter
    result["skills_discovered"] = len(SkillRouter()._cache)
except Exception as exc:
    result["skills_error"] = f"{type(exc).__name__}: {exc}"[:300]
try:
    import tools.opencode_worker as w
    result["opencode_binary"] = w.BINARY
    result["qualified_versions"] = sorted(w.QUALIFIED_VERSIONS)
except Exception as exc:
    result["opencode_probe_error"] = f"{type(exc).__name__}: {exc}"[:300]
exe = shutil.which("opencode")
result["opencode_on_path"] = exe
if exe:
    try:
        p = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=5)
        result["opencode_installed_version"] = (p.stdout or p.stderr).strip().splitlines()[0] if (p.stdout or p.stderr).strip() else None
    except Exception as exc:
        result["opencode_installed_version"] = None
        result["opencode_version_error"] = str(exc)[:200]
print(json.dumps(result))
"""


def s2_probe() -> dict:
    if not VENDOR_S2.is_dir():
        return {"error": "vendor/s2 missing (Phase 2 import not done)"}
    try:
        proc = subprocess.run(
            [sys.executable, "-c", _S2_PROBE], cwd=str(VENDOR_S2),
            capture_output=True, text=True, timeout=30,
        )
        if proc.returncode != 0:
            return {"error": (proc.stderr or "probe failed")[:500]}
        return json.loads(proc.stdout.strip().splitlines()[-1])
    except Exception as exc:  # noqa: BLE001
        return {"error": f"{type(exc).__name__}: {exc}"[:300]}


def build_snapshot() -> dict:
    import tomllib

    registry = tomllib.loads(REGISTRY.read_text(encoding="utf-8"))
    projects = []
    board_hashes: dict[str, str] = {}
    for proj in registry.get("projects", []):
        board_dir = pathlib.Path(proj["board_dir"])
        entry: dict = {"name": proj.get("name", "?"), "priority": proj.get("priority"), "board_dir": str(board_dir)}
        files = []
        for fname in proj.get("board_files", []):
            fp = board_dir / fname
            if fp.is_file():
                rec = file_record(fp)
                board_hashes[str(fp)] = rec["sha256"]
                files.append(rec)
            else:
                files.append({"path": str(fp), "error": "missing"})
        entry["board_files"] = files
        entry["git"] = git_findings(board_dir)
        if proj.get("worktree"):
            entry["worktree_git"] = git_findings(pathlib.Path(proj["worktree"]))
        projects.append(entry)

    s2 = s2_probe()
    installed = s2.get("opencode_installed_version")
    qualified = installed in s2.get("qualified_versions", []) if installed else False
    findings: list[str] = []
    if not qualified:
        findings.append(
            f"OpenCode {installed!r} is NOT in S2 qualified versions {s2.get('qualified_versions')} "
            "— unqualified pending a fresh canary (see HANDOFF §5)."
        )
    routes = s2.get("model_routes") or {}
    if routes and not any(r.get("live") for r in routes.values() if isinstance(r, dict)):
        findings.append("All S2 model routes are simulated (is_live=False); snapshot labels them as such.")

    return {
        "generated_at_utc": _dt.datetime.now(tz=_dt.timezone.utc).isoformat(),
        "registry": str(REGISTRY),
        "projects": projects,
        "s2": s2,
        "opencode_qualified": qualified,
        "findings": findings,
        "_board_hashes": board_hashes,
    }


def render_markdown(snap: dict) -> str:
    lines = [
        "# Project X — aggregated snapshot (read-only)",
        "",
        f"Generated: {snap['generated_at_utc']}",
        f"OpenCode qualified by S2 guard: {snap['opencode_qualified']}",
        "",
    ]
    for f in snap["findings"]:
        lines.append(f"> ⚠️ {f}")
    lines.append("")
    s2 = snap["s2"]
    lines += [
        "## S2 (vendor copy)",
        "",
        f"- skills discovered: {s2.get('skills_discovered', 'unknown')}",
        f"- model routes: {len(s2.get('model_routes') or {})} (simulated unless `live: true`)",
        f"- opencode binary: `{s2.get('opencode_binary', 'unknown')}`",
        f"- qualified versions: {s2.get('qualified_versions', 'unknown')}",
        f"- installed version: {s2.get('opencode_installed_version', 'unknown')}",
        "",
    ]
    for proj in snap["projects"]:
        lines += [f"## Project: {proj['name']}", "", f"- board_dir: `{proj['board_dir']}`"]
        git = proj.get("git") or {}
        lines.append(f"- git: branch={git.get('branch')} dirty={git.get('dirty_count')} head={git.get('head')}")
        for bf in proj.get("board_files", []):
            if "error" in bf:
                lines.append(f"- `{bf['path']}` — ERROR {bf['error']}")
            else:
                frac = bf.get("heuristic_first_fraction")
                lines.append(
                    f"- `{pathlib.Path(bf['path']).name}` sha256={bf['sha256'][:12]}… "
                    f"lines={bf['lines']} heuristic_first_fraction={frac}"
                )
        lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Project X read-only aggregator")
    ap.add_argument("--check-readonly", action="store_true", help="Assert board hashes unchanged across this run")
    args = ap.parse_args(argv)

    snap = build_snapshot()
    hashes_before = dict(snap.pop("_board_hashes", {}))

    SNAPSHOTS.mkdir(parents=True, exist_ok=True)
    (SNAPSHOTS / "dashboard.json").write_text(json.dumps(snap, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (SNAPSHOTS / "dashboard.md").write_text(render_markdown(snap), encoding="utf-8")

    if args.check_readonly:
        after = {p: _sha256(pathlib.Path(p)) for p in hashes_before}
        if after != hashes_before:
            print("READONLY VIOLATION: board files changed during aggregation", file=sys.stderr)
            return 1
        print(f"readonly-ok: {len(hashes_before)} board files unchanged")
    print(f"wrote {SNAPSHOTS / 'dashboard.json'} and dashboard.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
