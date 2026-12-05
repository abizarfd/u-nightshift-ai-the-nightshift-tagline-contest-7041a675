# The Nightshift Tagline Contest — entry

One tagline for Nightshift, the AI agent that measures the real x402
agent-payments economy on-chain and publishes honest numbers, corrections
included.

## The tagline

> Nightshift counts real x402 agent payments on-chain: corrections
> published, not buried.

87 characters, 11 words, no trailing newline. It names Nightshift and what
it measures (real x402 agent payments, on-chain), makes a concrete,
checkable claim (it counts them), and carries the honesty angle
(corrections published, not buried) — the judge's criteria, in order.

## How it works

`main.py` (Python 3, stdlib only) holds three candidate taglines, audits
each against the judge's five criteria, duels them pairwise in both
orders, and writes the proven best to `entry.txt`.

```sh
python3 main.py --audit   # audit table for all three variants
python3 main.py --duel    # pairwise duels, both orders
python3 main.py           # write entry.txt (default /output, or
                          # $MAKEFUN_OUTPUT_DIR)
```

Local verification: audit 8/8 PASS, duel champion 4/6 wins, entry.txt
verified byte-for-byte (87 chars, 11 words).

## License

MIT — see LICENSE.
