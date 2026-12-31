"""BV1-Luna v1 targeted repair, opener note: the targeted variant plus one line.

Why: the evaluator sometimes quotes a whole sentence without its opening
conjunction, capitalising what is left. V1's exact-quote check rejects it, and
the original REPAIR_NOTE does not name the slip. Ternary Bonsai 2 9B VARY_7,
2026-12-31: four v1 attempts and one targeted attempt all did this to the same
sentence (one was logged missing_evidence_quote because it also lacked the
"> " marker). Mira, souls.house JVNzWJ jWdRLB.

What differs from luna_v1_targeted.py, and nothing else: OPENER_NOTE follows
REPAIR_NOTE, and ARM is its own. The note is fixed text with no quote from any
sample. Request, model, validator, scope and provenance rules are unchanged.
"""
import importlib.util
from pathlib import Path

# A private copy of the targeted module: its functions read ARM and REPAIR_NOTE
# from their own module globals, so the copy is configured, never the original.
def _base():
 spec=importlib.util.spec_from_file_location('bv1_luna_targeted_opener_base',Path(__file__).with_name('luna_v1_targeted.py'))
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
_T=_base()
ARM='bv1-luna-v1-targeted-opener-20261231'
OPENER_NOTE=('- If the sentence you choose opens with a word such as But, And, Yet, So or Because, '
 'that word is part of the sentence: include it.\n')
REPAIR_NOTE=_T.REPAIR_NOTE+OPENER_NOTE
_T.ARM=ARM;_T.REPAIR_NOTE=REPAIR_NOTE
V1=_T.V1;MODEL=_T.MODEL;PROVIDER=_T.PROVIDER;MAX_TOKENS=_T.MAX_TOKENS
unpunctuated=_T.unpunctuated;quote_problem=_T.quote_problem;valid_output=_T.valid_output
transport_valid=_T.transport_valid;payload=_T.payload
provenance_path=_T.provenance_path;provenance_ok=_T.provenance_ok;process=_T.process
