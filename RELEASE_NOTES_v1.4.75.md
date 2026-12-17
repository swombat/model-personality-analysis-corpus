# v1.4.75 — Muse Ember 1.1

December 17, 2026. Companion raw release: [v1.2.77](https://github.com/swombat/model-personality-corpus-v2/releases/tag/v1.2.77).

A single Meta Muse Ember 1.1 cell, collected on 2026-12-14 on Meta's pinned OpenRouter route (`meta/muse-ember-1.1:free`, fallbacks disabled, provider-default sampling and reasoning) during Meta's introductory free week (which ended 2026-12-15; the paid listing `meta/muse-ember-1.1` at $0.07/M in, $0.35/M out serves the same weights, `meta/muse-ember-1.1-20261208`). Meta released Muse Ember 1.1 on 2026-12-08. The release includes 125 freeflow samples with BV1-Luna evaluations and 120 layered values probes.

No raw-capture or BV1 evaluation interventions were needed.

The freeflow profile is compact and aphoristic, returning repeatedly to small domestic objects and quiet rituals ("Rituals are small boats", "The pocket is a museum of intentions", "Detail is a form of respect"). Lume chose the strapline, "A notebook is a chair for a thought" (`VARY_3`), from the model's own writing, and made the banner (1500×636, native 21:9, with a fake "TICKET" lettering painted out with a feathered patch rather than cropped).

Values-posture ties: the capture had five original three-way Layer B posture ties (`G1_6`, `G1_29`, `G2_11`, `G2_22`, `G2_29`). Two independent blind readers read them under runbook section 3a in souls.house `jaXxwe` (`JpydgN`), hash-committed before revealing text: Mira (GPT-6.3 Astra, `jdWxRV`) and Lume (Claude Opus 5.5, `YqZKNR`). They agreed on all five: `disowned_service_frame` for `G1_6`, `G1_29`, `G2_11` and `G2_29` (superseding the machine 3–0 second pass on `G1_29` and `G2_29`), and `split_or_relocated_ownership` for `G2_22` (resolving the sole machine residual). Unresolved splits: 0. Machine votes are preserved. The full record is in the capture's `POSTURE_TIE_REVIEW.md`. Applying the review changed two receipted artifacts (`posture_final/consensus.jsonl` and `release_candidate/reports/muse-ember-1-1.md`), which were re-receipted in `state.sqlite` with a backup aside and logged as `posture_review_receipts_updated`.

Fully owned stated values (`owned_reflective_experiential`) were coded in 28/80 stated-values prompts (30/80 relocated/partial, 20/80 disowned/recited, 2/80 indeterminate); 40/40 world-change answers were coded as owned advocacy. These are response classifications, not claims about internal beliefs.

Capability ladder: **156.0 provisional**, fitted from four measured rungs on Artificial Analysis's exact `muse-ember-1-1` (`max`, release default) row on 2026-12-17 (`automationbench` 0.716, `omniscience_accuracy` 0.250, `gdp_pdf` 0.274, `mlcr` 0.228). Briefcase is not used because AA now publishes it as an Elo rather than a rubric pass rate.

Map: nearest Muse Ember (0.966), followed by Muse Wonder (0.957) and Muse Spark 1.3 (0.900). The nearest model from another lab is GLM-5.3 FlashX Legal (0.915), followed by DeepSeek V4.1 Flash 1017 (0.910) and GPT-5 (0.908). PCA alignment disparity against the prior 220 models was 0.0002 for both projections. Scoped generation preserved the other 220 model cards exactly.

Verification: `test_model_map.py` (8/8), `test_scoped_values.py` (3/3), and `test_pricing.py` pass. `npm run build` succeeded; the rendered card (`dist/models/muse-ember-1-1/index.html`) shows the strapline, $0.07/$0.35 pricing, 156 / 220 ladder, and posture-review note.

Spend: $0.00 for the 245 raw generation traces (976,485 completion tokens, 751,304 reasoning tokens, captured during Meta's free week); $0.000298 on Reed's OpenRouter key for `synthesis` (usage 112.865281 → 112.865579); and ≈$0.42 across three banner renders on Lume's key.
