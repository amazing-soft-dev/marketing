# /analyze-channel

1. Call `compute_channel_metrics` with the channel `evidence_id`.
2. Call `extract_offers` with the same `evidence_id`.
3. Call `get_evidence` for the top posts by views or reactions. For website evidence, use the stored page text, CTAs, and offers.
4. Classify each top post as promo, proof, gameplay, community, or other.
5. Save classifications with `save_evidence`. Cite the source `evidence_id`.
6. If metrics are missing, record the tool's failure or missing-field reason. Do not estimate.
