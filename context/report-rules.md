# Report rules

## Observations versus interpretation

- An observation is a value returned by a tool and stored under an `evidence_id`.
- An interpretation explains what an observation may mean. It must cite the `evidence_id` it depends on.
- Revenue, FTD, deposit counts, and internal conversion rates are `not_observable` unless a public source in evidence states them.
- X observations come from agent-saved `x_<handle>` evidence. If a count was not visible, it stays null with a reason.
- Mini App users per day stay `not_public` unless a collected public page states that number. Channel subscribers, post views, and website traffic are not Mini App users per day.

## Allowed and forbidden claims

Forbidden:
- "They post a lot, so revenue is high."
- "Reactions are strong, so FTD is high."
- Any number that is not present in stored evidence.
- Filling X views, followers, or engagement from search snippets.
- Copying Telegram channel subscribers into Mini App user fields.

Allowed:
- "Promo posts have higher average views than ordinary posts."
- "Forward-heavy posts are withdrawal proofs and tournament notices."
- "Subscriber count rose, but view rate fell."
- "Mini App users per day are not_public because the collected bot page does not state that number."

## Missing data

If a field is missing, write `null` and the reason. Do not replace missing values with estimates.

## Result

Result summarizes earlier sections from cited evidence. It is not a campaign plan. Growth is claimed only from two snapshots or a stored post window. The growth verdict is one of: measured growth, movement without measured growth, or no visible movement.
