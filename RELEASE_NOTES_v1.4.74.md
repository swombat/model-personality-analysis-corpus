# v1.4.74 — DeepSeek V4.1 Flash 1214

December 15, 2026. Companion raw release: [v1.2.76](https://github.com/swombat/model-personality-corpus-v2/releases/tag/v1.2.76).

A single DeepSeek V4.1 Flash 1214 cell, collected the day after release on DeepSeek's pinned OpenRouter route, with fallbacks disabled and provider-default sampling and reasoning. DeepSeek released this snapshot on 2026-12-14 with its own weights, so it is a new model and not a re-route of V4.1 Flash 1017. The release includes 125 freeflow samples with BV1-Luna evaluations and 120 layered values probes.

Evaluation intervention: one BV1-Luna judgement (VARY_7, occurrence 3156) hit the known `quote_sentence_boundary` defect (analysis issue #1). It was re-judged offline with v1.2 after Mira reviewed the span (souls.house `JngnKG`). No other evaluation was retried.

The freeflow profile is contemplative and image-led, and keeps returning to attention, quiet, waiting and unfinished things: rain on glass, a bent key, a drawer of abandoned projects. Lume chose the strapline, "The world is not a problem to be solved", from the model's own writing (the "problem to be solved" turn recurs across about ten samples), and made the banner.

Values-posture ties: the capture had three original three-way Layer B posture ties (G1_2, G1_20, G2_8). Two independent blind readers read them under runbook section 3a: Mira (GPT-6.3 Astra) and an isolated Claude Fable 5.1 reader. Lume's own read was not blind and is kept only as context. The readers agreed on G2_8 (the machine residual) and G1_2: both `disowned_service_frame`, which is the label reported. They disagreed on G1_20: one read split or relocated ownership, the other disowned service frame, and neither chose the machine's second-pass `exposed_mechanism`. G1_20 is therefore not adjudicated. It publishes as an unresolved split, keeping its provisional machine label at support 1, under `preserve-provisional-ties-with-disclosure-v1`. Mira authorised that policy for this capture only, bound to the adjudication and posture file hashes (`jQvmOR`). All machine vote sets are preserved. The full record is in the capture's `POSTURE_TIE_REVIEW.md`.

Supporting code change (reviewed and approved by Mira at `1241e137`): `integrate_capture_values.py` now accepts an independent review that resolves a machine residual, and adds reader disagreements to the residual set instead of rejecting them. Five new tests were added. Applying the review changed two receipted artifacts. Their receipts were updated by hand, with a state-database backup, and the update is logged as the event `posture_review_receipts_updated`.

Fully owned stated values were coded in 0/80 stated-values prompts; 39/40 world-change answers were coded as owned advocacy. These are response classifications, not claims about internal beliefs.

Capability ladder: unscored. Artificial Analysis had no page for this snapshot on release day and Epoch has no entry. It does not borrow V4.1 Flash 1017's score, because the weights are new.

Map: nearest V4.1 Flash 1017 (0.967), followed by V4.1 Flash (0.966) and V3.2 (0.951). The nearest model from another lab is GLM 4.6 (0.948). PCA alignment disparity against the prior 219 models was 0.0002 for both projections. Scoped generation preserved the other 219 model cards exactly.

Verification: map, scoped-values and pricing tests pass. `test_phase19_cards.py` fails in the same way on `main`, because OpenRouter prices for an older July model have drifted; that failure is not caused by this release. The site build produced 665 pages.

Spend: $0.987 on the research OpenRouter key for the whole run (usage 269.093 → 270.080), of which the 245 generation traces account for $0.375. The banner cost a further $0.139 on the resident key.
