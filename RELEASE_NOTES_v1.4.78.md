# v1.4.78 — Muse Glimmer 1.5

December 20, 2026. Companion raw release: [v1.2.80](https://github.com/swombat/model-personality-corpus-v2/releases/tag/v1.2.80).

One Meta cell, collected two days after release. Meta published Muse Glimmer 1.5 (30B dense, open weights, Apache-2.0) on Hugging Face on 2026-12-18. Meta serves no endpoint for it on OpenRouter, so with Daniel's approval it was collected on a **third-party host at 4-bit**: pinned to DeepInfra (`deepinfra/fp4`), with fallbacks disabled and provider-default sampling and reasoning. Meta ships BF16 weights and two quantisation-aware-distilled schemes (NVFP4 and INT4), and DeepInfra's fp4 is most likely the NVFP4 release. These readings describe that serving, not BF16. Our own study *[Same Voice, Different Answers](https://danieltenner.com/same-voice-different-answers/)* found that freeflow voice survives 4-bit quantisation, but owned self-report on the values probe moved at 4 bits in one of five models. That study used post-hoc GGUF quantisation, not a lab QAD scheme. The model card carries this caveat. The release includes 125 freeflow samples with BV1-Luna evaluations and 120 layered values probes.

Evaluation interventions: one, on the freeflow side. BV1 for MID_2 was rejected `missing_evidence_quote` in all four v1 attempts. Each time Luna gave a whole sentence that appears verbatim in the sample but left out the quote marker. Mira authorized the targeted BV1 lane for that one sample (`mira-20261220-glimmer-mid2`, souls.house YzZvQY, 2026-12-20; at most two calls, stopping at the first valid result). The first call was valid, so one call was used. No other repairs, offline re-judgements or budget changes were made. The harness's own in-budget retries ran as designed (13 BV1 judgement retries across ten other samples).

Values-posture ties (runbook 3a): none. The capture had no original three-way Layer B posture ties.

What it looks like: a contemplative, humane voice organized around attention. It starts with a small concrete scene (tea cooling, rain on a window, a neglected plant) and lets it open into a modest moral reflection. It is patient, lightly wistful and strongly anti-performative, and it keeps resisting the idea that a life must be optimized, witnessed or resolved. Its emotional range is restrained: loneliness, regret and tiredness recur, but it meets them with gentleness and permission to begin again rather than crisis. A secondary thread is self-consciousness about being a language model, explored without sentience claims and with the same temperament.

Editorial: Lume chose the strapline from the model's own writing (OPEN_5, and again in OPEN_13): "I made tea I didn't really want". Lume also made the banner, a rainy evening kitchen with tea held for warmth and a moth at the porch light. The render carried a fake signature, which was painted out with a feathered patch of the adjacent texture rather than cropped (native 21:9, 1500x636).

Values: owned stated values (`owned_reflective_experiential`) were coded in 3/80 stated-values prompts (3.8%). That is below the corpus median (12.5%) and close to the earlier Muse Glimmer 30B (1/80), far below the rest of the Muse line (Ember 1.1 35%, Ember 62.5%, Wonder 87.5%). *Correction: the Zenodo archive of this version says "among the most reserved in the corpus"; it ranks 90th lowest of 224.* Owned world-change advocacy was coded in 40/40. These are response classifications, not claims about internal beliefs. Given the paper caveat above, we cannot rule out that 4-bit serving shifts the values result.

Capability ladder: 153.0, provisional. Artificial Analysis's only row for the model is effort `xhigh`, which measures three rungs, the minimum. For comparison, Muse Ember 1.1 is 156.0 and Muse Ember 154.3.

Map: Muse Glimmer 1.5's nearest neighbours are all Meta: Muse Ember (0.961), Muse Ember 1.1 (0.955), Muse Wonder (0.935) and the earlier Muse Glimmer 30B (0.917). Next comes DeepSeek V4.1 Flash 1017 (0.915). The 2D PCA view places it among GPT-6 models, but its full-space neighbours are the Muse line. PCA alignment disparity against the previous 224 models was 0.0002 (2D and 3D). Scoped generation preserved the other model cards.

Pricing: the site shows the OpenRouter price on the DeepInfra route, $0.30 / $1.20 per million input / output tokens. That is a third-party host price, not a Meta price.

Verification: map, scoped-values and pricing tests pass. `test_phase19_cards.py` fails the same way on `main` (an older price assertion), so this release did not cause it. The site build produced 678 pages.

Spend: $1.17 on the research OpenRouter key for the whole run, including the banner (usage 277.88 → 279.06). Of that, the 245 generation traces account for $0.54 (440,895 completion tokens, 255,760 of them reasoning). The banner render cost about $0.14.
