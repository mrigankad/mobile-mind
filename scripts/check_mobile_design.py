#!/usr/bin/env python3
"""Review a mobile feature design (markdown) for offline behaviour, network
retries, lifecycle and process death, startup and resource budgets, device
range, permissions in context, backward-compatible APIs, staged rollout and
crash-free targets. Flags red-flag phrases.

Usage:
    python -I check_mobile_design.py design.md

The design uses the headings in references/design-template.md. A missing
heading is reported. Keyword checks read the section they belong to. Numbers
are read from the lines that name the metric.

Score out of 100:
    Sections        16  12 required headings, equal share
    Offline         14  offline 4, queue or outbox or local 4, conflict 3, sync 3
    Network         10  timeout with a number 4, backoff or jitter 3, idempotent 3
    Lifecycle       10  process death or restore 5, background or resume 5
    Startup          8  cold start with a number 4, p50 or p90 2, first frame 2
    Devices          8  minimum OS version 3, dp or pt width 2, small screen 3
    Resources        8  memory in MB 3, battery or wake lock 3, size 2
    Permissions      6  in context or rationale 3, denied fallback 3
    Compatibility    6  backward compatible 3, minimum app version 3
    Rollout          8  percent steps 4, staged 2, halt or kill switch 2
    Crash and health 6  crash-free with a number 3, ANR with a number 3
    Red flags       -5 per FAIL, -2 per WARN, floor 0

A flag is not counted when a negation word ("never", "not", "without") sits
within 25 characters before it, so "never a fixed sleep" passes.

Suggested status: BLOCKED if any FAIL, DONE_WITH_CONCERNS if any WARN or the
score is under 90, otherwise DONE. Exit code is always 0.
"""
import argparse
import re
import sys

SECTIONS = {
    "Scope": "FAIL",
    "Offline": "FAIL",
    "Network": "FAIL",
    "Lifecycle": "FAIL",
    "Startup budget": "WARN",
    "Devices": "WARN",
    "Resources": "WARN",
    "Permissions": "WARN",
    "Compatibility": "FAIL",
    "Rollout": "FAIL",
    "Crash and health": "FAIL",
    "Risks": "WARN",
}

NEGATED = r"\b(never|not|no|avoid|instead of|without|rather than)\b"

RED_FLAGS = [
    ("FAIL", "assumes the network is always there",
     r"always online|requires (a )?(network|connection) for (every|all)|no offline"),
    ("FAIL", "unbounded retry",
     r"retry forever|infinite retr\w*|retry indefinitely"),
    ("FAIL", "write retried without a key",
     r"(retry[^\n]{0,40}(payment|charge|order|submit)|(payment|charge|order|submit)[^\n]{0,20}retry)[^\n]{0,40}without (a )?(key|idempot)"),
    ("FAIL", "all permissions at launch",
     r"request all permissions|permissions? (on|at) (first )?launch|ask for all permissions"),
    ("FAIL", "wake lock held indefinitely",
     r"wake ?lock[^\n]{0,30}(forever|indefinitely|always)"),
    ("FAIL", "forced update with no path",
     r"force[sd]? update (for|on) every|force update without"),
    ("WARN", "polling in seconds",
     r"poll\w*[^\n]{0,30}every ([1-5]?\d) ?(s|sec|seconds)\b"),
    ("WARN", "full rollout on day one",
     r"(100|hundred) ?(%|percent)[^\n]{0,30}(day one|day 1|launch|release day|immediately)|release to (all|every) (users|devices)"),
    ("FAIL", "forced update for everyone at once",
     r"force[sd]? (everyone|all users|all devices)"),
    ("WARN", "support dropped at once",
     r"drop support (for|of) (old|all)[^\n]{0,30}(now|immediately|today)"),
    ("WARN", "placeholder marker",
     r"\bTBD\b|\bTODO\b"),
]

VAGUE = re.compile(r"\b(fast|faster|snappy|quick|lightweight|smooth)\b", re.I)
NUM = re.compile(r"\d")


def parse_sections(lines):
    """Return {heading lowercased: [line text, ...]} for '## ' headings."""
    out, current = {}, None
    for line in lines:
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            current = m.group(1).lower()
            out.setdefault(current, [])
            continue
        if current is not None:
            out[current].append(line)
    return out


def has(pattern, text):
    return re.search(pattern, text, re.I | re.M) is not None


def section_text(sections, name):
    return "\n".join(sections.get(name.lower(), []))


def flagged(pattern, line):
    """True if a match is not preceded by a negation within 25 characters."""
    for m in re.finditer(pattern, line, re.I):
        window = line[max(0, m.start() - 25):m.start()]
        if not re.search(NEGATED, window, re.I):
            return True
    return False


def main():
    ap = argparse.ArgumentParser(description="Score a mobile feature design.")
    ap.add_argument("design", help="path to design.md")
    args = ap.parse_args()

    try:
        with open(args.design, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
    except OSError as exc:
        print(f"FAIL cannot read design: {exc}")
        print("Score: 0/100")
        print("Suggested status: BLOCKED")
        return 0

    text = "\n".join(lines)
    sections = parse_sections(lines)
    out = []  # (status, message)
    earned = 0.0

    # Sections (16): equal share of 12 headings
    for name, sev in SECTIONS.items():
        if name.lower() in sections:
            out.append(("OK", f"section present: {name}"))
            earned += 16 / len(SECTIONS)
        else:
            out.append((sev, f"section missing: {name}"))

    # Offline (14)
    off = section_text(sections, "Offline")
    for pattern, pts, sev, label in [
        (r"offline", 4, "FAIL", "offline state named"),
        (r"queue|outbox|local|cache|draft", 4, "FAIL", "local queue or cache"),
        (r"conflict|merge|last write|server wins|user chooses", 3, "WARN", "conflict rule"),
        (r"sync", 3, "WARN", "sync rule"),
    ]:
        if has(pattern, off):
            out.append(("OK", f"offline: {label}"))
            earned += pts
        else:
            out.append((sev, f"offline: {label} not found"))

    # Network (10)
    net = section_text(sections, "Network")
    if has(r"timeout[^\n]{0,40}\d|\d+\s?(ms|s|seconds)[^\n]{0,20}timeout", net):
        out.append(("OK", "network: timeout with a number"))
        earned += 4
    else:
        out.append(("FAIL", "network: no timeout value"))
    if has(r"backoff|jitter", net):
        out.append(("OK", "network: backoff or jitter"))
        earned += 3
    else:
        out.append(("WARN", "network: no backoff rule"))
    if has(r"idempoten", net):
        out.append(("OK", "network: idempotent writes"))
        earned += 3
    else:
        out.append(("WARN", "network: writes not marked idempotent"))

    # Lifecycle (10)
    life = section_text(sections, "Lifecycle")
    if has(r"process death|killed|restor", life):
        out.append(("OK", "lifecycle: process death or restore"))
        earned += 5
    else:
        out.append(("FAIL", "lifecycle: process death not covered"))
    if has(r"background|foreground|resume|onStop|lifecycle", life):
        out.append(("OK", "lifecycle: background or resume"))
        earned += 5
    else:
        out.append(("WARN", "lifecycle: background or resume not covered"))

    # Startup budget (8)
    su = section_text(sections, "Startup budget")
    if has(r"cold start[^\n]{0,60}\d", su):
        out.append(("OK", "startup: cold start with a number"))
        earned += 4
    else:
        out.append(("FAIL", "startup: no cold start target in ms"))
    if has(r"p50|p90|p95", su):
        out.append(("OK", "startup: percentile named"))
        earned += 2
    else:
        out.append(("WARN", "startup: no percentile (p50, p90)"))
    if has(r"first (useful )?frame|first screen", su):
        out.append(("OK", "startup: first frame defined"))
        earned += 2
    else:
        out.append(("WARN", "startup: first frame not defined"))

    # Devices (8)
    dev = section_text(sections, "Devices")
    if has(r"(android|ios)\s?\d+", dev):
        out.append(("OK", "devices: minimum OS version"))
        earned += 3
    else:
        out.append(("FAIL", "devices: no minimum OS version"))
    if has(r"\d+\s?(dp|pt|px)\b", dev):
        out.append(("OK", "devices: width in dp or pt"))
        earned += 2
    else:
        out.append(("WARN", "devices: no width in dp or pt"))
    if has(r"small screen|narrow|320|tablet|fold", dev):
        out.append(("OK", "devices: small or large screen case"))
        earned += 3
    else:
        out.append(("WARN", "devices: no small-screen case"))

    # Resources (8)
    res = section_text(sections, "Resources")
    if has(r"\d+\s?(MB|mb)\b", res):
        out.append(("OK", "resources: memory in MB"))
        earned += 3
    else:
        out.append(("WARN", "resources: no memory value in MB"))
    if has(r"battery|wake ?lock|background (call|job|work)|location", res):
        out.append(("OK", "resources: battery or background work"))
        earned += 3
    else:
        out.append(("WARN", "resources: battery use not covered"))
    if has(r"(download|app|install|build) size[^\n]{0,40}\d|\d+(\.\d+)?\s?MB[^\n]{0,30}(added|size)", res):
        out.append(("OK", "resources: size added"))
        earned += 2
    else:
        out.append(("WARN", "resources: download size not stated"))

    # Permissions (6)
    perm = section_text(sections, "Permissions")
    if has(r"in context|rationale|reason screen|when (the user|needed)|just-in-time", perm):
        out.append(("OK", "permissions: asked in context"))
        earned += 3
    else:
        out.append(("WARN", "permissions: timing of the prompt not stated"))
    if has(r"denied|denial|fallback|manual", perm):
        out.append(("OK", "permissions: denied fallback"))
        earned += 3
    else:
        out.append(("WARN", "permissions: no fallback when denied"))

    # Compatibility (6)
    comp = section_text(sections, "Compatibility")
    if has(r"backward|older app|old app|previous (app|version|build)|optional", comp):
        out.append(("OK", "compatibility: backward-compatible change"))
        earned += 3
    else:
        out.append(("FAIL", "compatibility: old app versions not addressed"))
    if has(r"minimum (supported )?(app )?version|min app version|\d\.\d+", comp):
        out.append(("OK", "compatibility: minimum app version"))
        earned += 3
    else:
        out.append(("WARN", "compatibility: no minimum app version"))

    # Rollout (8)
    roll = section_text(sections, "Rollout")
    if has(r"\d+\s?(%|percent)", roll):
        out.append(("OK", "rollout: percentage steps"))
        earned += 4
    else:
        out.append(("FAIL", "rollout: no percentage steps"))
    if has(r"staged|stages|steps", roll):
        out.append(("OK", "rollout: staged"))
        earned += 2
    else:
        out.append(("WARN", "rollout: not described as staged"))
    if has(r"halt|rollback|kill switch|pause", roll):
        out.append(("OK", "rollout: halt or kill switch"))
        earned += 2
    else:
        out.append(("WARN", "rollout: no halt rule"))

    # Crash and health (6)
    health = section_text(sections, "Crash and health")
    crash_line = next((ln for ln in health.splitlines()
                       if has(r"crash-free", ln) and NUM.search(ln)), None)
    if crash_line:
        out.append(("OK", "health: crash-free target with a number"))
        earned += 3
        m = re.search(r"(\d+(?:\.\d+)?)\s?(%|percent)", crash_line)
        if m and float(m.group(1)) < 99.5:
            out.append(("WARN", f"health: crash-free target {m.group(1)} is under 99.5"))
    else:
        out.append(("FAIL", "health: no crash-free target with a number"))
    if has(r"ANR", health) and NUM.search(health):
        out.append(("OK", "health: ANR rate with a number"))
        earned += 3
    else:
        out.append(("WARN", "health: no ANR rate target"))

    # Vague speed words with no number on the line (outside Startup budget)
    current = None
    for no, line in enumerate(lines, 1):
        h = re.match(r"^##\s+(.+?)\s*$", line)
        if h:
            current = h.group(1).lower()
            continue
        if current == "startup budget" or not line.strip():
            continue
        if VAGUE.search(line) and not NUM.search(line) and not has(NEGATED, line):
            out.append(("WARN", f"line {no}: vague speed word with no number"))

    # Red flags
    penalty = 0
    for sev, label, pattern in RED_FLAGS:
        hits = [no for no, line in enumerate(lines, 1) if flagged(pattern, line)]
        if hits:
            out.append((sev, f"red flag: {label} at line(s) {', '.join(map(str, hits[:5]))}"))
            penalty += 5 if sev == "FAIL" else 2

    score = max(0, min(100, round(earned - penalty)))

    for status, msg in out:
        print(f"{status:4} {msg}")

    fails = sum(1 for s, _ in out if s == "FAIL")
    warns = sum(1 for s, _ in out if s == "WARN")
    oks = sum(1 for s, _ in out if s == "OK")
    print(f"Counts: OK {oks}, WARN {warns}, FAIL {fails}")
    print(f"Score: {score}/100")
    if fails:
        status = "BLOCKED"
    elif warns or score < 90:
        status = "DONE_WITH_CONCERNS"
    else:
        status = "DONE"
    print(f"Suggested status: {status}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
