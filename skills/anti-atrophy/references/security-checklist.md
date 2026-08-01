# Security checklist (OWASP-informed, reasoning-based)

Run this checklist when finalizing Mode 2 or Mode 3 output that touches any
of: user input, authentication/sessions, database queries, file paths,
external network calls, deserialization, or personal/sensitive data. Skip it
for pure UI/formatting/internal-utility changes with no such surface.

This is judgment-based (unlike `scripts/security_scan.py`, which is
deterministic pattern matching) — go through each category and actually
think about whether it applies, don't just check the box.

## Categories to walk through

**Injection** — Is any user-controlled input concatenated directly into a
SQL query, shell command, file path, or template string? If so, it needs
parameterization (prepared statements, parameterized queries) or proper
escaping, not string concatenation.

**Broken authentication / session handling** — If this touches login,
tokens, or sessions: are tokens generated with a cryptographically secure
method? Is there a clear expiry? Is anything comparing secrets with a
non-constant-time comparison (timing attack risk) where that matters?

**Sensitive data exposure** — Does this log, print, or return in an API
response anything that shouldn't leave the system (passwords, full tokens,
PII, internal stack traces to end users)? Redact or omit rather than log
verbatim.

**Broken access control** — If this is an endpoint or function that acts on
a resource by ID, does it verify the *current* user is actually allowed to
access *that specific* resource, not just that they're logged in at all?
(The classic bug: checking "is authenticated" but not "is authorized for
this exact object.")

**Security misconfiguration** — New config, new dependency, new
environment variable? Check it isn't shipping a default/example secret,
isn't overly permissive (e.g. CORS `*`, debug mode on in what looks like a
production path), and doesn't disable a safety check "just for now."

**Insecure deserialization** — Is anything deserializing data from an
untrusted source (`pickle`, `eval`, unsafe YAML loaders, etc.)? These can
lead to arbitrary code execution — use safe/restricted deserialization
instead.

**Known-vulnerable dependencies** — If a new dependency was added, is there
an obviously more-maintained/less-flagged alternative? A quick sanity check
is enough here, not a full audit — flag it for the user rather than
blocking.

**Insufficient logging for security-relevant events** — For
auth/authorization/payment-adjacent code: are failures (failed login,
permission denied, etc.) logged in a way that would let someone reconstruct
what happened during an incident, without logging the secret itself?

## What to do with findings

- If you find something that's a clear, fixable issue within the current
  task's scope: fix it and say what you fixed and why.
- If it's a pre-existing issue you noticed but is outside the current
  task's scope: **don't silently fix it** (this would violate the surgical
  changes rule) — mention it to the user as a separate flag: "заметил
  отдельную проблему X, не стал трогать, скажите если хотите, чтобy
  исправил отдельно."
- If you're not sure whether something is actually exploitable in context:
  say so explicitly rather than either over-claiming a vulnerability or
  silently ignoring it.
