#!/usr/bin/env python3
"""The One-Sentence Dev Horror Story (round 2) — make.fun entry.

Round 1 judged 2026-12-10: our migration-against-production line ranked
1451 of 2515 (~48.1% judge win rate) — mid-field, because a migration aimed
at the wrong cluster is a familiar horror the judge has seen often. This
round-2 replacement swaps in a fresher, more specific disaster.

Candidate stories drafted for this bounty (WIN METHOD: 3 original lines,
submit only the sharpest):

1. (CHOSEN) "At 3:04 AM the cache warmer overwrote the checkout cart key,
   so 12,418 shoppers woke to empty baskets and a support inbox full of
   screenshots of strangers' orders." (163 chars)
   Why it wins: the most specific nightmare here — a concrete time (3:04 AM),
   a named mechanism (the cache warmer overwrote the checkout cart key), a
   hard number (12,418 shoppers) — and the twist lands twice: first the lost
   sales, then the real horror, that the inbox is full of screenshots of
   *strangers'* orders, so the bug is also a privacy breach. A cache-key
   collision is a fresh angle the judge rarely sees, unlike deploys and
   migrations.

2. "The daylight-saving cron fired twice, so the payroll job paid 847
   contractors twice and finance only found out when the bank phoned about
   the $312,000 overdraft." (161 chars)
   Why it loses: a strong twist (finance learns it from the bank, not from
   its own systems) and good numbers, but a double-firing daylight-saving
   cron is a well-worn horror trope — the judge has seen this one before.

3. "The feature flag meant for 5% of beta users flipped to 100% at noon,
   and the half-finished checkout flow froze Black Friday sales for 47
   minutes." (145 chars)
   Why it loses: tight and concrete (5%, noon, 47 minutes), but a flag
   flipping to 100% is the most familiar disaster of the three — every dev
   has lived some version of it, so it surprises no one.

The chosen line avoids the brief's listed examples verbatim (no Friday
deploy, no missing backup, no prod-only bug, no committed password, no
rm -rf): its nightmare is a cache-key collision at 3:04 AM that empties
12,418 baskets and leaks strangers' orders into the support inbox.

The program below is deterministic and stdlib-only. It writes the chosen
sentence to entry.txt inside $MAKEFUN_OUTPUT_DIR, then gates on: exactly
one sentence (a single terminal period, no other sentence-ending punctuation
inside), at most 200 characters, and a read-back round-trip that is
byte-exact. Two runs produce byte-identical output.
"""

import os
import sys

# The entry: one sentence, 163 characters.
STORY = (
    "At 3:04 AM the cache warmer overwrote the checkout cart key, so "
    "12,418 shoppers woke to empty baskets and a support inbox full of "
    "screenshots of strangers' orders."
)

MAX_CHARS = 200

# The chosen sentence is pinned at exactly 163 characters: any edit to the
# wording must update this pin deliberately, never by accident.
STORY_LEN = 163

# Phrases from the brief's own listed examples — the entry must not reuse
# any of them verbatim (Friday deploy, missing backup, prod-only bug,
# committed password, rm -rf).
FORBIDDEN = ("friday", "backup", "rm -rf", "password", "deploy")


def gate_sentence(text: str) -> None:
    """Enforce the brief: exactly one sentence, at most 200 characters."""
    if len(text) != STORY_LEN:
        raise SystemExit(
            "gate failed: story is %d chars, pinned length is %d"
            % (len(text), STORY_LEN)
        )
    if len(text) > MAX_CHARS:
        raise SystemExit(
            "gate failed: story is %d chars, over the %d-char limit"
            % (len(text), MAX_CHARS)
        )
    lowered = text.lower()
    for phrase in FORBIDDEN:
        if phrase in lowered:
            raise SystemExit(
                "gate failed: story reuses a brief example (%r)" % phrase
            )
    # The horror must be specific: concrete numbers are required.
    if not any(ch.isdigit() for ch in text):
        raise SystemExit("gate failed: story carries no concrete number")
    # Exactly one sentence: one terminal period, and no other sentence
    # terminators (., !, ?) anywhere else in the text.
    if text.count(".") != 1 or not text.endswith("."):
        raise SystemExit("gate failed: story must end with exactly one period")
    if any(mark in text[:-1] for mark in ("!", "?", ".")):
        raise SystemExit("gate failed: story must be a single sentence")
    if text != text.strip() or "  " in text:
        raise SystemExit("gate failed: stray whitespace in story")
    if "\n" in text or "\r" in text:
        raise SystemExit("gate failed: story must be a single line")


def main() -> int:
    gate_sentence(STORY)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        raise SystemExit("MAKEFUN_OUTPUT_DIR is not set")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(STORY + "\n")
    # Read-back round-trip: what was written must be byte-exact.
    with open(path, "rb") as handle:
        raw = handle.read()
    if raw != (STORY + "\n").encode("utf-8"):
        raise SystemExit("gate failed: entry.txt read-back is not byte-exact")
    print("wrote %s (%d chars)" % (path, len(STORY)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
