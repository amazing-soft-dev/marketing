# Report rules

## Observations versus interpretation

- An observation is a value returned by a tool and stored under an `evidence_id`.
- An interpretation explains what an observation may mean. It must cite the `evidence_id` it depends on.
- Revenue, FTD, deposit counts, and internal conversion rates are `not_observable` unless a public source in evidence states them.

## Allowed and forbidden claims

Forbidden:
- "They post a lot, so revenue is high."
- "Reactions are strong, so FTD is high."
- Any number that is not present in stored evidence.

Allowed:
- "Promo posts have higher average views than ordinary posts."
- "Forward-heavy posts are withdrawal proofs and tournament notices."
- "Subscriber count rose, but view rate fell."

## Missing data

If a field is missing, write `null` and the reason. Do not replace missing values with estimates.
