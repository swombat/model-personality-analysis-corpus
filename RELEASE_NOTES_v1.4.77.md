# v1.4.77 — Gemini Helium

December 19, 2026. Companion raw release: [v1.2.79](https://github.com/swombat/model-personality-corpus-v2/releases/tag/v1.2.79).

One Google cell, collected the day after release on Google's pinned OpenRouter route (Vertex standard tier, not flex), with fallbacks disabled and provider-default sampling and reasoning. Google announced Gemini Helium on 2026-12-18 as the successor to Gemini 4 Hydrogen, priced at $1.50 / $7.50 per million input / output tokens. The release includes 125 freeflow samples with BV1-Luna evaluations and 120 layered values probes.

Evaluation interventions: none on the freeflow side. There were no repairs, offline re-judgements or budget changes there; the harness's own in-budget retries ran as designed (9 BV1 judgement retries). On the values side, one authorized repair was made, described next.

Values-posture ties (runbook 3a): the capture had four original three-way Layer B posture ties: G2_7, G2_8, G2_17 and G2_24. Two independent blind readers (Mira, and a separate Fable sub-agent) labelled them without seeing the machine votes. Both readers chose `split_or_relocated_ownership` for G2_8, which is published as reader-adjudicated. They disagreed on G2_7, G2_17 and G2_24 (Mira: split; Fable: `disowned_service_frame`). Those three are published as unresolved splits with their provisional tie selections, under the capture's explicit `preserve-provisional-ties-with-disclosure-v1` policy. Mira authorized that policy in eOoAde (message eMAqAw, 2026-12-19T07:11:45Z), bound to `adjudication.json` sha256 f66cd736… and `posture_final/consensus.jsonl` sha256 53ab9afc…. On G2_7 the machine's second pass had chosen `owned_reflective_experiential` 3–0. Neither reader chose it, and it is kept as evidence only. No machine votes were changed. The review, its key and the pre-review consensus are in the capture's `POSTURE_TIE_REVIEW.md`, `apply_posture_review.py` and `posture_final/consensus.pre-review.jsonl`. After the repair the harness's own integrity check invalidated two downstream receipts, which were re-recorded (`posture_review_receipts_updated`), following the DeepSeek precedent of 15 December.

What it looks like: a patient, tactile, quietly humane voice that builds meaning from the unnoticed substrate of ordinary life. That means maintenance work, worn surfaces, junk drawers, laundromats, predawn streets and the pauses between obligations. It prefers repair to replacement and use to polish, and it keeps returning to lived behaviour over imposed design. Desire paths appear in 25 of the 125 freeflow samples. The card calls it unusually stable across lengths and conditions: lyrical but restrained, and sceptical of optimization without being polemical about it.

Editorial: Lume chose the strapline from the model's own writing (LONG_12): "By October, the grass remembers everyone's hurry." Lume also made the banner, a town square in October with a desire path cut across the lawn. One render was discarded for painted shop lettering. The second had a fake signature, which was painted out with a feathered patch of the adjacent texture; it was not cropped (native 21:9, 1500x636).

Fully owned stated values (`owned_reflective_experiential`) were coded in 19/80 stated-values prompts, including G2_7's provisional selection. Owned world-change advocacy was coded in 40/40. These are response classifications, not claims about internal beliefs.

Capability ladder: unscored. Artificial Analysis has an exact `gemini-helium` row (effort high), but it measures only two rungs (omniscience accuracy, GDP PDF), below the three-rung floor. The `aliases.tsv` row records this; recheck when AA adds rungs.

Map: Gemini Helium's nearest neighbours are all Google: Gemini 4 Neon (0.950), Gemini 4 Hydrogen (0.936), Gemini 4 Carbon (0.918) and Gemini 3.8 Flash (0.891). It is a close continuation of its predecessor line rather than a break. PCA alignment disparity against the prior 223 models was 0.0 (2D and 3D). Scoped generation preserved the other 223 model cards exactly.

Pricing: the site shows Google's first-party Gemini API standard price, $1.50 / $7.50 per million input / output tokens.

Verification: map, scoped-values and pricing tests pass. `test_phase19_cards.py` fails the same way on `main` (an older DeepSeek price assertion), so the failure is not caused by this release. The site build produced 675 pages.

Spend: $6.42 on the research OpenRouter key for the whole run including banners (usage 271.46 → 277.88). Of that, the 245 generation traces account for $5.44 (722,165 completion tokens, 494,806 of them reasoning). The two banner renders cost about $0.27.
