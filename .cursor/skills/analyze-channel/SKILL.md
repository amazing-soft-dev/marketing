---
name: analyze-channel
description: Computes channel metrics, extracts offers, and classifies top competitor posts from stored evidence. Use when Research-Lead or the user asks to analyze a collected channel or run /analyze-channel.
---

# Analyze channel

1. Call `compute_channel_metrics` with the channel `evidence_id`. For X, use the agent-saved `x_<handle>` evidence. Metrics include cadence, media mix, and top posts when stored timestamps and counts exist.
2. Call `extract_offers` with the same `evidence_id`.
3. Call `get_evidence` for the top posts by views, reactions, forwards, likes, or reposts. For website evidence, use the stored page text, CTAs, and offers. For Telegram bot evidence, use stored public user counts only.
4. For each top post whose `media_type` is `photo`, `video`, `gif`, or `album`, call `collect_post_media` with `asset=thumbnail`. For X, do this only when a stored preview or video URL exists.
5. Classify each top post as promo, proof, gameplay, community, or other, using stored caption plus thumbnail when media evidence exists.
6. If the hook is still unknown, the post is high-signal, and `media_type` is `video`, call `collect_post_media` with `asset=video` and classify from the stored video evidence.
7. If the thumbnail or video is missing, record the tool's failure or missing-field reason. Do not open the live platform page and do not guess.
8. Save classifications with `save_evidence`. Cite the source channel `evidence_id` and any media `evidence_id` used.
9. Review cadence, media mix, airdrop or points mentions, bots, Mini App public counts, partners, and posting pattern from stored evidence. If posts or dates are missing, leave cadence null with a reason. Do not invent cadence for Kick when `posts` is empty.
10. Mini App users per day stay `not_public` unless a collected public page states that number. Do not treat channel subscribers, post views, or website traffic as Mini App users per day.
11. If metrics are missing, record the tool's failure or missing-field reason. Do not estimate.
