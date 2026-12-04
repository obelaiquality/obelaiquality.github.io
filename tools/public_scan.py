#!/usr/bin/env python3
"""Scan the repo working tree for anything that must not be public.

Exit 1 and list file:line when a rule fires. Rules live in public_scan_rules.json (blocked names are stored only as SHA-256 hashes),
reviewed false positives in public_scan_allow.txt. Python 3.9+, stdlib only.
"""
import argparse
import fnmatch
import hashlib
import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
RULES = HERE / "public_scan_rules.json"
ALLOW = HERE / "public_scan_allow.txt"


class Finding(object):
    def __init__(self, path, line, rule, detail):
        self.path, self.line, self.rule, self.detail = path, line, rule, detail

    def __str__(self):
        loc = self.path if not self.line else "%s:%d" % (self.path, self.line)
        return "%s: [%s] %s" % (loc, self.rule, self.detail)


def load_rules(path=RULES):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_allow(path=ALLOW):
    """Lines: <path-glob>:<rule-id>[:<substring>]   # reason (reason is required)."""
    entries = []
    p = Path(path)
    if not p.exists():
        return entries
    for n, raw in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        spec, _, reason = line.partition("#")
        if not reason.strip():
            raise ValueError("%s:%d: allowlist entry needs a '# reason'" % (p.name, n))
        parts = [s.strip() for s in spec.strip().split(":", 2)]
        if len(parts) < 2 or not parts[0] or not parts[1]:
            raise ValueError("%s:%d: expected path:rule[:substring]" % (p.name, n))
        entries.append((parts[0], parts[1], parts[2] if len(parts) > 2 else ""))
    return entries


def allowed(rel, rule, text, allow):
    for glob, arule, sub in allow:
        if arule not in (rule, "*"):
            continue
        if not fnmatch.fnmatchcase(rel, glob):
            continue
        if sub and sub not in text:
            continue
        return True
    return False


def entropy(s):
    if not s:
        return 0.0
    counts = {}
    for ch in s:
        counts[ch] = counts.get(ch, 0) + 1
    return -sum(c / len(s) * math.log(c / len(s), 2) for c in counts.values())


TOKEN_RX = re.compile(r"[a-z0-9]+")


def name_hashes(line, max_n=3):
    """Yield sha256 hex of every 1..max_n token n-gram, space-joined and concatenated."""
    toks = TOKEN_RX.findall(line.lower())
    for n in range(1, max_n + 1):
        for i in range(len(toks) - n + 1):
            gram = toks[i:i + n]
            yield hashlib.sha256(" ".join(gram).encode("utf-8")).hexdigest()
            if n > 1:
                yield hashlib.sha256("".join(gram).encode("utf-8")).hexdigest()


def compile_rules(rules):
    rx = {}
    for rid, r in rules.get("regex_rules", {}).items():
        rx[rid] = [re.compile(p) for p in r["patterns"]]
    terms = {}
    for rid, r in rules.get("name_rules", {}).items():
        terms[rid] = set(h.lower() for h in r.get("hashes", []))
    ent = rules.get("entropy_rule")
    ent_rx = re.compile(ent["key_pattern"]) if ent else None
    return rx, terms, ent_rx


def scan_text(rel, text, rules, compiled, allow):
    rx, terms, ent_rx = compiled
    found = []
    for n, line in enumerate(text.splitlines(), 1):
        for rid, pats in rx.items():
            cfg = rules["regex_rules"][rid]
            for pat in pats:
                for m in pat.finditer(line):
                    hit = m.group(0)
                    if rid == "email":
                        if hit.lower() in [a.lower() for a in cfg.get("allow_matches", [])]:
                            continue
                        domain = hit.rsplit("@", 1)[1].lower()
                        if domain in cfg.get("allow_domains", []):
                            continue
                        if any(domain.endswith(sfx) for sfx in cfg.get("allow_domain_suffixes", [])):
                            continue
                    if allowed(rel, rid, line, allow):
                        continue
                    found.append(Finding(rel, n, rid, hit if rid.startswith("secret") is False else hit[:8] + "..."))
        if terms:
            line_hashes = set(name_hashes(line))
            for rid, hashes in terms.items():
                if line_hashes & hashes and not allowed(rel, rid, line, allow):
                    found.append(Finding(rel, n, rid, "blocked name (%s)" % rid))
        if ent_rx is not None:
            er = rules["entropy_rule"]
            for m in ent_rx.finditer(line):
                val = m.group(1)
                if len(val) >= er["min_value_length"] and entropy(val) >= er["min_entropy_bits"]:
                    if not allowed(rel, er["id"], line, allow):
                        found.append(Finding(rel, n, er["id"], "high-entropy value (%d chars)" % len(val)))
    return found


def scan(root, rules, allow):
    root = Path(root)
    compiled = compile_rules(rules)
    banned = set(e.lower() for e in rules["banned_extensions"])
    # This copy also skips the Astro build folders (dist/ is scanned on its own with --root dist).
    skip = set(rules.get("skip_dirs", [".git"])) | {"node_modules", ".astro", "dist"}
    max_bytes = rules["max_file_bytes"]
    found = []
    for p in sorted(root.rglob("*")):
        rel_parts = p.relative_to(root).parts
        if any(part in skip for part in rel_parts) or not p.is_file():
            continue
        rel = "/".join(rel_parts)
        suffix = p.suffix.lower()
        if suffix in banned or p.name.lower() in banned:
            if not allowed(rel, "banned-extension", "", allow):
                found.append(Finding(rel, 0, "banned-extension", "file type %s is not allowed" % (suffix or p.name)))
            continue
        size = p.stat().st_size
        if size > max_bytes:
            if not allowed(rel, "file-size", "", allow):
                found.append(Finding(rel, 0, "file-size", "%d bytes exceeds %d" % (size, max_bytes)))
            continue
        data = p.read_bytes()
        if b"\0" in data[:8192]:
            continue
        found.extend(scan_text(rel, data.decode("utf-8", "replace"), rules, compiled, allow))
    return found


def scan_commits(rev_range, rules, allow, repo=REPO):
    """Scan commit messages in rev_range (git log --format=%B) with the same text rules."""
    import subprocess
    res = subprocess.run(["git", "-C", str(repo), "log", "--format=%H%x00%B%x01", rev_range],
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if res.returncode != 0:
        raise RuntimeError("git log %s failed: %s" % (rev_range, res.stderr.decode("utf-8", "replace")))
    compiled = compile_rules(rules)
    found = []
    for rec in res.stdout.decode("utf-8", "replace").split("\x01"):
        rec = rec.strip("\n")
        if not rec:
            continue
        sha, _, body = rec.partition("\x00")
        found.extend(scan_text("commit:" + sha.strip()[:10], body, rules, compiled, allow))
    return found


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=str(REPO))
    ap.add_argument("--rules", default=str(RULES))
    ap.add_argument("--allow", default=str(ALLOW))
    ap.add_argument("--commits", metavar="REV_RANGE",
                    help="scan commit messages in this git rev range (e.g. origin/main..HEAD) instead of files")
    a = ap.parse_args(argv)
    rules, allow = load_rules(a.rules), load_allow(a.allow)
    if a.commits:
        try:
            findings = scan_commits(a.commits, rules, allow, a.root)
        except RuntimeError as e:
            print("public_scan: " + str(e).splitlines()[0])
            return 2
    else:
        findings = scan(a.root, rules, allow)
    for f in findings:
        print(f)
    if findings:
        print("public_scan: %d finding(s)" % len(findings))
        return 1
    print("public_scan: clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
