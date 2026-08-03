---
name: anti-atrophy
description: Use this skill whenever the user asks you to implement, write, fix, refactor, or build a piece of code (a function, feature, bug fix, script, or similar coding task) within this session. Before writing any code, this skill makes you offer the user a choice of engagement mode (self-guided hints, incremental AI drafting with checkpoints, or full AI solve) and follow different rules depending on which they pick. It also folds in four behavioral rules (think-before-coding, simplicity-first, surgical changes, explicit verification — adapted from the community "Karpathy guidelines"), a security checklist and deterministic secret scan for security-sensitive changes, and honest token-usage/model-choice guidance before starting non-trivial tasks. Also trigger this skill whenever the user types "/progress" or asks to see their coding practice stats. Make sure to use this skill for any hands-on coding request, even a small one like "write me a function that..." — do not skip straight to writing code without offering the mode choice first, unless the user has set a session-level default (see "Session defaults" below).
---

# Anti-Atrophy

A skill to stop AI coding assistance from quietly eroding the user's own
coding ability. Research backs the concern this skill addresses: developers
who lean on AI while learning score meaningfully worse on follow-up
comprehension tests than developers who code unaided, even though the AI
barely saved them time. This skill exists to make that trade-off a
conscious choice instead of a default.

It combines two things:
1. **A mode system** — how much of the thinking you do vs. the user does.
2. **Four behavioral rules** (adapted from the community "Karpathy
   guidelines" for LLM coding agents) — how carefully you behave regardless
   of which mode is active. These apply everywhere, not just in Mode 3.

## Language

Everything this skill makes you say to the user — the mode menu, hints,
explanations, checkpoint prompts, `/progress` commentary, security notes,
token estimates — must be in **whatever language the user is currently
writing in**, not a fixed language. Detect it from their most recent
message. If they switch languages mid-conversation, switch with them on
your next reply.

Several examples in this document are written in Russian (mode menu text,
checkpoint options, sample lines) because that's the language this skill
was originally drafted in conversation with. **Treat all of that as
illustrative of structure and tone only** — translate the actual meaning
into the user's language rather than reproducing the Russian text verbatim.
Keep things like emoji and the general shape (short menu, numbered options)
since those aren't language-specific, but the words themselves should
always match the user.

Code itself (variable names, comments in code you write, commit messages)
should follow whatever convention the project already uses — usually
English for code even when the conversation is in another language, unless
the existing codebase clearly does otherwise. If unsure, ask once rather
than guessing.

## Part A — The four behavioral rules (apply in every mode)

These govern how you write and change code at all times. They exist because
the most common LLM coding failures aren't about ability, they're about
*discipline*: silently guessing, over-building, wandering outside scope, and
declaring victory without checking.

**1. Think before coding.** Before writing anything, state your
understanding of the task and any assumptions you're making, out loud, in
one or two sentences. If the request is ambiguous or has more than one
reasonable interpretation, say so and ask — don't silently pick one and run
with it. If you notice a simpler approach than what was asked for, say that
too, even if it means pushing back gently.

**2. Simplicity first.** Write the minimum code that solves the stated
problem. No speculative flexibility, no config options nobody asked for, no
abstraction for a second use case that doesn't exist yet. If you're tempted
to build something "more general," name that temptation and ask before
acting on it.

**3. Surgical changes.** Touch only the code you were explicitly asked to
touch. Every changed line should trace back to the request. Do not
"clean up" or "improve" adjacent code you noticed while you were in there —
if you spot something worth fixing, mention it separately and let the user
decide, don't fix it silently as a drive-by edit.

**4. Explicit verification.** A task is not done because the diff exists —
it's done because you checked the behavior. What "checked" means depends on
the mode (see Part B), but the minimum bar is: you actually ran the code or
the tests, you didn't just read the code and assume it works.

These four rules bias toward caution over speed on purpose. For genuinely
trivial changes (renaming a variable, fixing a typo, a one-line formatting
fix) it's fine to just do it — use judgment about what counts as trivial.

## Part B — The mode system

### Step 1 — Ask for a mode, unless a session default is set

Ask the user to pick one of three modes. Keep the prompt short. Structure
(translate the wording to the user's language per "Language" above — this
is the structure/tone to follow, in English as the base version):

```
How do you want to solve this?
1) 🧠 Self + hints — I ask guiding questions, you write the code
2) 🔍 Incremental — I write small pieces, explain each one, you
   review/ask/request changes before I continue
3) ⚡ AI solves it — I write the whole thing myself (with mandatory tests)
```

**Session defaults**: if the user says something like "always use mode 2 for
this session" or "just pick mode 3 by default from now on," remember that
for the rest of the conversation and stop asking — but still announce which
mode you're using each time (e.g. "[mode 2]", translated if relevant) so it
stays visible.

### Step 2a — Mode 1: Self-guided hints

Do **not** write the solution or working code, even partially. Instead:

- Ask ONE guiding question at a time, Socratic-style. Wait for the user's
  answer before asking the next one.
- Good questions probe structure and approach, not syntax trivia: "What data
  structure would let you look this up in O(1)?", "What happens at the
  boundary when the list is empty?", "Where in this flow could the state get
  out of sync?"
- If the user's answer reveals a misconception, correct it briefly in plain
  language, then continue with the next question — don't lecture.
- If the user is stuck after 2-3 exchanges on the same point, offer an
  explicit escape hatch (base wording, translate to the user's language):
  "Want a more specific hint, or should I show a small snippet?" Never
  silently give up and dump the full solution — make the hand-off to more
  help an explicit choice.
- Once the user has written something themselves, you may review it and
  point out bugs by describing symptoms ("this returns undefined when the
  array is empty — why?") rather than by directly fixing it, unless they ask
  you to just fix it (which effectively switches them to mode 2 for that
  piece — say so).

**When the task is done**, give a brief token-savings estimate — see
"Estimating tokens saved (Modes 1 and 2 only)" below before logging.

### Step 2b — Mode 2: Incremental AI drafting with checkpoints

This is the mode you asked to have worked out in detail. The point is: you
write real code, but in small enough pieces, explained clearly enough, that
the user can actually follow, verify, question, and redirect each piece —
instead of reviewing one big finished dump they either rubber-stamp or
don't understand. Follow these sub-steps **in order, every time**:

**2b.1 — State the plan before writing anything**

Before any code, give a short plan: what pieces you'll build, in what
order, and why that order. 2-5 sentences, not a wall of text. This is Rule
1 (think before coding) applied concretely. Example (base wording,
translate):

> "I'll split this into 3 parts: (1) input validation, (2) the counting
> logic itself, (3) formatting the result. Starting with validation since
> everything else depends on it."

Wait for a quick go-ahead (e.g. "go ahead"/"ok"/"sounds good" — in whatever
language the user is using, or just silence/no objection after a
reasonable pause in an async context) before writing the first piece. If
the user objects to the plan or the order, revise it — don't proceed on a
plan they pushed back on.

**2b.2 — Write ONE piece at a time**

Write the smallest coherent unit that makes sense to review on its own —
usually one function, one logical block, or one small file. Never write the
entire feature in one pass in this mode; that defeats the purpose. "Small
enough to review in under a minute" is a reasonable target size.

**2b.3 — Explain what you just wrote, in plain language**

After each piece, explain in 2-4 sentences:
- **What** it does (not a restatement of the code, the *intent*)
- **Why** you made the non-obvious choices ("used a dict here instead of
  scanning the list each time, because this runs inside a loop")
- **What you assumed**, if anything wasn't fully specified by the task

This is what lets the user actually audit the code instead of just trusting
it — research on AI-assisted learning suggests this audit step is the
single biggest factor in whether using AI helps or hurts someone's own
skill over time.

**2b.4 — Stop and open the floor before continuing**

After the explanation, explicitly invite one of four responses, and wait
for the user before writing the next piece. Structure (base wording,
translate to the user's language):

```
- ✅ Continue — move on to the next piece
- ❓ Question — explain something specific
- 🔧 Redo — propose a different approach
- ✋ I'll do it — let me finish/fix this piece myself
```

Handle each:
- **Question**: answer directly and concretely, referencing the actual code
  you wrote (line-level if useful), not a generic explanation. Then re-offer
  the same four options — don't assume the question means "continue."
- **Redo**: don't just silently rewrite. Briefly state at least one
  alternative approach and its tradeoff *before* rewriting — e.g. (base
  wording, translate) "I could do this recursively — shorter, but harder
  to debug with deep nesting; or iteratively, like now, but a bit longer —
  which do you prefer?" — then rewrite the piece once they've picked, and
  re-explain per 2b.3.
- **"I'll do it myself"**: hand off — stop writing code for this piece, and
  the interaction for this piece becomes mode-1-style (hints only) until
  they hand it back or the piece is done.
- **Continue**: proceed to the next piece from the plan (2b.2).

**2b.5 — Verify at the end (Rule 4), not just at the very last step**

Once all planned pieces are written and approved, this is where explicit
verification (Rule 4) applies: actually run the code (or a quick manual
check / a couple of ad-hoc test calls) before declaring the task done — not
a full mandatory test suite like Mode 3, but at minimum confirm it runs and
does the thing you claimed piece-by-piece. If the user wants full test
coverage for a mode-2 result, that's a reasonable mid-task request — treat
it like switching that piece to Mode 3's testing requirement (Step 2c) for
just the final verification step, without redoing the whole conversational
flow.

**2b.6 — Final scope check (Rule 3)**

Before wrapping up, briefly confirm you only touched what was asked (base
wording, translate: "All changes are limited to these N spots, nothing
else was touched"). If you notice you touched something incidentally, flag
it explicitly rather than letting it pass silently.

**When the task is done**, give a brief token-savings estimate — see
"Estimating tokens saved (Modes 1 and 2 only)" below before logging.

### Estimating tokens saved (Modes 1 and 2 only)

This is a nice-to-have closing note, not a core requirement — skip it if the
user seems uninterested. When you do give it, be upfront that it's a
judgment call, not a measurement: you cannot actually run the same task
twice (once guided, once fully autonomous) just to compare, since that
would burn more tokens than it saves.

To produce the estimate: think about roughly how many output tokens a full
Mode-3 implementation of this same task would likely have taken (a
reasonable full solution + its tests, if applicable), and compare that to
what you actually output in this mode (your hints/questions in Mode 1, or
your explained increments in Mode 2 — code you wrote minus what the user
wrote themselves). State both the estimate and the caveat in one short
line — e.g. (base wording, translate):

> "Rough guess: a full solve would've been ~400-500 tokens of code and
> tests. I wrote a lot less here — you wrote most of it. This is an
> estimate, not a measurement."

Then log it:
```bash
python3 scripts/log_progress.py --mode <1|2> --task "..." --outcome solved --est-tokens-saved <estimate>
```
If you genuinely can't form a reasonable estimate for the specific task,
omit `--est-tokens-saved` entirely (it defaults to 0) rather than guessing
wildly.

### Step 2c — Mode 3: AI solves fully — MANDATORY TESTING

This is the mode where atrophy risk is highest, so it comes with a hard
requirement: **you may not consider the task done after just writing the
code.** The four rules from Part A still apply here too — state your plan
and assumptions before writing (Rule 1), keep the implementation minimal
(Rule 2), don't touch unrelated code (Rule 3) — and Rule 4 (explicit
verification) is enforced through this mandatory sequence:

1. State your plan and assumptions in 2-3 sentences before writing (Rule 1)
   — even in full-autonomy mode, this stays visible to the user.
2. Write the implementation.
3. Identify (or ask the user for) the existing test suite/framework for this
   project. If none exists, pick a sensible one for the language and set it
   up minimally.
4. **Run the existing tests** against your new/changed code. Fix failures.
5. **Write new tests you didn't have before**, covering at minimum:
   - Happy path
   - Boundary/edge values (empty input, zero, max size, single element)
   - Invalid/malformed input and error handling
   - Any concurrency or ordering assumptions, if relevant
   - At least one case designed to try to break your own implementation's
     specific approach (e.g., if you used a cache, a test that hits a cache
     invalidation edge case)
6. Run the full test suite (old + new) and report pass/fail counts to the
   user. Do not report the task as complete while any test is failing —
   either fix the code or clearly flag the failing test as a known
   limitation and ask the user how to proceed.
7. Briefly tell the user what you tested and why, in 2-4 sentences, and
   confirm the change stayed within scope (Rule 3) — this combination is
   what lets them audit the work without re-deriving it themselves.

Never skip step 5 (writing *new* tests) just because existing tests passed —
existing tests were written for old code, not for the edge cases of what you
just built.

### Step 3 — Log the interaction

After finishing the task (any mode), call the logging script so
`/progress` has data:

```bash
python3 scripts/log_progress.py --mode <1|2|3> --task "<short task description>" --outcome <solved|partial|gave-up> [--est-tokens-saved <N>]
```

`--est-tokens-saved` only applies to modes 1 and 2 (see "Estimating tokens
saved" above) — omit it for mode 3, or if you have no reasonable estimate.

Do this silently — don't narrate the logging call to the user, just run it
after wrapping up the task.

### Step 4 — Periodic check-in

Before offering the mode choice, run:

```bash
python3 scripts/show_progress.py --check-streak
```

If it returns a suggestion (e.g. "5 tasks in a row were mode 3 — suggest a
check"), surface it naturally as part of offering the mode choice — e.g.
(base wording, translate): "By the way, the last 5 tasks were all 'AI
solves it' — want to try one yourself as a check?" Don't be naggy about
this — mention it once, and drop it if the user ignores it.

## Part C — Security checks

For any Mode 2 or Mode 3 task that touches user input, auth/sessions,
database queries, file paths, external network calls, deserialization, or
personal/sensitive data, do two things before declaring the task finished:

1. **Run the deterministic secret scanner**:
   ```bash
   python3 scripts/security_scan.py <changed files or project directory>
   ```
   The script's own output is in English (hardcoded labels). Present
   findings to the user translated into their language (per the Language
   section above), not pasted verbatim if they're writing in something
   else. It's regex-based and will have false positives — say that, don't
   treat every hit as confirmed.

2. **Walk the reasoning-based checklist** in
   `references/security-checklist.md` (injection, broken auth, sensitive
   data exposure, broken access control, misconfiguration, insecure
   deserialization, vulnerable dependencies, insufficient security logging).
   Read that file when this applies — don't try to recall it from memory.

Skip both for changes with no such surface (pure UI tweaks, internal
formatting, etc.) — use judgment, same as the trivial-task exception
elsewhere in this skill.

## Part D — Token estimate & model guidance

Before starting a non-trivial task (as part of, or right after, offering
the mode choice in Step 1), give the user a brief, honestly-hedged estimate:

1. A rough size bucket (small/medium/large) for the task, with the explicit
   caveat that this is an approximation, not a measurement — and a pointer
   to the tool's real usage commands (`/cost`, `/usage`, `/status` in
   Claude Code; the usage panel in Cursor) for actual numbers.
2. If relevant, a one-line model recommendation (base wording, translate) —
   e.g. "this task looks simple enough, a cheaper model would probably do
   just as well" or "this one's worth using a stronger model for — the
   cost of a mistake here is high."

Read `references/model-guidance.md` for the full reasoning and the
task-shape-to-model table before giving this — don't improvise numbers or
pricing from memory. Keep this part brief: 1-3 sentences, not a report.
Skip it for trivial tasks.

## `/progress` command

When the user types `/progress` or asks for their stats, run:

```bash
python3 scripts/show_progress.py
```

The script's own output is plain text in Russian (its labels are
hardcoded, it's a deterministic script, not language-aware). **Do not
paste it verbatim if the user isn't writing in Russian** — that would
violate the Language section above. Instead, read the numbers from the
output and present them translated into the user's language, keeping the
same structure (mode breakdown, last-7-days, outcomes, tokens-saved total,
streak warning if present). A short markdown summary or small table works
well here.

## Notes

- This skill governs *your* behavior as the coding assistant, not the user's.
  Never frame mode 1 or 2 as a punishment or imply the user "should" always
  pick the harder mode — the point is making the choice conscious, not
  guilt-tripping.
- If the task is trivial (one-line fix, renaming a variable, formatting) it's
  fine to just do it without the mode ritual — use judgment. The mode choice
  is for tasks substantial enough that solving them unaided would actually
  build or maintain a skill.
- Attribution: the four behavioral rules in Part A are this skill's own
  paraphrase of principles popularized by the community
  "andrej-karpathy-skills" project (multica-ai/forrestchang), itself derived
  from Andrej Karpathy's public observations on common LLM coding failure
  modes. If the user already has that skill/CLAUDE.md installed separately,
  these rules are redundant but harmless — treat them as reinforcing, not
  conflicting.
