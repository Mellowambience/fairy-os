#!/usr/bin/env python3
"""fairy-os - self-owned control room for your local agent ecosystem.

ONE launcher that unifies:
  - our-own tools (citewise, hybrid-vault-lint, coinmoth-cli, vault-sync)
  - callable agent CLIs on this machine (codex, cline, grok, gemini, cursor)
  - hermes heartbeat scripts (vault sync, lint, citewise evolve)

It does NOT wrap or replace those tools. It DISCOVERS them, shows a live
ASCII status board, and DISPATCHES them. Local-first, zero paid deps,
no network calls at startup. Built our-own (repo-hybrid / build-our-own).

Usage:
  python fairy_os.py              # render the control-room dashboard
  python fairy_os.py dispatch <id> [args...]   # run a tool by its short id
  python fairy_os.py scan         # re-detect everything (default on launch)
"""
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone

HOME = os.path.expanduser("~")
SCRIPTS = os.path.join(HOME, "AppData", "Local", "hermes", "scripts")


# --- discovery (real, from this machine) ---
def discover():
    tools = []

    # our-own repos
    own = {
        "citewise": os.path.join(HOME, "our-own-citewise", "citewise.py"),
        "vault-lint": os.path.join(HOME, "hybrid-vault-lint", "vault-lint.py"),
        "coinmoth": os.path.join(HOME, "coinmoth-cli", "coinmoth.py"),
    }
    for name, main in own.items():
        if os.path.exists(main):
            d = os.path.dirname(main)
            head = git_head(d)
            tools.append({"id": name, "kind": "our-own", "path": main,
                          "git": head, "dispatch": ["python", main]})

    # vault sync + heartbeats (hermes scripts)
    hb = {
        "vault-sync": os.path.join(SCRIPTS, "vault_sync.sh"),
        "vault-lint-hb": os.path.join(SCRIPTS, "vault_lint_heartbeat.sh"),
        "citewise-evolve": os.path.join(SCRIPTS, "evolve_citewise.sh"),
    }
    for name, p in hb.items():
        if os.path.exists(p):
            tools.append({"id": name, "kind": "heartbeat", "path": p,
                          "git": "-", "dispatch": ["bash", p]})

    # callable agent CLIs
    clis = {
        "codex": "codex", "cline": "cline", "grok": "grok",
        "gemini": "gemini", "cursor": r"C:/Users/nator/AppData/Local/Programs/cursor/resources/app/bin/cursor",
    }
    for name, exe in clis.items():
        loc = shutil.which(name) or (exe if os.path.exists(exe) else None)
        if loc:
            ver = cli_version(name, loc)
            tools.append({"id": name, "kind": "agent-cli", "path": loc,
                          "git": ver, "dispatch": [loc]})

    return tools


def git_head(d):
    try:
        out = subprocess.run(["git", "-C", d, "rev-parse", "--short", "HEAD"],
                             capture_output=True, text=True, timeout=5)
        return out.stdout.strip() or "-"
    except Exception:
        return "-"


def cli_version(name, loc):
    flag = "--version"
    try:
        out = subprocess.run([loc, flag], capture_output=True, text=True, timeout=8)
        line = (out.stdout or out.stderr).strip().splitlines()[0]
        return line[:40] if line else "?"
    except Exception:
        return "?"


# --- dashboard ---
def render(tools):
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    bar = "=" * 60
    print(bar)
    print(f"  FAIRY OS  ·  self-owned control room  ·  {now}")
    print(bar)
    print(f"  {'ID':<14} {'KIND':<11} {'STATUS':<8} INFO")
    print("-" * 60)
    for t in tools:
        # liveness: file exists + dispatchable
        ok = os.path.exists(t["path"])
        status = "READY" if ok else "MISSING"
        extra = t["git"] if t["git"] != "-" else ""
        print(f"  {t['id']:<14} {t['kind']:<11} {status:<8} {extra}")
    print(bar)
    print(f"  {len(tools)} tools discovered.   dispatch: python fairy_os.py dispatch <id>")
    print(bar)


def dispatch(tools, args):
    target = args[0]
    rest = args[1:]
    match = next((t for t in tools if t["id"] == target), None)
    if not match:
        print(f"unknown id '{target}'. Run without args to list.")
        return 2
    cmd = match["dispatch"] + rest
    print(f"> dispatching {target}: {' '.join(cmd)}")
    try:
        subprocess.run(cmd)
    except Exception as e:  # noqa: BLE001
        print(f"dispatch error: {e}")
        return 1
    return 0


def main():
    tools = discover()
    if len(sys.argv) >= 2 and sys.argv[1] == "dispatch":
        sys.exit(dispatch(tools, sys.argv[2:]))
    # default: dashboard
    render(tools)


if __name__ == "__main__":
    main()
