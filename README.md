# anti-atrophy

**Don't let AI quietly unlearn you how to code.**

A skill for AI coding agents (Claude Code, Cursor, and anything else
supporting the open [Agent Skills](https://agentskills.io) standard) that
asks how much help you actually want before touching a task, and keeps the
AI honest about staying inside that choice.

Anthropic's own research on 52 engineers found that developers who used AI
while learning a new library scored meaningfully worse on follow-up
comprehension tests than developers who coded unaided — while the
productivity gain from using AI was close to zero. People were trading away
their own learning for almost nothing. This skill exists to make that
trade-off a conscious choice instead of the silent default.

---

## What a "skill" actually is

If this term is new to you: **a skill isn't a program or a plugin in the
usual sense — it's a text file of instructions** (`SKILL.md`) that an AI
coding agent reads and starts following, the way a job description shapes
what a new hire does.

- Inside is plain markdown with behavioral rules ("before writing code, do
  X", "never do Y")
- A small metadata block up top (`name` and `description`) — the agent uses
  `description` to decide *when* to apply the skill, without you invoking
  it by hand each time
- No separate process runs — a skill just changes how the model behaves
  inside your normal Cursor/Claude Code session
- Some skills (this one included) also ship small Python scripts for the
  parts you shouldn't trust a language model to do reliably on its own —
  like exact counting and persistent storage — which the agent runs via
  plain bash

So after installing this, you keep working exactly as before — just typing
tasks to the agent in chat — and the skill quietly changes how it responds.

## What this skill does

Before solving any substantial coding task, the agent stops and asks which
mode you want to work in:

| Mode | What happens |
|---|---|
| 🧠 **1 — Self-guided hints** | The agent writes no code. It asks guiding questions one at a time, waits for your answer, and only corrects you if your approach is actually wrong. |
| 🔍 **2 — Incremental AI** | The agent writes in small pieces (never the whole thing at once), explains what and why after each piece, then stops — you can continue, ask a question, request a different approach, or take over. |
| ⚡ **3 — AI solves fully** | The agent writes everything, but must run existing tests and write new ones for edge cases — the task isn't done until tests pass. |

Plus a few things that apply across every mode:

- **Four behavioral rules** (adapted from the community "Karpathy
  guidelines"): the agent states its assumptions before writing code,
  builds nothing beyond what was asked, only touches what it was asked to
  touch, and never calls a task done without actually checking it.
- **Security checks** for tasks touching user input, auth, databases, or
  the network: a deterministic scan for leaked secrets (keys, passwords,
  tokens in code) plus a reasoning checklist based on OWASP categories.
- **Honest token/model guidance** before non-trivial tasks: a rough size
  estimate (not a measurement — real numbers come from `/cost` in Claude
  Code or the usage panel in Cursor), and sometimes a note that a
  cheaper or stronger model would be a better fit for this specific task.
- **Estimated tokens saved** for modes 1 and 2: after finishing, the agent
  gives a rough estimate of how many tokens it *didn't* have to generate
  because you (mostly) wrote the code — explicitly labeled as an estimate,
  not a fact.
- **`/progress`** — ask any time for stats: tasks per mode, solved vs.
  abandoned, cumulative estimated tokens saved.
- **Multilingual by design** — the agent responds in whatever language
  you're currently writing in, and switches if you switch. See "Language"
  in `SKILL.md` for how this is enforced.

## Installation

### Claude Code

```bash
git clone <your-repo-url>
mkdir -p ~/.claude/skills
cp -r anti-atrophy/skills/anti-atrophy ~/.claude/skills/anti-atrophy
```

This installs it globally — it'll be active in every project. For a
project-scoped install instead (travels with the repo in git):

```bash
mkdir -p .claude/skills
cp -r anti-atrophy/skills/anti-atrophy .claude/skills/anti-atrophy
```

Open a new Claude Code session — the skill is picked up automatically, no
extra toggle needed.

### Cursor

```bash
npx skills add ./anti-atrophy/skills/anti-atrophy
```

The CLI detects Cursor and offers to install. Manually: copy
`skills/anti-atrophy` into your project's `.cursor/skills/` (create the
folder if it doesn't exist).

### claude.ai (no terminal)

1. Settings → Capabilities → enable **Code Execution**
2. Settings → Customize → Skills → **Upload** → upload `SKILL.md`
3. Toggle it on

The scripts (progress tracking, secret scanning) only run where the agent
can execute code — everywhere except claude.ai without Code Execution
enabled. Without that, the conversational part (hints/checkpoints) still
works, just without persisted stats.

## Using it, in practice

Nothing to "run" separately — just talk to the agent as usual:

```
Write a function that checks if a string is a palindrome
```

The agent offers the mode choice on its own, because the skill triggers
off the task description. To fix a mode for the whole session instead of
choosing every time:

```
Use mode 2 for this whole session
```

Check your stats:

```
/progress
```

## Verifying it works

The scripts can be checked directly, without the agent — the fastest way
to confirm the foundation works before trusting it to the model:

```bash
cd skills/anti-atrophy

# Log a test task
python3 scripts/log_progress.py --mode 1 --task "test" --outcome solved --est-tokens-saved 300

# View the summary
python3 scripts/show_progress.py

# Check the secret scanner on an example
echo 'API_KEY = "sk-proj-abcdefghijklmnop1234567890"' > /tmp/test_secret.py
python3 scripts/security_scan.py /tmp/test_secret.py
```

Then, in an actual conversation with the agent: ask it to build something
small and confirm it **offers the mode choice first**, rather than jumping
straight to code. If it jumps straight to code, see the troubleshooting
section below.

## If the skill doesn't trigger

- Check the path: `SKILL.md` must live at exactly
  `<skills-dir>/anti-atrophy/SKILL.md` — the folder name must match `name`
  in the frontmatter
- In Claude Code, run `/skills` — the skill should be listed
- On genuinely trivial requests (renaming a variable) the skill may
  deliberately not trigger — that's intended, not a bug

## Repository structure

```
anti-atrophy/
├── README.md                       — this file
└── skills/
    └── anti-atrophy/
        ├── SKILL.md                 — all the logic: modes, the four
        │                              rules, security, tokens — the model
        │                              reads this on every trigger
        ├── scripts/
        │   ├── log_progress.py      — writes one task to the log (JSONL)
        │   ├── show_progress.py     — reads the log, prints a summary, /progress
        │   └── security_scan.py     — regex-based secret scan
        └── references/
            ├── security-checklist.md — OWASP-informed checklist
            └── model-guidance.md     — task-complexity → model table,
                                         honest caveat about token estimates
```

The log is created automatically at `<project>/anti-atrophy-log/log.jsonl`
on the first logged task. Add `anti-atrophy-log/` to `.gitignore` if you
don't want your personal stats committed to a project repo (this repo's
own `.gitignore` already excludes it).

## Philosophy

Nothing here blocks you from using AI at full speed — mode 3 is still
there and still the fastest path. The point isn't to make anything
painful; it's to make the choice between "fast" and "I actually understood
how this works" a conscious one each time, instead of a default you never
think about — until the day you can't write binary search in an interview.

## License

MIT — use it, fork it, adapt it.
