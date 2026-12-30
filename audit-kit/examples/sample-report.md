# Audit of Example Incubator

Run 2026-12-30 17:15 UTC. Score **50/100** over the checks that could be verified (100% coverage).

Passive public checks. Not a penetration test and not legal advice.

## For webmaster

| Status | Severity | Finding | What to do | Evidence |
|---|---|---|---|---|
| WARN | medium | 1 of 3 entries have no website | Ask companies to confirm their website. |  |
| WARN | low | 1 of 3 entries have no country | Ask companies to confirm their country. |  |
| PASS | medium | 0 listed sites failed 2 runs in a row |  |  |
| PASS | low | 0 of 3 entries have no status |  |  |
| PASS | low | 0 duplicated names |  |  |
| PASS | info | Website checks: no-website 1, ok 2 |  | Blocks, rate limits and timeouts are never counted as failures. |

## For finance

| Status | Severity | Finding | What to do | Evidence |
|---|---|---|---|---|
| FAIL | high | Ledger supports €4,650,000 of the €10,000,000 claimed | Complete the ledger or restate the public claim. |  |
| WARN | high | €150,000 (3%) cannot be placed before or after joining | Record round_date and joined_date for every round. |  |
| WARN | high | €150,000 (3%) has no source link | Attach a public or signed source to every round. |  |
| WARN | medium | €4,000,000 (86%) was raised before the company joined | Report it separately. Do not present it as programme impact. |  |
| PASS | info | €0.7 raised after joining per €1 of public support |  | Timing is not causation. Without a comparison group this is not the programme's effect. |
