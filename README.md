<p align="center">
  <img src="assets/banner.png" alt="anti-atrophy — don't let AI quietly unlearn you how to code" width="100%">
</p>

# anti-atrophy

**Don't let AI quietly unlearn you how to code.**

A skill for AI coding agents that asks how much help you actually want
*before* touching your task — then holds the agent to that choice, with
built-in security checks and honest, hedged cost estimates along the way.

[![License](https://img.shields.io/github/license/Zaharenko/anti-atrophy)](LICENSE)
[![Stars](https://img.shields.io/github/stars/Zaharenko/anti-atrophy?style=social)](https://github.com/Zaharenko/anti-atrophy/stargazers)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-6E56CF)](https://agentskills.io)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-supported-D97757)](https://github.com/Zaharenko/anti-atrophy)
[![Cursor](https://img.shields.io/badge/Cursor-supported-000000)](https://github.com/Zaharenko/anti-atrophy)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen)](CONTRIBUTING.md)

[Install](#install) · [What you get](#what-you-actually-get) · [How it works](#how-it-works) · [Modes](#modes) · [Security](#security) · [Structure](#repository-structure) · [Contributing](#contributing)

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

## What you actually get

Without this skill, every coding session with an agent looks the same:
you ask, it writes the whole thing, you skim it, you move on. Six months
later you can't write a binary search on a whiteboard, and you didn't
notice it happening.

With this skill installed, three concrete things change:

- **You get asked, every time** — "self / incremental / full AI" — instead
  of the agent silently defaulting to writing everything. You decide how
  much you want to actually think, per task, not once in a settings file.
- **You get a second engineer's discipline for free** — four behavioral
  rules run underneath every mode: the agent states its assumptions before
  coding, doesn't over-build, doesn't touch code you didn't ask about, and
  can't call a task "done" without actually running it. This alone catches
  mistakes a lot of default agent behavior lets through.
- **You get a security pass and an honest cost estimate you didn't ask
  for** — a secret scanner and an OWASP-based checklist run automatically
  on anything touching auth/input/data, and you get told, before a
  non-trivial task starts, roughly what it'll cost and whether a cheaper
  or stronger model would actually be a better fit.

If you already never let AI write code you don't understand — you don't
need this. If you've ever caught yourself pasting in a whole feature
without reading it, this is built for that exact moment.

## Install

**Claude Code**
```bash
git clone https://github.com/Zaharenko/anti-atrophy.git
mkdir -p ~/.claude/skills
cp -r anti-atrophy/skills/anti-atrophy ~/.claude/skills/anti-atrophy
```

**Via the `skills` CLI (npm-distributed, works for Claude Code, Cursor, and
70+ other agents)** — this is the `npx skills` package manager from Vercel
Labs. It's installed via npm, but it fetches the skill straight from this
GitHub repo, not from the npm registry — you don't need to publish
anything to npmjs.com:
```bash
# Install to whichever supported agent it detects
npx skills add Zaharenko/anti-atrophy

# Install globally (available in every project, not just this one)
npx skills add Zaharenko/anti-atrophy -g

# Install to a specific agent explicitly
npx skills add Zaharenko/anti-atrophy -a claude-code
npx skills add Zaharenko/anti-atrophy -a cursor

# Confirm it's installed
npx skills list
```
One side effect worth knowing: once people start installing it this way,
the skill shows up automatically on [skills.sh](https://skills.sh) (the
community registry) via install telemetry — no separate submission needed.

**Cursor (manual, without the CLI)**
Copy `skills/anti-atrophy` into your project's `.cursor/skills/` folder
(create it if it doesn't exist).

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

<p align="center">
  <img src="assets/demo-dialog.png" alt="Example dialog showing the mode choice menu" width="480">
</p>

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
