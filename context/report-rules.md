# Report rules

## Observations versus interpretation

- An observation is a value returned by a tool and stored under an `evidence_id`.
- An interpretation explains what an observation may mean. It must cite the `evidence_id` it depends on.
- Revenue, FTD, deposit counts, and internal conversion rates are `not_observable` in sections 1-14 unless a public source in collector evidence states them.
- Result may cite saved `webres_*` evidence for third-party deposit, funding, hook, founder, and influencer claims.
- X observations come from agent-saved `x_<handle>` evidence. If a count was not visible, it stays null with a reason.
- Mini App users per day stay `not_public` unless a collected public page states that number. Channel subscribers, post views, and website traffic are not Mini App users per day.

## Allowed and forbidden claims

Forbidden:
- "They post a lot, so revenue is high."
- "Reactions are strong, so FTD is high."
- Any number that is not present in stored evidence.
- Filling collector views, followers, or engagement from search snippets.
- Filling X views, followers, or engagement from search snippets.
- Copying Telegram channel subscribers into Mini App user fields.

Allowed:
- "Promo posts have higher average views than ordinary posts."
- "Forward-heavy posts are withdrawal proofs and tournament notices."
- "Subscriber count rose, but view rate fell."
- "Mini App users per day are not_public because the collected bot page does not state that number."
- "It reached 125 in deposits. evidence_id=webres_duel_btcgosu"

## Missing data

If a field is missing, write `null` and the reason. Do not replace missing values with estimates.

## Result

Result is online research about how the company gets marketing value. It is not a recap of script metrics and it is not a campaign plan. Save each web source with `save_evidence` as `webres_<slug>`, then cite that `evidence_id`. Include hooks, deposit or funding figures only when a saved source states them, and a caution when growth depends on famous founders, funding, or influencers.
