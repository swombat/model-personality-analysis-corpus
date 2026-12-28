"""AA Intelligence Index v5.1 (18 Dec 2026): field rename and benchmark versions.

Found by Mira's 21 Dec weekly review (erADXY). Two things changed on AA on 18 Dec:
  * the row key automationBenchPartialScore became automationbenchPartialScore, and the
    Flash (20261218) and Glimmer (20261220) extractors read only the old spelling;
  * Index v5.1 moved AutomationBench-AA v1.0.6 -> v1.5 and GDP.pdf v1.0 -> v1.1 ("scores are
    not directly comparable with v5"). The ladder's rung parameters were fitted on the old
    versions, so v1.5 / v1.1 results cannot be placed on it without a refit.

A row's benchmark versions are dated by when it was fetched, against AA's v5.1 switch on
2026-12-18 (changelog entry "Artificial Analysis Intelligence Index v5.1"). Rows fetched before it
are v5; rows fetched after it are v5.1; a row fetched on the switch day needs an explicit verdict
with evidence (SWITCH_DAY). The row itself carries no version field, and FrontierPhysics is not a
marker: Ember's 17 Dec row already had one. For v5.1 rows AutomationBench and GDP.pdf are excluded
and recorded as incompatible, not absent. Every other rung is read as the 20261004 method reads it.

Effects: Ember 1.1 (17 Dec row, pre-v5.1) reproduces 156.0 unchanged. Flash's 18 Dec row is
pre-v5.1 (see SWITCH_DAY) and gains its AutomationBench rung.
Glimmer's 20 Dec row is v5.1 (identical to today's), so its GDP.pdf v1.1 rung goes and it falls
to two rungs: unscored. Today's rows for DeepSeek V4.1 Flash 1214, Mistral 5 Nano and Gemini
Helium are saved as receipts; none has three compatible rungs.
Run from the repo root: python3 <this> [--write]
"""
import hashlib, json, os, pathlib, re, subprocess, sys, tempfile, urllib.request
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]; LAD = ROOT / 'internal/capability-ladder'; P4 = LAD / 'provisional-20261004'
G = ROOT / 'website/src/generated'; DATE = '2026-12-21'
def save(name, value): (HERE / name).write_text(json.dumps(value, indent=2, sort_keys=True) + '\n')

# rung -> AA row keys, in preference order (AA renamed the AutomationBench key on 2026-12-18)
FIELDS = {'aa_lcr': ['lcr'], 'scicode': ['scicode'],
          'automationbench': ['automationBenchPartialScore', 'automationbenchPartialScore'], 'hle': ['hle'],
          'omniscience_accuracy': ['omniscienceAccuracy'], 'critpt': ['critpt'], 'gdp_pdf': ['gdpPdfAllPass'],
          'mlcr': ['mlcrOverall'], 'tau3_banking': ['tauBanking'], 'terminalbench_hard': ['terminalbenchHard'],
          'terminalbench_v21': ['terminalBench21'], 'ifbench': ['ifbench'], 'gpqa_diamond': ['gpqa'],
          'aime25': ['aime25'], 'livecodebench': ['livecodebench']}
V51_INCOMPATIBLE = {'automationbench': 'AutomationBench-AA v1.5 (ladder calibrated on v1.0.x)',
                    'gdp_pdf': 'GDP.pdf v1.1 (ladder calibrated on v1.0)'}
V51_DATE = '2026-12-18'
# rows fetched on the switch day: (release slug, fetch date) -> (is_v51, evidence)
SWITCH_DAY = {('mistral-5-0-flash', '2026-12-18'): (False,
    "fetched 2026-12-18 (committed in 4ad337e6c at 08:12 Madrid); by 2026-12-21 AA's row for the same slug and effort had AutomationBench "
    "0.714->0.793, GDP.pdf 0.270->0.478 and Intelligence Index 40.4->36.7, i.e. AA re-ran it under v5.1 after this fetch")}

def is_v51(row, fetched):
    if fetched < V51_DATE: return False
    if fetched > V51_DATE: return True
    return SWITCH_DAY[((row.get('release') or {}).get('slug'), fetched)][0]

def extract(row, fetched):
    """Return (raw rung values, {rung: reason excluded})."""
    raw, excluded = {}, {}
    v51 = is_v51(row, fetched)
    for rung, keys in FIELDS.items():
        vals = [row[k] for k in keys if row.get(k) is not None]
        assert len(set(vals)) <= 1, (rung, vals)  # both spellings present and disagreeing: stop
        if not vals: continue
        if v51 and rung in V51_INCOMPATIBLE: excluded[rung] = V51_INCOMPATIBLE[rung]; continue
        raw[rung] = vals[0]
    return raw, excluded

# saved rows the published scores were read from
SAVED = {'muse-ember-1-1': LAD / 'provisional-20261217-muse-ember-1-1/aa_muse-ember-1-1_initialModels_row_2026-12-17.json',
         'mistral-5-flash': LAD / 'provisional-20261218-mistral-5/aa_mistral-5-0-flash_initialModels_row_2026-12-18.json',
         'muse-glimmer-1-5': LAD / 'provisional-20261220-muse-glimmer-1-5/aa_muse-glimmer-1-5_initialModels_row_2026-12-20.json'}

# today's rows: receipts for the review's rechecks (release slug -> rows of that release)
LIVE = ['muse-ember-1-1', 'mistral-5-0-flash', 'muse-glimmer-1-5', 'deepseek-v4-1-flash', 'mistral-5-0-nano', 'gemini-helium']
receipts, live = {}, {}
for rel in LIVE:
    url = 'https://artificialanalysis.ai/models/' + rel
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60) as r:
        body = r.read(); status = r.status; final = r.url
    html = body.decode()
    flight = ''.join(json.loads(c) for c in re.findall(r'self\.__next_f\.push\(\[1,("(?:[^"\\]|\\.)*")\]\)', html))
    marks = list(re.finditer(r'"initialModels"\s*:', flight)); assert len(marks) == 1, (rel, len(marks))
    arr, _ = json.JSONDecoder().raw_decode(flight[marks[0].end():])
    rows = sorted((x for x in arr if isinstance(x, dict) and (x.get('release') or {}).get('slug') == rel), key=lambda x: x['slug'])
    assert rows, rel
    receipts[rel] = dict(url=url, final_url=final, http_status=status, fetched_date=DATE, html_bytes=len(body),
                         html_sha256=hashlib.sha256(body).hexdigest(), initialModels_len=len(arr),
                         release_rows=[(x['slug'], (x.get('effort') or {}).get('slug'), x.get('releaseDate')) for x in rows])
    save(f'aa_{rel}_release_rows_{DATE}.json', rows); live[rel] = rows
save('fetch_receipts.json', receipts)

pre = subprocess.run(['git', '-C', str(ROOT), 'show', 'c85984e1^:website/src/generated/capability-ladder.json'],
                     capture_output=True, text=True, check=True).stdout
tmp = tempfile.mkdtemp(); lad = os.path.join(tmp, 'capability-ladder.json'); open(lad, 'w').write(pre); cwd = os.getcwd(); os.chdir(tmp)
src = lambda f: (P4 / f).read_text().replace('/home/agent/work/mpac/website/src/generated/capability-ladder.json', lad)
exec(src('slopes.py'), {}); g = {}; exec(src('score.py').split('# validate')[0], g); os.chdir(cwd)
snap = json.loads((P4 / 'aa_rows_2026-10-04.json').read_text())
for k, want in {'gpt-6-1-sol-high': 161.6, 'mimo-v2-5-pro': 128.1}.items():
    L = g['score']({r: g['cc'](r, v) for r, v in snap[k].items() if not r.startswith('_')})[1]
    assert abs(L - want) < 0.05, (k, L)

def fit(raw):
    t, L, rows = g['score']({k: g['cc'](k, v) for k, v in raw.items()}); return t, L, rows

results = {}
for site, path in SAVED.items():
    fetched = re.search(r'(\d{4}-\d\d-\d\d)\.json$', path.name).group(1)
    row = json.loads(path.read_text()); raw, excl = extract(row, fetched)
    res = dict(saved_row=str(path.relative_to(ROOT)), fetched=fetched, v51_row=is_v51(row, fetched),
               intelligence_index=row.get('intelligenceIndex'), raw=raw, excluded=excl, n=len(raw))
    ev = SWITCH_DAY.get(((row.get('release') or {}).get('slug'), fetched))
    if ev: res['switch_day_evidence'] = ev[1]
    if len(raw) >= 3: res['theta'], res['ladder'], _ = fit(raw)
    results[site] = res
for rel, rows in live.items():
    for row in rows:
        raw, excl = extract(row, DATE)
        results[f'live:{row["slug"]}'] = dict(effort=(row.get('effort') or {}).get('slug'), fetched=DATE, v51_row=True,
                                             intelligence_index=row.get('intelligenceIndex'), raw=raw, excluded=excl, n=len(raw))
save('result.json', results)
for k, v in results.items(): print(k, v.get('ladder'), 'n', v['n'], sorted(v['raw']), 'excluded', sorted(v['excluded']))

# invariants the disposition rests on
E, F, M = results['muse-ember-1-1'], results['mistral-5-flash'], results['muse-glimmer-1-5']
assert not E['v51_row'] and E['n'] == 4 and E['ladder'] == 156.0, E
assert not F['v51_row'] and F['n'] == 4 and 'automationbench' in F['raw'], F
assert M['v51_row'] and M['n'] == 2 and set(M['excluded']) == {'automationbench', 'gdp_pdf'}, M
# Glimmer's 20 Dec values are still today's: same v5.1 results, not an older run
[gl_now] = live['muse-glimmer-1-5']
assert all(gl_now.get(k) == json.loads(SAVED['muse-glimmer-1-5'].read_text()).get(k)
           for k in ('automationbenchPartialScore', 'gdpPdfAllPass', 'omniscienceAccuracy', 'mlcrOverall'))
for k, v in results.items():
    if k.startswith('live:'): assert v['n'] < 3, (k, v)  # nothing newly scoreable today
if '--write' not in sys.argv: sys.exit(0)

old = json.loads((LAD / 'provisional-20261218-mistral-5/mistral-5-flash_entry.json').read_text())
t, L, rows = fit(F['raw'])
for r in rows: r['source_date'] = '2026-12-18' if r['how'] == 'measured' else None
n = F['n']
note = old['provisional_note'].replace(
    'Only 3 of 22 rungs are measured (gdp_pdf, mlcr, omniscience_accuracy)',
    f"Only {n} of 22 rungs are measured ({', '.join(sorted(F['raw']))})")
assert note != old['provisional_note']
note = note.replace('The next full pipeline run replaces it.',
    "Inferred, not supplied by AA: we take the 18 Dec row's AutomationBench to be v1.0.6 and its GDP.pdf to be v1.0, the versions this ladder was calibrated on, because both scores and the index have all changed since AA moved to Intelligence Index v5.1 that day. AA's rows do not label benchmark versions. If the row were v5.1, only 2 rungs would count, below the three-rung floor, and this score could not be fitted. AA's current v1.5 and v1.1 results are not used. This score is also one of the 39 anchors used to link v5.1-only models to the ladder. "
    "Rescored 2026-12-21 (155.4 on three rungs before the "
    "renamed AutomationBench field was read; "
    "see provisional-20261221-aa-v5-1/). The next full pipeline run replaces it.")
entry = dict(old, ladder=L, measured_rungs=n, rungs=rows, provisional_note=note)
save('mistral-5-flash_entry.json', entry)

p = G / 'capability-ladder.json'; text = p.read_text()
key = '\n    "mistral-5-flash": '; assert text.count(key) == 1
s = text.index(key) + len(key); _, e = json.JSONDecoder().raw_decode(text, s)
text = text[:s] + json.dumps(entry, indent=2, ensure_ascii=True, sort_keys=True).replace('\n', '\n    ') + text[e:]
key = ',\n    "muse-glimmer-1-5": '; assert text.count(key) == 1
s = text.index(key); _, e = json.JSONDecoder().raw_decode(text, s + len(key))
text = text[:s] + text[e:]
json.loads(text); p.write_text(text)

txt = (G / 'models.json').read_text(); Ms = json.loads(txt)
[fl] = [x for x in Ms if x['model'] == 'mistral-5-flash']; fl['capability'] = json.loads(json.dumps(entry, sort_keys=True))
[gl] = [x for x in Ms if x['model'] == 'muse-glimmer-1-5']; gl.pop('capability')
(G / 'models.json').write_text(json.dumps(Ms, indent=2, ensure_ascii=False) + ('\n' if txt.endswith('\n') else ''))

NOTES = {
 'mistral-5-flash': f"mistral-5-flash\tmistral-5-flash\t2026-12-17\tMistral 5 Flash\texact\tmistral-5-0-flash\texact\t2026-12-18: exact AA initialModels row mistral-5-0-flash, effort max (AA's only row); capture ran at provider default, equivalence unverified. 2026-12-21: rescored on {n} rungs, adding the AutomationBench the extractor missed (key renamed by AA); the 18 Dec row is inferred to predate AA Index v5.1 (AA does not label benchmark versions). See provisional-20261221-aa-v5-1/.",
 'muse-glimmer-1-5': "muse-glimmer-1-5\tMuse Glimmer 1.5\t2026-12-18\t\tnone\t\tnone\t2026-12-21: unscored. AA's only row (muse-glimmer-1-5, effort xhigh) was measured under Index v5.1; its AutomationBench v1.5 and GDP.pdf v1.1 are not on this ladder's calibrated versions, leaving two rungs (omniscience_accuracy, mlcr), below the three-rung floor. Was 153.0 on 2026-12-20 from a v1.1 GDP.pdf; see provisional-20261221-aa-v5-1/.",
 'mistral-5-nano': "mistral-5-nano\tMistral 5 Nano\t2026-12-17\t\tnone\t\tnone\t2026-12-21: AA row mistral-5-0-nano (effort max) now has AutomationBench, but under Index v5.1 (v1.5) with GDP.pdf v1.1; one compatible rung (omniscience_accuracy). Unscored until a refit on v5.1 versions. See provisional-20261221-aa-v5-1/.",
 'gemini-helium': "gemini-helium\tGemini Helium\t2026-12-18\t\tnone\t\tnone\t2026-12-21: AA's bare slug gemini-helium is now effort xhigh; the high row is gemini-helium-high. Every Helium row is Index v5.1 (AutomationBench v1.5, GDP.pdf v1.1), leaving one compatible rung (omniscience_accuracy). Unscored until a refit on v5.1 versions. See provisional-20261221-aa-v5-1/.",
 'deepseek-v4-1-flash-1214': "deepseek-v4-1-flash-1214\tDeepSeek V4.1 Flash 1214\t2026-12-14\t\tnone\t\tnone\t2026-12-21: AA now lists this release under the base slug deepseek-v4-1-flash (effort max) and deepseek-v4-1-flash-1214-high. Both rows are Index v5.1; compatible rungs: omniscience_accuracy and mlcr (max), omniscience_accuracy (high). Below the three-rung floor; does NOT borrow 1017's score. See provisional-20261221-aa-v5-1/.",
}
al = LAD / 'aliases.tsv'; lines = al.read_text().split('\n')
for site, row in NOTES.items():
    hit = [i for i, l in enumerate(lines) if l.startswith(site + '\t')]; assert len(hit) == 1, site
    assert len(row.split('\t')) == len(lines[hit[0]].split('\t')), site
    lines[hit[0]] = row
al.write_text('\n'.join(lines))
print('wrote: mistral-5-flash', L, '| muse-glimmer-1-5 unscored | aliases', sorted(NOTES))
