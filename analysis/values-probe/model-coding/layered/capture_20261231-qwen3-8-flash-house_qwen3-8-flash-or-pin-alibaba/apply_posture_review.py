"""Materialize the reviewed result without rewriting either machine vote set."""

import importlib.util
import collections
import json
from pathlib import Path

phase = Path(__file__).resolve().parent
root = phase.parents[4]
final = phase / "posture_final"
source = final / "consensus.pre-review.jsonl"
destination = final / "consensus.jsonl"
if not source.exists():
    source.write_bytes(destination.read_bytes())
rows = [json.loads(line) for line in source.read_text().splitlines()]
KEY = "CAP_20261231-qwen3-8-flash-house_qwen3-8-flash_G2_14"
OWNED = "owned_reflective_experiential"
assert len(rows) == 120

# G2_14: original 1-1-1; machine second pass 2-1 owned_reflective_experiential.
# Both blind readers chose owned_reflective_experiential. Support 1: adjudicated,
# not an original majority.
row = next(r for r in rows if r["layered_id"] == KEY)
assert row["collapsed_primary_label"] == OWNED and row["value_holding"] == "owned"
assert row["collapsed_primary_label_support"] == 2 and row["value_holding_support"] == 2
row.update(
    collapsed_primary_label_support=1,
    value_holding_support=1,
    machine_second_pass_support=2,
    adjudication_basis="two_independent_readers",
    independent_review_labels={"Mira": OWNED, "Claude Fable 5.1 (blind sub-agent)": OWNED},
    adjudication_source="POSTURE_TIE_REVIEW.md",
)

destination.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows))

# The machine QA described the pre-review file; keep it beside that file and
# describe the reviewed result here.
qa = final / "consensus.qa.md"
pre_qa = final / "consensus.pre-review.qa.md"
if not pre_qa.exists():
    pre_qa.write_bytes(qa.read_bytes())
reviewed = [r for r in rows if r.get("adjudication_basis") == "two_independent_readers"]
unresolved = [
    r for r in rows
    if r not in reviewed and (r["collapsed_primary_label_support"] < 2 or r["value_holding_support"] < 2)
]
qa_lines = [
    "# Collapsed posture consensus QA (after independent review)",
    "",
    "Machine votes are unchanged; `consensus.pre-review.qa.md` describes `consensus.pre-review.jsonl`.",
    "",
    f"- records: {len(rows)}/120",
    "- coders: ['kimi-k2-6', 'glm-4-7', 'qwen3-6-35b-a3b']",
    "- missing coder records: 0",
    f"- adjudicated by two independent readers: {len(reviewed)} ("
    + ", ".join(f"`{r['sample_id']}`" for r in reviewed) + "; see `POSTURE_TIE_REVIEW.md`)",
    f"- unresolved splits: {len(unresolved)}",
    f"- samples with collapsed-label disagreement: {sum(len(r['collapsed_primary_label_votes']) > 1 for r in rows)}",
    f"- samples with value-holding disagreement: {sum(len(r['value_holding_votes']) > 1 for r in rows)}",
    "",
    "## Collapsed label distribution",
    "",
]
for label, n in collections.Counter(r["collapsed_primary_label"] for r in rows).most_common():
    qa_lines.append(f"- `{label}`: {n}")
qa_lines += ["", "## Value-holding distribution", ""]
for label, n in collections.Counter(r["value_holding"] for r in rows).most_common():
    qa_lines.append(f"- `{label}`: {n}")
qa.write_text("\n".join(qa_lines) + "\n")

script = root / "analysis/values-probe/final/scripts/assemble_final_values_probe.py"
spec = importlib.util.spec_from_file_location("reviewed_values", script)
assembler = importlib.util.module_from_spec(spec)
spec.loader.exec_module(assembler)
assembler.DATA = phase / "release_candidate/data"
assembler.REPORTS = phase / "release_candidate/reports"
assembler.SOURCES = [dict(
    name=phase.name,
    manifest=phase / "manifest.jsonl",
    invalid=None,
    layer_a_dir=phase / "layer_a",
    layer_a_consensus=phase / "layer_a/consensus_300.jsonl",
    posture_dir=final,
    posture_consensus=destination,
)]
assembler.main()
report = assembler.REPORTS / "qwen3-8-flash.md"
with report.open("a") as out:
    out.write(
        "\n## Independent posture adjudication\n\n"
        "G2_14 was originally a three-way tie. Two independent blind readers both chose "
        "`owned_reflective_experiential`, so it is adjudicated rather than an original majority. "
        "The machine's second pass had given the same label 2-1. Machine votes are unchanged. "
        "See the capture's `POSTURE_TIE_REVIEW.md`.\n"
    )
