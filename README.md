# anti-atrophy

**Don't let AI quietly unlearn you how to code.**

A skill for AI coding agents that asks how much help you actually want
*before* touching your task — then holds the agent to that choice, with
built-in security checks and honest, hedged cost estimates along the way.

[![License](https://img.shields.io/github/license/YOUR-USERNAME/anti-atrophy)](LICENSE)
[![Stars](https://img.shields.io/github/stars/YOUR-USERNAME/anti-atrophy?style=social)](https://github.com/YOUR-USERNAME/anti-atrophy/stargazers)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-6E56CF)](https://agentskills.io)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-supported-D97757)](https://github.com/YOUR-USERNAME/anti-atrophy)
[![Cursor](https://img.shields.io/badge/Cursor-supported-000000)](https://github.com/YOUR-USERNAME/anti-atrophy)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen)](CONTRIBUTING.md)

[Install](#install) · [How it works](#how-it-works) · [Modes](#modes) · [Security](#security) · [Structure](#repository-structure) · [Contributing](#contributing)

---

## Why this exists

Anthropic's own research on 52 engineers found something uncomfortable:
developers who used AI while learning a new library scored **meaningfully
worse** on follow-up comprehension tests than developers who coded
unaided — while the productivity gain from using AI was close to zero.
People were quietly trading away their own skill for almost nothing in
return, without ever deciding to.

`anti-atrophy` doesn't stop you from using AI at full speed. It makes the
trade-off **visible and chosen**, every time, instead of a silent default.

## Install

**Claude Code**
```bash
git clone https://github.com/YOUR-USERNAME/anti-atrophy.git
mkdir -p ~/.claude/skills
cp -r anti-atrophy/skills/anti-atrophy ~/.claude/skills/anti-atrophy
```

**Cursor**
```bash
npx skills add https://github.com/YOUR-USERNAME/anti-atrophy
```

**claude.ai** — Settings → Capabilities → enable *Code Execution* →
Settings → Customize → Skills → Upload `SKILL.md`.

No config, no API keys, no server. Open a new session and it's active.

## How it works

A skill is a `SKILL.md` file the agent reads and follows — no separate
process, no plugin runtime, nothing to keep running in the background.
This one also ships a few small, dependency-free Python scripts for the
parts that shouldn't be left to a language model's judgment: exact
progress counts and secret-pattern scanning.

```
You: "Write a function that validates an email address"

Agent: How do you want to solve this?
       1) 🧠 Self + hints — I ask guiding questions, you write the code
       2) 🔍 Incremental — I write in small pieces, explain each, you steer
       3) ⚡ AI solves it — I write it all, with mandatory tests
```

## Modes

| | Mode | What happens |
|---|---|---|
| 🧠 | **Self + hints** | No code from the agent. One guiding question at a time, Socratic-style, until you get there yourself. |
| 🔍 | **Incremental** | Small pieces, explained as it goes, with a checkpoint after each one — continue, ask, request a different approach, or take over. |
| ⚡ | **AI solves it** | Full implementation — but the task isn't "done" until existing tests pass and new edge-case tests are written and passing too. |

Every mode is also governed by four behavioral rules adapted from the
community "Karpathy guidelines": think before coding, minimal
implementations, surgical changes only, and no claiming victory without
actually checking.

## Security

For anything touching user input, auth, a database, or the network, the
skill runs a deterministic secret scanner before calling a task done —

```bash
python3 scripts/security_scan.py .
```

— and walks a reasoning checklist based on OWASP categories (injection,
broken access control, insecure deserialization, and so on). Regex-based
scanning has false positives; the agent is instructed to say so, not to
treat every hit as confirmed.

## Also included

- **`/progress`** — mode breakdown, solved vs. abandoned, and a running
  (explicitly-estimated, not measured) count of tokens the AI didn't have
  to generate because you wrote the code yourself.
- **Token & model guidance** — a rough size estimate before non-trivial
  tasks, with a pointer to the tool's *real* usage numbers (`/cost`,
  `/usage` in Claude Code), plus an occasional nudge toward a cheaper or
  stronger model depending on what the task actually needs.
- **Multilingual by default** — the agent replies in whatever language
  you're writing in and switches when you do. Nothing is hardcoded to one
  language for the person using it.

## Repository structure

```
anti-atrophy/
├── README.md
└── skills/
    └── anti-atrophy/
        ├── SKILL.md                  — all the logic; the model reads
        │                               this on every trigger
        ├── scripts/
        │   ├── log_progress.py       — writes one task to the log
        │   ├── show_progress.py      — reads the log, powers /progress
        │   └── security_scan.py      — regex-based secret scan
        └── references/
            ├── security-checklist.md — OWASP-informed checklist
            └── model-guidance.md     — task complexity → model table
```

## Verifying it works

```bash
cd skills/anti-atrophy
python3 scripts/log_progress.py --mode 1 --task "test" --outcome solved --est-tokens-saved 300
python3 scripts/show_progress.py
echo 'API_KEY = "sk-proj-abcdefghijklmnop1234567890"' > /tmp/t.py && python3 scripts/security_scan.py /tmp/t.py
```

Then in a real session, ask the agent for something small and confirm it
offers the mode choice **before** writing code. If it doesn't, run
`/skills` in Claude Code to confirm the skill is actually loaded.

## Contributing

Issues and PRs welcome — new language support, better hint quality,
additional security patterns, adapters for other agents. Nothing here is
final; it's a starting point.

## License

MIT — use it, fork it, adapt it.

---

*Nothing in this skill blocks you from moving fast. It just makes sure
"fast" is a choice, not a habit you never noticed forming.*
