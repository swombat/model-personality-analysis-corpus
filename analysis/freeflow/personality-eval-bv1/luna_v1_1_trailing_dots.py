"""BV1-Luna v1.1, trailing-dots exception: v1.1's excerpt path for one more source shape.

Why: Qwen3.8 Flash VARY_3 (2026-12-31) repeats one 50-word passage and breaks off
mid-passage in "......". Those dots are its only . ! or ?, so v1 finds no sentence
to quote (four attempts, quote_sentence_boundary) and v1.1 does not accept it as
unpunctuated. Mira, souls.house JVNzWJ YqZnDv: approved for that sample only.

What differs from luna_v1_1.py, and nothing else: which sources count as
unpunctuated, and ARM. Here a source qualifies only if its sole . ! ? characters
are a single run of at least three dots at the very end (whitespace may follow).
The evaluator request text, the 8-20 word excerpt rule, the exact-quote check and
the transport and provenance rules are v1.1's. Any other source is refused; it
never falls back to v1 or v1.1 behaviour. The source is not altered.
Reached only through apply_bv1_targeted.py --arm for a listed task, never by routing.
"""
import importlib.util, re
from pathlib import Path

# A private copy of v1.1: its functions read unpunctuated and ARM from their own
# module globals, so the copy is configured, never the original.
def _base():
 spec=importlib.util.spec_from_file_location('bv1_luna_v1_1_trailing_dots_base',Path(__file__).with_name('luna_v1_1.py'))
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
_L=_base()
ARM='bv1-luna-v1.1-trailing-dots-20261231'

def trailing_dots_only(source):
 return re.fullmatch(r'[^.!?]*[^.!?\s][^.!?]*\.{3,}\s*',source) is not None

def _require(source):
 if not trailing_dots_only(source):raise ValueError('trailing-dots arm: source does not qualify')
 return True

_L.ARM=ARM;_L.unpunctuated=_require
V1=_L.V1;BV=_L.BV;MODEL=_L.MODEL;PROVIDER=_L.PROVIDER;MAX_TOKENS=_L.MAX_TOKENS
unpunctuated=_require;quote_problem=_L.quote_problem;valid_output=_L.valid_output
transport_valid=_L.transport_valid;payload=_L.payload
provenance_path=_L.provenance_path;provenance_ok=_L.provenance_ok;process=_L.process
