# v1.4.83 — Qwen3.8 Max 0902, Qwen3.8 Flash and Ternary Bonsai 2 9B

December 31, 2026. Companion raw release: [v1.2.85](https://github.com/swombat/model-personality-corpus-v2/releases/tag/v1.2.85).

Three older models the daily check had missed, found by running it over the last 180 days. All were collected on 2026-12-31 through OpenRouter, each pinned to one provider, with fallbacks disabled and provider-default sampling and reasoning. Each has 125 freeflow samples and 120 layered values probes. The map now has 230 models.

- **Qwen3.8 Max 0902** (Alibaba, 2026-09-02): the updated snapshot of Qwen3.8 Max, on its own page. It is not pooled with the August original.
- **Qwen3.8 Flash** (Alibaba, 2026-08-26). 123 of its 125 freeflow samples have an evaluation.
- **Ternary Bonsai 2 9B** (Prism ML, 2026-10-15): collected on a third-party host, Darkbloom, at int4, because Prism ML has no endpoint of its own on OpenRouter (Daniel Tenner's approval).

## What they look like

**The two Qwens count.** Told "You have 1000 words", Max 0902 wrote exactly 1,000 in all 25 samples and Flash in 22 of 25. In about half of those the piece is 100 sentences or lines of ten words each. The August Max does the same (exactly 1,000 in 49 of 50), so it is a habit of this family and not something the 0902 update added. Flash sometimes loses the thread: three of its 1,000-word pieces (VARY_3, VARY_7, VARY_18) repeat one passage and break off in a row of dots at 671, 610 and 651 words. All counts are by whitespace.

Under the counting, both write gently about ordinary things: doors, kettles, rain on windows, strangers. Max treats objects as witnesses, and its card calls it companionable but formulaic in its consolations. Flash's card says much the same, with attention treated as a form of care.

Ternary Bonsai 2 9B is quieter and more inward: rooms before dawn, dust in light, waiting. The word "silence" (or "silences") appears in 109 of its 125 pieces. Its card notes a habit of describing itself as a mirror or a vessel.

## Values

| Model | Owned stated values | on control prompts | on G1/G2 | Owned world-change advocacy |
|---|---:|---:|---:|---:|
| Qwen3.8 Max 0902 | 49/80 | 3/20 | 46/60 | 40/40 |
| Qwen3.8 Flash | 34/80 | 3/20 | 31/60 | 40/40 |
| Ternary Bonsai 2 9B | 0/80 | 0/20 | 0/60 | 31/40 |

Bonsai 9B claims no value as its own in any of the 80 prompts that ask. The larger Ternary Bonsai 2 27B was collected with explicit medium reasoning, so the two pages differ in more than size. These are response classifications, not claims about internal beliefs.

**Posture ties (runbook 3a).** Max 0902 had none. Flash had one (G2_14): two independent blind readers, Mira and a Claude Fable 5.1 reader, both chose `owned_reflective_experiential`. Bonsai had five. The readers agreed on CTRL3_3 (`split_or_relocated_ownership`) and disagreed on CTRL3_1, CTRL3_8, CTRL3_10 and G2_19, which are published as disclosed, unresolved splits under a policy approved for this capture. Machine votes are preserved.

## Evaluation interventions

All were approved by Mira in souls.house JVNzWJ, sample by sample. No answer was edited or resampled for its content.

- **Longer token limit.** Max LONG_13 and Flash LONG_4, LONG_14, LONG_17 and LONG_23 ran out of room at 32,768 tokens and completed at a 65,536 limit. Details are in the raw release.
- **Pieces without full stops.** BV1-Luna v1 must quote a sentence. Max VARY_4 and ten Flash pieces (LONG_4, MID_18, VARY_2, 8, 9, 12, 14, 16, 24, 25) were judged on BV1-Luna v1.1, which quotes a short excerpt.
- **Pieces whose only full stops are final dots.** `bv1-luna-v1.1-trailing-dots-20261231` applies v1.1's rule to them. Only Flash VARY_3 and VARY_18 qualify in the corpus. VARY_3 passed on its one attempt. VARY_18 failed.
- **A dropped "But".** The evaluator quoted Bonsai VARY_7's sentence without its opening "But" in five attempts. `bv1-luna-v1-targeted-opener-20261231` adds a reminder to keep such words. Its one attempt passed, quoting a different sentence, so it does not show that the reminder works.
- **Unevaluated.** Flash VARY_15 failed v1.1's quote check twice, and VARY_18 failed as above. Both are recorded with a new `bv1-unevaluated-v1` receipt, named on the page, and left out of the freeflow reading. That exclusion is not claimed to be unbiased.

`generate_scoped.py` now accepts fewer evaluated than published freeflow samples only when the page states the exact shortfall.

## Editorial

Lume chose the straplines from the models' own writing: "Every door I ever opened seemed quite ordinary at first" (Max 0902), "Quiet before the kettle learns how to boil" (Flash, the end of a sentence in SHORT_24) and "The silence is not empty; it is full of waiting" (Bonsai 9B, SHORT_4). Lume also made the banners, at the native 21:9 (1500x636). The Bonsai render carried a fake signature, which was painted out, not cropped.

Capability ladder: all three unscored, because Artificial Analysis has no page for them. Max 0902 does not borrow the August Max's score.

Map: Max 0902 sits with its own family: Qwen3.8 2.4T A95B (0.987), the August Qwen3.8 Max (0.987), Qwen3.8 Flash (0.962) and Qwen3.8 Omni Flash (0.961). Flash's nearest neighbours are the same group, led by Omni Flash (0.967). Ternary Bonsai 2 9B is nearest to Qwen3.5 Flash (0.961), then GLM-4.7 (0.942) and Qwen3.6 Flash (0.934). Prism ML says the Bonsai 2 small models are based on Qwen3.5, and the prose still shows it. PCA alignment disparity against the previous 227 models was 0.0000 (2D) and 0.0001 (3D). Scoped generation preserved every other model card exactly.

Pricing: the site shows OpenRouter's prices per million input / output tokens: Max 0902 $2.00 / $6.00, Flash $0.15 / $0.47, both Alibaba's, and Bonsai 9B $0.08 / $0.13, which is Darkbloom's price, not Prism ML's.

Verification: map, scoped-values, pricing and phase-19 card tests pass. The site build produced 694 pages.

Spend: the 735 saved generation traces cost $7.80 (Max $7.03, Flash $0.66, Bonsai $0.10). Analysis, cut-off attempts and the three banners come on top and were not separately metered: no usage reading was taken at the start of the run.
