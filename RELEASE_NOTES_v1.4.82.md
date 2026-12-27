# v1.4.82 — provisional ladder scores for seven models measured only under AA Index v5.1

December 27, 2026. No new models and no new samples. Companion raw release: none.

Seven recent models had no capability score: Claude Opus 5.6, Claude Sonnet 5.6, Gemini Helium, DeepSeek V4.1 Flash 1214, Kimi K3.2 Flash, Mistral 5 Nano and Muse Glimmer 1.5. Artificial Analysis has full rows for all of them, but only under Intelligence Index v5.1. Most v5.1 benchmarks are not rungs of this ladder, and its AutomationBench (v1.5) and GDP.pdf (v1.1) are different versions from the ones the ladder was fitted on (`internal/capability-ladder/provisional-20261221-aa-v5-1/`). That left each model one or two compatible rungs, below the three-rung floor.

This release places them by a link, which is a change of method for these seven pages only. Eight v5.1 benchmarks (AutomationBench-AA v1.5, GDP.pdf v1.1, Terminal-Bench 4.1, FrontierCode 2.0, Terminal-Bench Science, HLE Diamond, CritPt Agentic Hard, FrontierPhysics) are each tied to the 2026-09-29 ladder by a two-parameter logistic curve fitted on already-scored models that AA has also run under v5.1: 39 models in all, 27 to 39 per benchmark, with each model's ability held at what its published entry implies. A target's ability is fitted to its v5.1 results plus its still-compatible rungs (Omniscience accuracy, MLCR), and the 22 rungs are filled in from that ability as usual. The link benchmarks are not rungs and add no points. Every link benchmark is treated as having no chance floor, which is a modelling assumption. No previously published score changes.

| model | score (≈, of 220) | AA row | steeper curves allowed | full-fit anchors only |
|---|---|---|---|---|
| Claude Opus 5.6 | 179.1 | High (median of five) | 174.0 | 183.4 |
| Claude Sonnet 5.6 | 173.3 | High (median of five) | 169.9 | 178.2 |
| Gemini Helium | 169.0 | High | 166.7 | 173.9 |
| DeepSeek V4.1 Flash 1214 | 159.1 | max | 159.8 | 162.5 |
| Kimi K3.2 Flash | 158.2 | max (only row) | 158.8 | 161.6 |
| Mistral 5 Nano | 152.7 | max (only row) | 153.8 | 157.5 |
| Muse Glimmer 1.5 | 149.6 | xhigh (only row) | 151.3 | 152.9 |

How far to trust them. Leaving each of the 39 anchor models out and predicting it this way disagrees with its published score by a mean 4.45 points (largest 13.2), and by more than 4 points for 22 of the 39. Among the 26 scoring 150 or more the mean is 3.95 and the largest 9.4. That is a mean disagreement, not an error bar. 24 of the 39 anchor scores are themselves provisional. Four of the eight curves sit at the steepest slope the fit allows, and the last two columns show what two other defensible choices give. Opus 5.6 is an extrapolation: its estimated ability (169.6) is above that of every anchor (highest 167.4).

The method cannot reliably order models within several points of each other. In particular it does not put Opus 5.6 ahead of Claude Fable 5.2: Fable 5.2's published score is 170.4, but left out and predicted by this same route it comes out at 178.1 (GPT-6.3 Astra: 173.7 against a published 172.0). The site's sort order will nonetheless show Opus 5.6 first.

Effort rows: High for the two Claude models is the median of the five rows AA lists. High for Helium follows Gemini 4 Neon and Hydrogen; we have not verified that High is Google's default for Helium, and AA's default row (xhigh) gives 168.7.

Site: a linked estimate carries an ≈ sign wherever the number appears (model cards, lab and family pages, the model page, the breakdown), and the model page and card tooltips say it is a provisional linked estimate. The methodology page has a new section, "Models measured only on newer benchmarks".

Still unscored: 42 models, none of them a recent release with an AA row. They are 2023–24 open-weight checkpoints, stealth routes, and a few models AA does not list (Mercury 3, Codestral 2508, GPT-5.3, Qwen3.7 Flash, Qwen3.8 Omni Flash, MiMo-V2.6-Flash-MOPD, GLM-5.3 FlashX Legal, Ternary Bonsai).

Review: Mira and Reed, 27 Dec. Mira reproduced the seven numbers from the saved cells and asked for the extrapolation flag, the sensitivity figures, "26 to 36 per benchmark" in place of "36", "mean disagreement" in place of an error bar, and for the targets to be kept out of the anchor set on any refresh. Reed found three single-row anchors the first script dropped (39 anchors, not 36), checked the chance-floor assumption for HLE Diamond (at most 0.1 either way), and asked for the status to be visible beside the number.

Script, the AA rows it used and the back-test are in `internal/capability-ladder/provisional-20261227-v5-1-link/`.

Verification: pricing and phase-19 card tests pass. The site build produced 688 pages.
