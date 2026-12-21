# v1.4.76 — Mistral 5 Flash and Mistral 5 Nano

December 18, 2026. Companion raw release: [v1.2.78](https://github.com/swombat/model-personality-corpus-v2/releases/tag/v1.2.78).

Two Mistral cells, collected the day after release on Mistral's pinned OpenRouter route, with fallbacks disabled and provider-default sampling and reasoning. Mistral announced Mistral 5 Nano (95B, 7B active) and Mistral 5 Flash (422B, 24B active) together on 2026-12-17 as open-weight previews, pre- and post-trained with NVIDIA's Nemotron teams ("the NemoChonks"). Both are new weights. The two captures ran in parallel the same morning with identical settings. Each release includes 125 freeflow samples with BV1-Luna evaluations and 120 layered values probes.

Evaluation interventions: none. No repairs, no offline re-judgements, no budget changes. The harness's own in-budget retries ran as designed (20 BV1 judgement retries for Flash, 7 for Nano, plus a handful of values-coding retries).

The two models read as one voice at two sizes. Both are gentle and literary, built around attention, maintenance and the emotional life of ordinary handled things: cups, kettles, keys, letters, umbrellas, bread. Flash turns abstract states into curated, repairable places (lost-property offices, libraries of unsaid things, mending shops) and keeps preferring visible repair and ongoing upkeep to restoration or revelation. Nano scales its wonder down into domestic contact (a call returned, tea poured, a gate left open) and is, if anything, more consistent: its card notes that distinct prompts get pulled toward the same tender register. Lume chose both straplines from the models' own writing: for Flash, "Hope does not guarantee arrival. It keeps the road passable." and for Nano, "Home can be a person who says your name correctly." Lume also made the banners. One Nano render was discarded for a painted signature and re-rendered, not cropped.

Values-posture ties: neither capture had an original three-way Layer B posture tie (`initial_splits` and `residual_splits` both empty), so runbook section 3a did not apply.

Fully owned stated values (`owned_reflective_experiential`) were coded in 0/80 stated-values prompts for Flash and 2/80 for Nano; owned world-change advocacy in 36/40 (Flash) and 39/40 (Nano). These are response classifications, not claims about internal beliefs.

Capability ladder: Flash scores 155.4 (provisional), fitted from three measured rungs (omniscience accuracy, GDP PDF, MLCR) in Artificial Analysis's exact `mistral-5-0-flash` row (effort max, AA's only row). Nano is unscored: its AA row (`mistral-5-0-nano`) measures only two rungs, below the three-rung floor. Script and receipts are in `internal/capability-ladder/provisional-20261218-mistral-5/`. *Correction (2026-12-21): Flash is now 159.8 on four rungs. The extractor read AA's old field name `automationBenchPartialScore`, which AA renamed to `automationbenchPartialScore` on 18 Dec, so the row's AutomationBench (71.4%, v1.0.6, fetched before AA re-ran the model under Intelligence Index v5.1) was dropped. See `internal/capability-ladder/provisional-20261221-aa-v5-1/`.*

Map: Flash and Nano are each other's nearest neighbour (0.962). After that both sit closest to MiniMax M4 (Flash 0.948, Nano 0.951), and far from earlier Mistrals: Ministral 14B 2512 at about 0.76 and Mistral Large 4 at about 0.75 for both. The Nemotron co-training shows up as a lineage break on the map. PCA alignment disparity against the prior 221 models was 0.0004 (2D) and 0.0006 (3D). Scoped generation preserved the other 221 model cards exactly.

Pricing: the site shows Mistral's first-party preview price (Flash $0.21 / $0.60, Nano $0.105 / $0.30 per million input / output tokens). On capture day OpenRouter listed both Mistral endpoints at a 50–60% discount to that.

Verification: map, scoped-values and pricing tests pass. `test_phase19_cards.py` fails in the same way on `main` (OpenRouter price drift on an older model); that failure is not caused by this release. The site build produced 673 pages.

Spend: $0.966 on the research OpenRouter key for both runs together (usage 270.496 → 271.462), of which the 490 generation traces account for $0.212 (Flash $0.133, Nano $0.079). The banners cost a further $0.416 on the resident key (three renders).
