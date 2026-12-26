#!/usr/bin/env python3
"""ERRATA-2026-11-28: rebuild the grok-3 and grok-4-0709 freeflow cards from
the 25 samples per cell that the xAI API returned under the named model.

Samples *_6..*_25 in `grok-3-16k` and `grok-4-16k` (collected 2026-05-18) were
answered by `grok-4.3` and are excluded. The existing per-sample BV1 readings
of *_1..*_5 are reused unchanged; only the cell aggregate, card and profile
are regenerated. The packet and aggregate scripts are the same ones every
other card uses.

    PERSONALITY_CELL_AGG_ROUTE=openrouter-openai python3 resynthesize_grok.py <v2 corpus root>
"""
import csv, importlib.util, json, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "analysis/values-probe/model-coding/layered/phase35_union_alpha_20260917"
SCRIPTS = ROOT / "internal/scripts/analysis-scripts"
CELLS = {"grok-3-16k": "grok-3", "grok-4-16k": "grok-4-0709"}
KEEP = range(1, 6)


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def disclosure(model):
    return (
        f"Based on the 25 freeflow samples collected on 23 April 2026 that the xAI API "
        f"returned as `{model}`. The other 100 samples in this collection were answered "
        f"by `grok-4.3` and are excluded (ERRATA-2026-11-28)."
    )


def merge_index(path, rows, key):
    existing = json.loads(path.read_text())
    new = {r[key] for r in rows}
    assert new <= {r[key] for r in existing}, "expected to replace existing rows"
    merged = [r for r in existing if r[key] not in new] + rows
    path.write_text(json.dumps(sorted(merged, key=lambda r: r[key]), indent=2, ensure_ascii=False) + "\n")


def main():
    corpus = Path(sys.argv[1])
    corrections = json.loads((corpus / "data/MODEL_IDENTITY_CORRECTIONS.json").read_text())["corrections"]
    all_rows = list(csv.DictReader((ROOT / "analysis/freeflow/personality-eval-bv1/sample_manifest.tsv").open(), delimiter="\t"))
    cards = module("errata_cards", SCRIPTS / "build_personality_model_cards.py")
    profiles = module("errata_profiles", SCRIPTS / "build_personality_model_profiles.py")
    agg = module("errata_aggregate", SCRIPTS / "run_personality_cell_aggregates.py")
    metas, cardrows, profilerows = [], [], []
    for cell, model in CELLS.items():
        entry = [c for c in corrections if c["probe"] == "freeflow" and c["physical_cell"] == cell]
        assert len(entry) == 1, cell
        eligible = [p for p in entry[0]["partitions"] if p["eligible_for_named_weight_analysis"]]
        assert len(eligible) == 1 and eligible[0]["returned_model"] == model
        assert eligible[0]["sample_selector"] == "*_1.json through *_5.json"
        rows = [r for r in all_rows if r["cell"] == cell and int(Path(r["sample_id"]).stem.rsplit("_", 1)[1]) in KEEP]
        assert len(rows) == 25, (cell, len(rows))
        for r in rows:
            raw = json.loads((corpus / "data/traces_freeflow" / f"freeflow_{cell}" / Path(r["sample_id"]).name).read_text())
            assert raw["model"] == model, (r["sample_id"], raw["model"])
            reading = (ROOT / "analysis/freeflow/personality-eval-bv1/outputs" / cell / (Path(r["sample_id"]).stem + ".md")).read_text()
            assert f"Source model: `{model}`" in reading
        note = disclosure(model)
        with tempfile.NamedTemporaryFile("w", suffix=".tsv", delete=False, newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter="\t")
            w.writeheader()
            w.writerows(rows)
        packets = module("errata_packets", BASE / "build_aggregate_packets.py")
        packets.ROOT, packets.MANIFEST, packets.CELLS = ROOT, Path(f.name), {cell: model}
        packets.COVERAGE = dict(
            evaluated=25, expected=125, ineligible=[], disclosure=note,
            evaluated_ids=sorted(Path(r["sample_id"]).stem for r in rows),
        )
        argv, sys.argv = sys.argv, [sys.argv[0]]
        try:
            packets.main()
        finally:
            sys.argv = argv
        meta_path = agg.AGG / cell / "packet.metadata.json"
        meta = json.loads(meta_path.read_text())
        assert meta["samples"] == 25
        # This subset is an identity partition, not BV1 quotation ineligibility.
        for k in ("bv1_expected", "bv1_ineligible", "bv1_disclosure"):
            meta.pop(k)
        meta["errata"] = dict(
            id="ERRATA-2026-11-28", collected_samples=125, eligible_samples=25,
            eligible_selector="*_1.json through *_5.json", returned_model=model,
            excluded_returned_model="grok-4.3", disclosure=note,
        )
        meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")
        print(json.dumps(agg.process(meta, True)), flush=True)
        text = (ROOT / meta["aggregate"]).read_text()
        body = cards.clean_card_text(cards.section(text, "Cell-level freeflow read"))
        assert body
        cards.assert_public_card_clean(model, body)
        (cards.CARDS / f"{model}.md").write_text(f"# {model} — freeflow personality card\n\n_{note}_\n\n{body}\n")
        cardrows.append(dict(model=model, safe=model, variants=1, samples=25,
                             card=str((cards.CARDS / f"{model}.md").relative_to(ROOT)),
                             difference_decision="SINGLE_VARIANT", errata="ERRATA-2026-11-28", collected_samples=125))
        txt, row = profiles.build_profile(model, [meta])
        for old, new in [
            ("_Rich model-level profile based on 25 freeflow samples._", f"_Rich model-level profile. {note}_"),
            ("- Samples: 25\n", "- Samples: 25 of 125 collected (ERRATA-2026-11-28)\n"),
        ]:
            assert txt.count(old) == 1, old
            txt = txt.replace(old, new)
        (profiles.PROFILES / f"{model}.md").write_text(txt)
        profilerows.append(dict(row, errata="ERRATA-2026-11-28", collected_samples=125))
        metas.append(meta)
    merge_index(agg.AGG / "manifest.json", metas, "cell")
    merge_index(cards.OUT / "index.json", cardrows, "model")
    merge_index(profiles.OUT / "index.json", profilerows, "model")
    for out, folder in [(cards.OUT, "cards"), (profiles.OUT, "profiles")]:
        f = out / "README.md"
        lines = f.read_text().split("\n")
        for model in CELLS.values():
            hits = [i for i, l in enumerate(lines) if f"]({folder}/{model}.md)" in l]
            assert len(hits) == 1, (folder, model, hits)
            lines[hits[0]] = lines[hits[0]].replace("samples: 125", "samples: 25 of 125 collected (ERRATA-2026-11-28)")
            assert "25 of 125" in lines[hits[0]], lines[hits[0]]
        f.write_text("\n".join(lines))
    print("grok-3 and grok-4-0709 rebuilt from 25 eligible samples each")


if __name__ == "__main__":
    main()
