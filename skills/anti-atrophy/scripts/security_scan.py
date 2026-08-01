#!/usr/bin/env python3
"""
Lightweight, dependency-free static scan for common hardcoded-secret
patterns and a few high-risk code smells. This is deliberately simple and
regex-based — it will not catch everything a dedicated tool (Semgrep,
CodeQL, gitleaks) would, and it WILL produce false positives sometimes. Its
job is to be a fast, zero-setup first pass that runs on every mode-2/3
finalization, not a replacement for real security tooling on sensitive
projects.

Usage:
    python3 security_scan.py <file_or_dir> [<file_or_dir> ...]
    python3 security_scan.py .                     # scan current directory

Exit code is 0 even if findings exist (this is advisory, not a hard gate) —
the calling skill decides whether to block on findings.
"""

import argparse
import os
import re
import sys

# (label, compiled regex, why it matters)
SECRET_PATTERNS = [
    ("AWS Access Key ID",
     re.compile(r"AKIA[0-9A-Z]{16}"),
     "Looks like a live AWS access key ID."),
    ("Generic API key assignment",
     re.compile(r"(?i)(api[_-]?key|apikey)\s*[:=]\s*['\"][A-Za-z0-9_\-]{16,}['\"]"),
     "Hardcoded API key literal."),
    ("Generic secret/token assignment",
     re.compile(r"(?i)(secret|token|access[_-]?key)\s*[:=]\s*['\"][A-Za-z0-9_\-/+=]{16,}['\"]"),
     "Hardcoded secret/token literal."),
    ("Hardcoded password",
     re.compile(r"(?i)password\s*[:=]\s*['\"](?!.*\{)[^'\"]{4,}['\"]"),
     "Hardcoded password literal (excludes obvious placeholders/templates)."),
    ("Private key block",
     re.compile(r"-----BEGIN (RSA |EC |OPENSSH |)PRIVATE KEY-----"),
     "An embedded private key block."),
    ("Slack token",
     re.compile(r"xox[baprs]-[0-9A-Za-z-]{10,}"),
     "Looks like a Slack API token."),
    ("Generic bearer token in code",
     re.compile(r"(?i)authorization['\"]?\s*[:=]\s*['\"]Bearer\s+[A-Za-z0-9_\-.]{16,}['\"]"),
     "Hardcoded Authorization/Bearer header value."),
]

# File extensions worth scanning; skip binaries, images, lockfiles, etc.
SCAN_EXTENSIONS = {
    ".py", ".js", ".ts", ".jsx", ".tsx", ".java", ".go", ".rb", ".php",
    ".c", ".cpp", ".cs", ".rs", ".sh", ".yml", ".yaml", ".json", ".env",
    ".toml", ".ini", ".cfg", ".env.example",
}

SKIP_DIR_NAMES = {".git", "node_modules", "venv", ".venv", "__pycache__",
                   "dist", "build", ".next", "anti-atrophy-log"}


def iter_files(paths):
    for path in paths:
        if os.path.isfile(path):
            yield path
        elif os.path.isdir(path):
            for root, dirs, files in os.walk(path):
                dirs[:] = [d for d in dirs if d not in SKIP_DIR_NAMES]
                for fname in files:
                    ext = os.path.splitext(fname)[1]
                    if ext in SCAN_EXTENSIONS or fname == ".env":
                        yield os.path.join(root, fname)


def scan_file(path):
    findings = []
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            for lineno, line in enumerate(f, start=1):
                for label, pattern, why in SECRET_PATTERNS:
                    if pattern.search(line):
                        findings.append((path, lineno, label, why, line.strip()[:100]))
    except OSError:
        pass
    return findings


def main():
    parser = argparse.ArgumentParser(description="Scan files for hardcoded secrets.")
    parser.add_argument("paths", nargs="+", help="Files or directories to scan")
    args = parser.parse_args()

    all_findings = []
    for path in iter_files(args.paths):
        all_findings.extend(scan_file(path))

    if not all_findings:
        print("security_scan: no obvious hardcoded secrets found (regex-based, not exhaustive).")
        return

    print(f"security_scan: {len(all_findings)} potential issue(s) found:\n")
    for path, lineno, label, why, snippet in all_findings:
        print(f"  {path}:{lineno}  [{label}]")
        print(f"    {why}")
        print(f"    > {snippet}")
        print()

    print("Note: regex-based scan, false positives are possible (e.g. test "
          "fixtures, placeholder values). Review each before dismissing.")


if __name__ == "__main__":
    main()
