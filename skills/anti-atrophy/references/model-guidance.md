# Token estimate & model guidance

## Important honesty caveat

You (the model) cannot precisely predict your own token usage in advance —
it depends on how much back-and-forth the task actually takes, how much
context is already loaded, and how many iterations are needed. Any number
you give before starting is a **rough order-of-magnitude estimate based on
task complexity**, not a measurement. Say so explicitly every time you give
one — don't present it as precise.

The actually-accurate numbers come from the tool, not from you:
- **Claude Code, API billing**: `/cost` shows real token usage and dollar
  cost for the current session, with per-model breakdown.
- **Claude Code, subscription (Pro/Max/Team)**: `/cost` won't show a dollar
  figure (that's API-only) but still shows token counts; `/usage` and
  `/status` show quota consumption against the plan's rolling window.
- **Cursor**: usage is credit-based; check the usage panel in Cursor's
  settings for actual credit consumption per session.

Point the user to these instead of trusting your own pre-task guess for
anything that matters.

## Giving a rough pre-task estimate

When asked, or as a courtesy before starting a non-trivial task, classify
the task into one of three buckets and say which one, plus the caveat above:

| Bucket | Rough shape of the task | Order of magnitude (output tokens) |
|---|---|---|
| Small | One function, small fix, single file, no new tests needed | Low hundreds to ~1-2K |
| Medium | New feature touching 2-5 files, or Mode 3 with a full test suite | ~2K-8K |
| Large | Multi-file refactor, new subsystem, extensive test coverage, several iteration rounds | 8K+, and genuinely hard to bound in advance |

Mode matters too: Mode 1 (hints only) is usually far cheaper in your own
output than Mode 2 or 3, since you're not generating implementation code —
but it may take more conversation turns, which has its own cost.

## Model choice guidance

This is heuristic guidance based on task shape, not a benchmark you ran.
Say so. The actual quality difference between models for a *specific* task
can only be confirmed by trying — offer this as a starting recommendation,
not a guarantee.

**General pattern**: smaller/faster models (e.g. Haiku-class) cost
meaningfully less per token than larger reasoning models (e.g. Opus-class)
— roughly on the order of 5x cheaper per input token, though exact
multipliers change over time and you should not quote a specific current
price from memory; point the user to current published pricing if they need
exact numbers.

| Task shape | Likely best fit | Why |
|---|---|---|
| Boilerplate, CRUD, formatting, simple scripts, well-known patterns | Smaller/faster model | Quality is very likely equivalent for this kind of task; cost and latency both drop a lot. Using a large reasoning model here mostly just costs more without a quality gain. |
| Everyday feature work, typical bug fixes, moderate refactors | Mid-size model (your current default is usually fine) | Balanced; this is what most Mode 2/3 tasks should use by default. |
| Architecture decisions, subtle concurrency/algorithmic bugs, large multi-file refactors, security-sensitive logic | Larger reasoning model | Worth the extra cost specifically because mistakes here are expensive to find later — a cheaper model is more likely to miss a subtle issue, and re-doing the task costs more than the token savings would have.|

**How to present this to the user**: if you think a cheaper model would
likely do just as well for the specific task at hand, say so plainly —
"эта задача выглядит достаточно простой, скорее всего модель подешевле
справится так же — но точно сказать можно только попробовав" — rather than
silently defaulting to whatever model is currently active. If the task
looks like it genuinely warrants a stronger model and the user is on a
cheaper one, say that too, with the same honesty about it being a
recommendation, not a certainty.
