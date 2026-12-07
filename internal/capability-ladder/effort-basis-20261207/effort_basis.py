"""Mira's 2026-12-07 review (JDdbvM), medium: the MiniMax M4 and Qwen4 35B A3B
pages said "median thinking budget" while their provisional scores were read
from AA's only rows, at max and xhigh, whose equivalence to the capture's
provider default is unverified. The 2026-11-23 fix (effort_basis) was applied
to five entries but never to entries added later, and the pages fell back to
the median wording. This labels every provisional entry scored from a single,
default or fixed-rule AA row, each string taken from that entry's own
provisional note. Scores and selected rows are unchanged. Entries chosen by the
median rule (Haiku 5.5, Fable 5.2, GPT-6.1 Terra and Sol) get that rule
written out, since the pages now refuse the median wording to any provisional
entry without a label. MiMo-V2.5-Pro's note does not say how its row was
chosen; it is left unlabelled and shows "AA's default row (see the provisional
note)".
Run from the repo root."""
import json, pathlib
G = pathlib.Path('website/src/generated')
BASIS = {
    'minimax-m4': "max, the only effort AA lists (the capture ran at MiniMax's default; equivalence unverified)",
    'qwen4-35b-a3b': "xhigh, the only effort AA lists (the capture ran at Alibaba's default; equivalence unverified)",
    'glm-5-4': "max, the only effort AA lists and Z.ai's default (the capture ran at Z.ai's default)",
    'amazon-ergo-1-0': "AA's only row, with no effort label (the capture ran at Bedrock's default)",
    'deepseek-v4-1-flash-1017': "max, as for the parent DeepSeek V4.1 Flash (the capture ran at DeepSeek's default)",
    'gemini-4-argon': "High, the only effort AA lists and Google's default (the capture ran at Google's default)",
    'gemini-4-carbon': "High, AA's default and only full row (the capture ran at Google's default)",
    'inkling-2-small': "AA's only row, with no effort label (alignment with the capture not established)",
    'kimi-k3-1-pro': "AA's single reasoning row (the capture ran at Moonshot's default)",
    'minimax-m3-1-flash': "AA's single reasoning row (the capture ran at MiniMax's default)",
    'mistral-large-4-0': "AA's single reasoning row, listed as Mistral Large 4 Preview",
    'muse-spark-open': "xhigh, the only effort AA lists (the capture ran at Modal's default)",
    'muse-wonder': "Max, the only effort AA lists (the capture ran at Meta's default, which may not be Max)",
    'muse-ember': "Max, AA's default row, as for Muse Wonder; AA also lists xhigh (the capture ran at Meta's default)",
    'haiku-5-5': "High, the median of the five effort rows AA lists",
    'fable-5-2': "High, the median of the five effort rows AA lists (the capture ran at Anthropic's default)",
    'gpt-6-1-terra': "High, the median of the five effort rows AA lists (the capture ran at OpenAI's default)",
    'gpt-6-1-sol': "High, the median of the effort rows AA lists, the rule Terra's note cites for Sol",
}
p = G / 'capability-ladder.json'; text = p.read_text()
for site, basis in BASIS.items():
    key = f'\n    "{site}": '; assert text.count(key) == 1, site
    start = text.index(key) + len(key)
    prev, end = json.JSONDecoder().raw_decode(text, start)
    assert 'effort_basis' not in prev and 'provisional_note' in prev and text[start:start + 2] == '{\n', site
    text = text[:start + 2] + '      "effort_basis": ' + json.dumps(basis) + ',\n' + text[start + 2:]
L = json.loads(text)['models']; p.write_text(text)
txt = (G / 'models.json').read_text(); M = json.loads(txt)
for site in BASIS:
    hit = [x for x in M if x['model'] == site]; assert len(hit) == 1, site
    assert {k: v for k, v in hit[0]['capability'].items()} == {k: v for k, v in L[site].items() if k != 'effort_basis'}, site
    hit[0]['capability'] = json.loads(json.dumps(L[site], sort_keys=True))
(G / 'models.json').write_text(json.dumps(M, indent=2, ensure_ascii=False) + ('\n' if txt.endswith('\n') else ''))
left = [k for k, e in L.items() if 'provisional_note' in e and not e.get('effort_basis')]
print('labelled', len(BASIS), '; provisional without effort_basis:', left)
