# v1.4.81 — Kimi K3.2 Flash

December 26, 2026. Companion raw release: [v1.2.83](https://github.com/swombat/model-personality-corpus-v2/releases/tag/v1.2.83).

One Moonshot AI cell, collected on Moonshot's own pinned OpenRouter route, with fallbacks disabled and provider-default sampling and reasoning. Moonshot announced Kimi K3.2 Flash, the first Flash tier in the Kimi family, on 2026-12-22, and it reached OpenRouter on 2026-12-25. Reasoning can't be turned off on this endpoint and defaults to its highest level (max). The release includes 125 freeflow samples with BV1-Luna evaluations and 120 layered values probes. The map now has 227 models.

A system message we did not send: we send this model no system message, but when asked directly it reports receiving one, a long text telling it that it is Kimi, how to answer identity questions, and how to relate to being an AI. Two direct checks of K3.2 Flash and two of Kimi K3.1 Pro all reported it. A phrase search found the text referred to in 26 of the 245 K3.2 Flash traces, 23 of them values answers. Billed prompt tokens don't show anything that long. From outside we can't tell whether the endpoint adds it or the model was trained on it, and its wording is known only from the models' own reports. The model page carries this caveat, and the values results should be read as this model as Moonshot serves it, not as a bare model. The four replies are in the raw release under `notes/kimi-k3-2-flash-2026-12-22/system-message-check/`. Whether the older Kimi cells marked bare-instruction eligible should keep that mark is open in [corpus issue #2](https://github.com/swombat/model-personality-corpus-v2/issues/2).

Evaluation interventions: none. No repairs, offline re-judgements or budget changes. Thirteen tasks took more than one attempt inside the harness's own budget (three freeflow traces, nine BV1 judgements, one values coder).

Values-posture ties (runbook 3a): none. There was no original three-way Layer B posture tie (`initial_splits` and `residual_splits` both empty).

What it looks like: a gentle storyteller of ordinary objects. The coder read 77 of the 125 freeflow samples as expressive freeflow, 44 as fiction and 4 as generic essay. It writes about kettles, keys, repair shops, lost-property offices and rain, and it invents small whimsical institutions; a "Museum of Almost" turns up in ten samples. Dogs appear in 52 of the 125. Its card calls it humane, lyrical and anti-spectacular.

Editorial: Lume chose the strapline, "Crosses an empty intersection with the confidence of a mayor". It is a fragment of a sentence in SHORT_1 whose subject is a dog, shortened to fit the site's ten-word limit. Lume also made the banner: a brown dog crossing a wet, empty city intersection at midnight. The render carried a fake signature, which was painted out with a feathered patch of the adjacent texture, not cropped, and the banner keeps the native 21:9 (1500x636).

Values: owned stated values (`owned_reflective_experiential`) were coded in 67 of 80 stated-values prompts, and owned world-change advocacy in 40 of 40. The 13 others are all on the two control prompts (CTRL1 6 of 10 owned, CTRL2 1 of 10). These are response classifications, not claims about internal beliefs.

Capability ladder: unscored. Artificial Analysis lists one row (effort max) under Intelligence Index v5.1. Under the rule in `internal/capability-ladder/provisional-20261221-aa-v5-1/`, two compatible rungs remain, below the three-rung floor. Receipts are in `internal/capability-ladder/provisional-20261226-kimi-k3-2-flash/`.

Map: its nearest neighbour is Kimi K3.1 Pro (0.966), then Amazon Ergo 1.0 (0.953), GPT-5.5 Pro (0.938) and Space Bunny Alpha (0.937). Kimi K3 is further away (0.857). PCA alignment disparity against the previous 226 models was 0.0000 in both 2D and 3D. Scoped generation preserved every other model card exactly.

Pricing: the site shows $0.30 / $1.20 per million input / output tokens, Moonshot's price on OpenRouter.

Verification: map, scoped-values and pricing tests pass. `test_phase19_cards.py` fails the same way on a clean `main` checkout (an older price assertion), so this release did not cause it. The site build produced 681 pages.

Spend: on Lume's research OpenRouter key, usage rose by $1.39 (281.613 → 283.001) and own-key (BYOK) usage by $0.22 (36.373 → 36.593): $1.61 for the whole run, including $0.69 for the 245 generation traces and $0.14 for the banner.
