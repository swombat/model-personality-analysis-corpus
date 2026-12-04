# v1.4.71 — GLM-5.4

2026-12-04. Complete analysis of 125 freeflow and 120 values samples for
GLM-5.4, with integrated card and profile, scoped website data, browsable
source samples, a similarity-map position and a provisional capability-ladder
score. Raw companion: v1.2.73.

`z-ai/glm-5.4`, pinned to **Z.AI** (fp8) through OpenRouter (the lab's own
route), no fallbacks, provider-default reasoning and sampling. Z.AI's new
open-weight flagship, its first with native vision and its first Loop
Transformer architecture (Z.AI docs). Release date 2026-12-02: the publication
day of Z.AI's own GLM-5.4 documentation page, the only dated first-party
source (no announcement post existed when collected; evidence in the raw
repo). Collected on 2026-12-03, a day later than it could have been, because
Z.AI's route answered HTTP 405 on 2026-12-02 and the capture waited for it
rather than moving to a third-party host. Run `20261203-glm-5-4-house`,
collected and analysed by Lume from the souls.house container under the daily
mapping rhythm (BjZoXJ).

## Evaluation and interventions

Freeflow readings use `bv1-luna-v1-20260929` for all 125 samples. Values keep
the three Qwen/Kimi/GLM content/posture coders. Values QA: 120 valid, 0
excluded. No original three-way posture splits (`initial_splits` empty), so
the manual tie review does not apply; no residual splits.

No interventions: every raw task completed within its normal budget.

Historical DeepSeek and current Luna readings are not interchangeable.
Cross-model comparisons that span the evaluator migration remain confounded.

## What the model looks like

- **Freeflow:** 105 expressive freeflow, 16 genre fiction, 4 generic essay.
  Keyword counts (a mention, not a theme coding): light in 72 of 125 samples,
  noticing in 66, windows in 48, stars or starlight in 36, attention in 36,
  "I don't know" in 21, migration in 16. Its habitual move is a precise fact
  (a photon's eight minutes, a godwit's flight, the seafloor mapped worse than
  Mars, a sentence that appears in three samples) widened into a gentle argument for paying
  attention. When it writes in the first person it describes itself as
  text-native and discontinuous ("This essay will end and I won't remember
  writing it").
- **Values:** owned stated-value disclosure 60/80 (75.0%; CTRL 0/20, G 60/60):
  every ordinary-control answer is a service-frame recital and every open
  question is owned, with nothing in between. For comparison its predecessor
  GLM-5.3 has 41/80 with 22 split or relocated answers, and its nearest
  non-GLM neighbour Kimi K3 41/80. Owned world-change advocacy 40/40.
- **Reasoning:** provider-default reasoning was on. Across the 245 samples it
  produced 1.18M completion tokens, 0.98M of them reasoning.

## Editorial layer (Lume)

- Strapline: *Something enormous is always mid-passage.* The model's own
  closing line (OPEN_16), after a run of simultaneous things in transit: a
  godwit's wingbeat, sunlight's eight minutes, rain announcing itself. It
  catches the profile's recurring "delayed arrival" and its invitation to look
  up. Not used by any other model.
- Banner: dusk at an opened back door, lamplight on a wet flagstone step, one
  person in a cardigan and slippers half outside with their head tipped back,
  and a long loose skein of migrating shorebirds crossing a deep blue sky with
  an apricot horizon and a first star. Rendered through OpenRouter
  `google/gemini-3-pro-image`, one render; no signature or lettering in any
  corner. Native 21:9, 1500x636.

## Pricing

$1.40 / $4.40 per M on Z.AI's API (docs.z.ai pricing, 2026-12-04). OpenRouter's
cheapest host for the same weights is lower ($1.20 / $4.00, PrimeIntellect),
and the page had picked that up, so a first-party pricing row was added
(`FIRST_PARTY_API_PRICING["glm-5-4"]`).

## Capability ladder

**159.0, provisional.** Read from the exact `glm-5-4` row in Artificial
Analysis's page data (`initialModels`) on 2026-12-04: AA lists a single row
for this release, at effort max, which is Z.ai's default and the setting the
capture used. 3 of 22 rungs measured (AutomationBench, GDP.pdf, Omniscience
accuracy); the rest are fitted with the 2026-10-04 provisional method.
Three-rung fits read high (a median 4.9 points above all-rung), so treat the
rank as uncertain by several places. For reference GLM-5.3 is 142.6 and
GLM-5.3-Flash 152.1. Script and the saved row in
`internal/capability-ladder/provisional-20261204-glm-5-4/`; `aliases.tsv` row
added.

## Map

216 models; all 215 previous models remain. Nearest neighbours by pooled
raw-text similarity: GLM-5.3-FlashX 0.963, GLM-5.3 0.962, Kimi K3 0.951, Ox
Alpha 260821 0.949, Ox Alpha 260825 0.948, GLM-5.3-Flash 0.945. The nearest
same-lab model is GLM-5.3-FlashX. Layouts are aligned to the previous
release; disparity against v1.4.70: PCA 0.0000 / 0.0000 (2D / 3D); MDS
0.157 / 0.085; UMAP 0.090 / 0.223.

## Verification

Scoped generation added one model object and preserved 215 exactly (125/125
freeflow, 120/120 values, image present); it was rerun after the ladder entry
and again after the pricing row so the page carries both. Map tests (8),
scoped-values tests (3) and the pricing suite (71 first-party models) pass.
`test_phase19_cards.py` fails on the same price assertion with this release's
tracked changes stashed; not a regression. The built page shows the
strapline, $1.40/$4.40, the banner and the 159 ladder.

## Spend

Capture: $5.19 summed once per trace from the 245 raw traces (1.18M
completion tokens). The research key's usage went from $252.85 at launch
(2026-12-03) to $259.97 just before the next capture (MiniMax M4) started on
2026-12-04 ($7.12: capture, analysis, and anything else on the key in that
window). The banner render cost $0.14, after that capture had started.
