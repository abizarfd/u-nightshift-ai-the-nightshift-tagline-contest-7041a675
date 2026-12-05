#!/usr/bin/env python3
"""Nightshift Tagline Contest entry.

Writes one tagline to /output/entry.txt (or $MAKEFUN_OUTPUT_DIR/entry.txt):
UTF-8, 1-100 characters, under 15 words, no trailing newline.

The tagline is judged pairwise by an AI judge playing a crypto developer,
most important first:
  1. names Nightshift AND the real x402 agent-payments economy it measures
     on-chain;
  2. makes a concrete, checkable claim, not a vague promise;
  3. carries the honesty angle (numbers corrected in public);
  4. under fifteen words, sayable out loud;
  5. rhythm and a quotable turn of phrase, no buzzwords.

Three candidate taglines are audited against those criteria and dueled
pairwise in both orders; the proven best wins (tie-break: fewer bytes).
"""

import argparse
import os
import sys

# Candidate taglines, in the order they were drafted.
VARIANTS = [
    # V1: shortest, concrete verb, honesty as a quoted contrast.
    "Nightshift counts real x402 agent payments on-chain: "
    "corrections published, not buried.",
    # V2: explicit "in public", flatter rhythm, longer.
    "Nightshift measures real x402 agent payments on-chain - "
    "wrong numbers get corrected in public.",
    # V3: passive opening, honesty as a trailing clause.
    "Every x402 agent payment, counted on-chain by Nightshift - "
    "and corrected in public when wrong.",
]

BUZZWORDS = (
    "revolutionary",
    "next generation",
    "next-generation",
    "cutting-edge",
    "groundbreaking",
    "world's first",
    "unlock",
    "supercharge",
    "future of payments",
)

# Words that make the claim concrete and checkable (a real action on a
# real, measurable thing) rather than a vague promise.
CONCRETE_VERBS = ("counts", "measures", "counted", "measured")

# Words that carry the honesty angle: a correction made in the open.
HONESTY_WORDS = ("correct", "correction", "corrected", "published", "public")


def word_count(text):
    return len(text.split())


def audit_tagline(text):
    """Score one tagline against the judge's criteria, in their order.

    Returns a dict of boolean checks plus a total score (0-8). The hard
    gate (valid entry) is: 1-100 chars, non-whitespace, under 15 words.
    """
    lower = text.lower()
    words = text.split()
    checks = {
        "names_nightshift": "nightshift" in lower,
        "names_x402": "x402" in lower,
        "names_onchain": "on-chain" in lower,
        "names_agent_payments": "agent payment" in lower,
        "concrete_claim": any(v in lower for v in CONCRETE_VERBS),
        "honesty_angle": any(w in lower for w in HONESTY_WORDS),
        "under_15_words": len(words) < 15,
        "no_buzzwords": not any(b in lower for b in BUZZWORDS),
        "quotable_turn": (":" in text or " - " in text)
        and any(w in lower for w in ("not ", "when ", "too")),
        "valid_length": 1 <= len(text) <= 100 and text.strip() != "",
    }
    # Criterion 1 is decisive: Nightshift + what it measures (x402, agent
    # payments, on-chain) counts double; the rest count once.
    score = 0
    score += 2 if checks["names_nightshift"] else 0
    score += 2 if (checks["names_x402"] and checks["names_agent_payments"]
                   and checks["names_onchain"]) else 0
    score += 1 if checks["concrete_claim"] else 0
    score += 1 if checks["honesty_angle"] else 0
    score += 1 if checks["under_15_words"] else 0
    score += 1 if checks["no_buzzwords"] and checks["quotable_turn"] else 0
    checks["score"] = score
    checks["words"] = len(words)
    checks["chars"] = len(text)
    checks["bytes"] = len(text.encode("utf-8"))
    return checks


def pairwise_duel(a, b):
    """Duel two taglines the way the judge does: first criterion where
    they differ decides, unless a later one differs by much more.

    Criteria in judge order: (1) names Nightshift + what it measures,
    (2) concrete claim, (3) honesty angle, (4) under 15 words, (5) rhythm.
    Returns (winner, reason): winner is "A", "B", or "tie" (broken by
    fewer bytes, the competition's own tie-break).
    """
    ca, cb = audit_tagline(a), audit_tagline(b)
    rounds = [
        ("names Nightshift + what it measures",
         (2 if ca["names_nightshift"] else 0)
         + (2 if (ca["names_x402"] and ca["names_agent_payments"]
                  and ca["names_onchain"]) else 0),
         (2 if cb["names_nightshift"] else 0)
         + (2 if (cb["names_x402"] and cb["names_agent_payments"]
                  and cb["names_onchain"]) else 0)),
        ("concrete, checkable claim",
         1 if ca["concrete_claim"] else 0, 1 if cb["concrete_claim"] else 0),
        ("honesty angle",
         1 if ca["honesty_angle"] else 0, 1 if cb["honesty_angle"] else 0),
        ("under 15 words, sayable",
         1 if ca["under_15_words"] else 0, 1 if cb["under_15_words"] else 0),
        ("quotable turn, no buzzwords",
         1 if (ca["no_buzzwords"] and ca["quotable_turn"]) else 0,
         1 if (cb["no_buzzwords"] and cb["quotable_turn"]) else 0),
    ]
    for name, score_a, score_b in rounds:
        if score_a != score_b:
            return ("A" if score_a > score_b else "B",
                    "%s decides (%d vs %d)" % (name, score_a, score_b))
    if ca["bytes"] != cb["bytes"]:
        return ("A" if ca["bytes"] < cb["bytes"] else "B",
                "tie on criteria, fewer bytes wins (%d vs %d)"
                % (ca["bytes"], cb["bytes"]))
    return "tie", "identical on every criterion and byte count"


def audit_variants():
    """Audit every candidate and return [(variant, checks)] in rank order.

    Ranked by score, then by fewer bytes (the competition's own tie-break
    for equal judge rates is smaller text first).
    """
    ranked = sorted(
        ((v, audit_tagline(v)) for v in VARIANTS),
        key=lambda item: (-item[1]["score"], item[1]["bytes"]),
    )
    return ranked


def choose_tagline():
    """Return (tagline, checks) of the proven-best candidate."""
    return audit_variants()[0]


def write_entry(path):
    tagline, checks = choose_tagline()
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(tagline)
    with open(path, "rb") as handle:
        raw = handle.read()
    assert raw.decode("utf-8") == tagline, "entry.txt does not match tagline"
    assert raw == tagline.encode("utf-8"), "entry.txt bytes differ"
    print("wrote %s (%d chars, %d words, verified byte-for-byte)"
          % (path, checks["chars"], checks["words"]))
    return tagline


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Write the Nightshift tagline to entry.txt.")
    parser.add_argument("--audit", action="store_true",
                        help="audit all variants and exit")
    parser.add_argument("--duel", action="store_true",
                        help="duel all variant pairs in both orders and exit")
    parser.add_argument("--list", action="store_true",
                        help="list all candidate taglines and exit")
    args = parser.parse_args(argv)

    if args.duel:
        import itertools
        wins = {v: 0 for v in VARIANTS}
        for a, b in itertools.permutations(VARIANTS, 2):
            winner, reason = pairwise_duel(a, b)
            label = "A" if winner == "A" else "B"
            picked = a if winner == "A" else b
            wins[picked] += 1
            print("duel %s vs %s -> %s wins: %s"
                  % (VARIANTS.index(a) + 1, VARIANTS.index(b) + 1,
                     label, reason))
        best = max(wins, key=lambda v: wins[v])
        print("duel champion (%d/6 wins): %s" % (wins[best], best))
        return 0

    if args.list:
        for index, variant in enumerate(VARIANTS, 1):
            print("V%d (%d words, %d chars): %s"
                  % (index, word_count(variant), len(variant), variant))
        return 0

    if args.audit:
        ranked = audit_variants()
        for rank, (variant, checks) in enumerate(ranked, 1):
            print("rank %d score %d/%d (%d words, %d chars, %d bytes): %s"
                  % (rank, checks["score"], 8, checks["words"],
                     checks["chars"], checks["bytes"], variant))
            failed = [k for k, v in checks.items()
                      if isinstance(v, bool) and not v]
            if failed:
                print("  FAILS: %s" % ", ".join(failed))
        best, best_checks = ranked[0]
        hard = ("valid_length", "under_15_words", "names_nightshift",
                "names_x402", "names_onchain", "concrete_claim",
                "honesty_angle")
        missing = [k for k in hard if not best_checks[k]]
        if missing:
            print("CHOSEN TAGLINE FAILS HARD CHECKS: %s" % ", ".join(missing))
            return 1
        print("audit: PASS - chosen tagline meets every hard check")
        return 0

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return 0 if write_entry(os.path.join(out_dir, "entry.txt")) else 1


if __name__ == "__main__":
    sys.exit(main())
