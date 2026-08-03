# Contributing to anti-atrophy

Thanks for considering it — this is a young project and there's real room
to shape it.

## Ways to contribute

- **Language support** — the skill's internal example text is in English
  and translates at runtime, but if you find a case where translation
  breaks or reads awkwardly, open an issue with the example.
- **Better hints** — Mode 1's Socratic questions are a first pass. If you
  have a better way to phrase a guiding question for a common case
  (recursion, off-by-one errors, race conditions), open a PR or an issue.
- **Security patterns** — `security_scan.py` is intentionally simple
  regex matching. If you hit a common secret pattern it misses (a specific
  cloud provider's key format, for instance), add it with a test case.
- **Adapters for other agents** — if you use this with an agent not yet
  mentioned in the README and had to tweak something, share what changed.
- **Just using it and something felt wrong** — open an issue even without
  a fix in mind. Friction reports are as useful as code.

## Before opening a PR

1. Test any script change directly (`python3 scripts/<file>.py`) with both
   a normal case and an edge case — no test framework required, just show
   it works.
2. If you change `SKILL.md` behavior, describe in the PR what you tested
   it against (which agent, what prompt) — behavior changes are hard to
   verify from the diff alone.
3. Keep `SKILL.md` under roughly 500 lines. If your addition is detailed
   guidance rather than core flow, put it in `references/` instead and
   link to it, following the existing pattern.

## Code of conduct

Be direct, be kind, assume good faith. Disagree about design decisions
openly — that's what Discussions is for.
