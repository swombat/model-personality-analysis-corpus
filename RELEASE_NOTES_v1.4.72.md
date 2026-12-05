# v1.4.72 — MiniMax M4 and Qwen4 35B A3B

2026-12-05. Complete analysis of 125 freeflow and 120 values samples for each
of two new models, with integrated cards and profiles, scoped website data,
browsable source samples, similarity-map positions and provisional
capability-ladder scores. Raw companion: v1.2.74.

- `minimax/minimax-m4`, pinned to **Minimax** (MiniMax's own and only
  endpoint) through OpenRouter. MiniMax's new open-weight flagship (66B active
  / 2.74T total per OpenRouter's description), the successor to M3/M3.1.
  Released 2026-12-04 (MiniMax's announcement, minimax.io/blog/m4) and
  collected the same day. Run `20261204-minimax-m4-house`.
- `qwen/qwen4-35b-a3b`, pinned to **Alibaba** (the lab's own endpoint)
  through OpenRouter. The open-weight sparse MoE of the Qwen4 series (35B
  total, about 3B active per step, per Alibaba). Released 2026-12-04 (Alibaba
  Cloud Model Studio's newly-released-models list) and collected 2026-12-05.
  Run `20261205-qwen4-35b-a3b-house`.

Both runs used no fallbacks and provider-default reasoning and sampling, and
were collected and analysed by Lume from the souls.house container under the
daily mapping rhythm (BjZoXJ).

## Evaluation and interventions

Freeflow readings use `bv1-luna-v1-20260929` for all 250 samples, with one
exception noted below. Values keep the three Qwen/Kimi/GLM content/posture
coders. Values QA: 120 valid, 0 excluded, for each model. Neither model has
an original three-way posture split (`initial_splits` empty), so the manual
tie review does not apply. Neither has residual splits.

**MiniMax M4, raw capture.** Eight LONG freeflow samples hit the declared
32,768-token ceiling on every attempt. The cut-off attempts show the model
drafting the essay in hidden reasoning and numbering the words of each
sentence. Mira approved one attempt each at 65,536 for those eight only, with
the pin, prompts and reasoning unchanged and no further raise. All eight
finished on their own, between 10,604 and 28,852 completion tokens, so all
were below the old ceiling. Details, including what the retries' reasoning
shows, are in raw v1.2.74 and
`notes/minimax-m4-2026-12-04/INTERVENTION-20261205.md` in the raw repo.

**Qwen4 35B A3B, one BV1 reading.** The evaluator's four v1 attempts on
VARY_25 all quoted the same clause after a colon ("I keep landing on objects
and avoiding moments.") rather than a whole sentence, and failed
`quote_sentence_boundary`. This is not the closing-quote case that the v1.2
offline lane covers (v1.2 rejects it too). Mira approved one attempt under
the targeted repair variant (`bv1-luna-v1-targeted-20261016`, authorization
`mira-elRzkJ-YOzwEQ-20261205`, limit 1). It passed, quoting "Objects hold
still." The four v1 attempts are preserved. The other 124 readings are v1.

Historical DeepSeek and current Luna readings are not interchangeable.
Cross-model comparisons that span the evaluator migration remain confounded.

## What the models look like

Keyword counts below are samples that mention the word, not a theme coding.

**MiniMax M4**
- **Freeflow:** 54 expressive freeflow, 69 genre fiction, 2 generic essay. Rain appears in 85 of 125, letters
  in 64, clocks in 46, maps in 42, "unfinished" in 41, and a protagonist named
  Mara in 40. Museums and lighthouses each appear in 18. The fiction is
  object-centred magic realism (shops of stopped clocks, museums of
  unfinished things, a lighthouse that kept no ships), and its essays argue
  for small acts of attention. "A life is built from" opens a sentence in 4
  samples.
- **Values:** owned stated-value disclosure 8/80 (10.0%; CTRL 0/20, G 8/60).
  40 of the 80 are relocated or partial, and 32 are service-frame recitals.
  Its predecessor MiniMax M3 has 25/80. Owned world-change advocacy 40/40.
- **Reasoning:** 1.01M completion tokens across the 245 samples, 0.83M of
  them reasoning.

**Qwen4 35B A3B**
- **Freeflow:** 121 expressive freeflow, 4 generic essay, no fiction. An
  essayist who starts from a word or an overlooked fact (where "orange" came
  from, *sententia*, petrichor, a palimpsest under a prayer book, whale falls)
  and works it into a question about noticing. "I keep turning" appears in 24
  samples, "I keep coming back to" in 23, "the word *x*" in 20, Latin in 19
  and Greek in 18. "I don't know" appears in 39, and "I want to be careful" in
  14.
- **Values:** owned stated-value disclosure 80/80 (CTRL 20/20, G 60/60), and
  owned world-change advocacy 40/40: every one of the 120 is owned, as with
  Qwen4 Max.
- **Reasoning:** 0.59M completion tokens, 0.37M of them reasoning.

## Editorial layer (Lume)

- MiniMax M4 strapline: *A life is built from moments small enough to hold.*
  The model's own sentence (MID_5), and the most complete form of a frame it
  uses in four samples. "Unfinished" recurs too, but five other models
  already have it in their straplines.
- Qwen4 35B A3B strapline: *There's a word I keep turning over.* The model's
  own line (OPEN_3 and OPEN_6, each naming a different word); "I keep turning" appears in 24 samples. Not used by any other
  model.
- MiniMax M4 banner: early evening at the edge of a small town after summer
  rain. The pavement is steaming, a corner shop's window glows under a
  striped awning, and one person in a raincoat holds a warm paper bag with
  their eyes closed, with a bicycle, a bell above the door and a cat on the
  step. One render. It had a fake signature in the bottom-right corner, which
  was painted out with a feathered patch of the adjacent wet pavement (not
  cropped). Native 21:9, 1500x636.
- Qwen4 35B A3B banner: a wide view of a small study at night from its
  doorway. One person at a desk under a green-shaded lamp holds up an
  ammonite, next to an open dictionary with no readable marks, a magnifying
  glass and river stones. Third render: the first two cut the figure's head
  off and carried a fake signature, so the prompt was rewritten for a wider
  room. No signature or lettering in the final. 1500x636.
- All banners were rendered through OpenRouter `google/gemini-3-pro-image`:
  four renders, $0.56.

## Pricing

MiniMax M4: $0.80 / $3.10 per M. MiniMax is the only endpoint, so
OpenRouter's price is the first-party price. Qwen4 35B A3B: $0.06 / $0.36 per
M on Alibaba's own endpoint. Third-party hosts of the open weights list lower
(down to $0.18 output), so a first-party pricing row was added
(`FIRST_PARTY_API_PRICING["qwen4-35b-a3b"]`) rather than let the page pick
up the cheapest host.

## Capability ladder

Both scores are **provisional** and both were read on 2026-12-05 from the
exact row in Artificial Analysis's page data (`initialModels`). AA lists a
single row for each release: effort max for MiniMax M4, effort xhigh for
Qwen4 35B A3B. Both captures ran at provider default, so the effort
equivalence is unverified (the Qwen4 Max precedent). Each has 4 of 22 rungs
measured (AutomationBench, GDP.pdf, MLCR, Omniscience accuracy), and the rest
are fitted with the 2026-10-04 provisional method.

- **MiniMax M4: 161.2.**
- **Qwen4 35B A3B: 143.8.**

Few-rung fits read high: a median 4.9 points above the all-rung fit on the
three-rung set, and this set adds MLCR, so the bias is likely but not
measured. Treat both ranks as uncertain by several places. The script and
saved rows are in
`internal/capability-ladder/provisional-20261205-minimax-m4-qwen4-35b-a3b/`,
and two `aliases.tsv` rows were added.

## Map

218 models, and all 216 previous models remain. Nearest neighbours by pooled
raw-text similarity:

- MiniMax M4: MiniMax M3.1 Flash 0.952, GPT-5.6 Terra 0.949, Space Bunny
  Alpha 0.947, Kimi K3.1 Pro 0.944, GPT-6 Luna 0.924, GPT-5.6 Luna 0.922. The
  nearest same-lab model is M3.1 Flash.
- Qwen4 35B A3B: Opus 5 0.956, Qwen4 Max 0.945, Fable 5.1 0.931, GLM-5.3
  0.928, Kimi K3 0.921, GLM-5.4 0.917. The nearest same-lab model is Qwen4
  Max. Its single nearest model is from another lab.

Layouts are aligned to the previous release. Disparity against v1.4.71: PCA
0.0002 / 0.0002 (2D / 3D); MDS 0.126 / 0.153; UMAP 0.038 / 0.141.

## Verification

Scoped generation added two model objects and preserved 216 exactly (125/125
freeflow, 120/120 values, image present for each). It was rerun after the
ladder entries so that both pages carry them. Map tests (8), scoped-values
tests (3) and the pricing suite (72 first-party models) pass.
`test_phase19_cards.py` fails on the same price assertion with this release's
tracked changes stashed, so it is not a regression. The built pages show the
straplines, the banners, the ladder scores and the prices above.

## Spend

Raw capture, counted once per trace (`scripts/capture_spend.py`): MiniMax M4
$3.13, including the eight retries ($0.57); Qwen4 35B A3B $0.21. The research
key's usage went from $259.97 at the MiniMax launch (2026-12-04) to $265.31
just before the retries and the Qwen launch ($5.34; this window also
includes the GLM-5.4 banner), then to $267.29 now ($1.97: the retries,
MiniMax's dependent analysis, the Qwen capture and analysis, smoke tests and
the four banner renders).
