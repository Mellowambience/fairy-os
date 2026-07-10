# fairy-os

A self-owned **control room** for your local agent ecosystem. One command
unifies everything you actually have running:

- **our-own tools** — citewise, hybrid-vault-lint, coinmoth-cli (built via the
  `build-our-own` / `repo-hybrid` method; MIT, on GitHub).
- **hermes heartbeats** — vault-sync, vault-lint, citewise-evolve.
- **callable agent CLIs** on this machine — codex, cline, grok, gemini, cursor.

It does NOT wrap or replace them. It **discovers** them live, shows an ASCII
status board, and **dispatches** any of them by short id. Local-first, zero
paid deps, no network at startup.

## Commands
```bash
python3 fairy_os.py                       # render the control-room dashboard
python3 fairy_os.py dispatch <id> [args]  # run a tool by its short id
```

## Example
```
python3 fairy_os.py dispatch coinmoth status
```
Routes to `coinmoth-cli` and prints the live ledger — one hub, every tool.

## Why our-own
You have 8+ fragmented agent CLIs. fairy-os is the local-first router that
keeps them visible and launchable without a vendor portal or a paid "AI
workspace." Built from the same method as the rest of the ecosystem.

## Use it free
MIT licensed. Clone, fork, self-host. No account needed.

## Support (voluntary tips)
If it helps you, tip jar: **Cash App $MarsEatPlanet**
Tips are never required and never gate features.

#our-own #open-source #fairy-os #control-room
