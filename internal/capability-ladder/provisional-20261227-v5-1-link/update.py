"""Score the models AA has only measured under Intelligence Index v5.1, by linking its benchmarks to the ladder.

Daniel, 27 Dec (jAGwDY): several pages have no score. Seven of them (Claude Opus 5.6, Claude Sonnet 5.6,
Gemini Helium, Muse Glimmer 1.5, DeepSeek V4.1 Flash 1214, Kimi K3.2 Flash, Mistral 5 Nano) have full AA rows,
but under Index v5.1, whose benchmarks are mostly not rungs of the 2026-09-29 ladder, and whose AutomationBench
(v1.5) and GDP.pdf (v1.1) are different versions from the ladder's (provisional-20261221-aa-v5-1). One or two
compatible rungs remain, so the fixed-rung method could not place them.

Method (a link, not a refit; nothing on the 22 rungs or on any published score changes):
  1. Anchors: site models with a published score whose own AA row, at the effort row the published score was
     read from, carries at least six of the eight v5.1 link benchmarks. Each anchor's ability is the one its
     published entry implies (the ability whose fitted cells reproduce the entry's fitted points, with the
     provisional-20261004 slopes and difficulties). Two rows AA has since re-pointed to a later release are
     excluded (REPOINTED).
  2. Each link benchmark gets a two-parameter logistic curve fitted to the anchors, abilities held fixed.
  3. A target's ability is the least-squares fit to its link cells plus its still-compatible rungs
     (Omniscience accuracy, MLCR). Its ladder is the usual sum over the 22 rungs: measured where a compatible
     rung is measured, fitted elsewhere. Link benchmarks inform the ability only; they are not rungs.
  4. Back-test: every anchor is left out in turn, the curves refitted without it, and its ladder predicted
     from the cells a v5.1-only model has. The errors are in result.json and quoted in each entry's note.

Rows come from pages fetched on 2026-12-27 (own_rows.json holds every row used, verbatim numeric fields).
Run from the repo root: python3 <this> [--fetch] [--write]
"""
import hashlib, json, math, os, pathlib, re, statistics, subprocess, sys, tempfile, time, urllib.request
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]; LAD = ROOT / 'internal/capability-ladder'; P4 = LAD / 'provisional-20261004'
G = ROOT / 'website/src/generated'; DATE = '2026-12-27'
def save(name, value): (HERE / name).write_text(json.dumps(value, indent=2, sort_keys=True) + '\n')

# --- the 2026-10-04 method, checked against its two published scores
pre = subprocess.run(['git', '-C', str(ROOT), 'show', 'c85984e1^:website/src/generated/capability-ladder.json'],
                     capture_output=True, text=True, check=True).stdout
tmp = tempfile.mkdtemp(); lad = os.path.join(tmp, 'capability-ladder.json'); open(lad, 'w').write(pre); cwd = os.getcwd(); os.chdir(tmp)
src = lambda f: (P4 / f).read_text().replace('/home/agent/work/mpac/website/src/generated/capability-ladder.json', lad)
exec(src('slopes.py'), {}); g = {}; exec(src('score.py').split('# validate')[0], g); os.chdir(cwd)
snap = json.loads((P4 / 'aa_rows_2026-10-04.json').read_text())
for k, want in {'gpt-6-1-sol-high': 161.6, 'mimo-v2-5-pro': 128.1}.items():
    L = g['score']({r: g['cc'](r, v) for r, v in snap[k].items() if not r.startswith('_')})[1]
    assert abs(L - want) < 0.05, (k, L)
a, b, sig, RUNGS, ch = g['a'], g['b'], g['sig'], g['R'], g['ch']
GRID = [x / 20 for x in range(1000, 4001)]  # the same ability grid score.py searches

LINK = {'automationbenchPartialScore': 'AutomationBench-AA v1.5', 'gdpPdfAllPass': 'GDP.pdf v1.1',
        'terminalBench41': 'Terminal-Bench 4.1', 'frontiercode20': 'FrontierCode 2.0',
        'terminalBenchScience': 'Terminal-Bench Science', 'hleDiamond': 'HLE Diamond',
        'critptAgenticHard': 'CritPt Agentic Hard', 'frontierphysics': 'FrontierPhysics'}
OLD = {'omniscience_accuracy': 'omniscienceAccuracy', 'mlcr': 'mlcrOverall'}  # rungs v5.1 did not re-version
EFF = ('low', 'medium', 'high', 'xhigh', 'max')
REPOINTED = {'deepseek-v4-1-flash': "AA's deepseek-v4-1-flash row is now the 2026-12-14 release (1214); the site score is the September release",
             'mistral-large-4-0': "AA's mistral-large-4 row is now the 2026-10-29 release; the site score was read from the Preview"}
# (site slug, AA release slug, exact AA row slug, effort label, display name, effort basis)
TARGETS = [
 ('opus-5-6', 'claude-opus-5-6', 'claude-opus-5-6-high', 'high', 'Claude Opus 5.6',
  "High, the median of the five effort rows AA lists (the capture ran at Anthropic's default)"),
 ('sonnet-5-6', 'claude-sonnet-5-6', 'claude-sonnet-5-6-high', 'high', 'Claude Sonnet 5.6',
  "High, the median of the five effort rows AA lists (the capture ran at Anthropic's default)"),
 ('gemini-helium', 'gemini-helium', 'gemini-helium-high', 'high', 'Gemini Helium',
  "High, the row used for Gemini 4 Neon and Hydrogen, where High is Google's default; AA's default page row is Xhigh (the capture ran at Google's default, not verified to be High for Helium)"),
 ('muse-glimmer-1-5', 'muse-glimmer-1-5', 'muse-glimmer-1-5', 'xhigh', 'Muse Glimmer 1.5',
  "xhigh, the only effort AA lists (the capture ran at the provider's default; equivalence unverified)"),
 ('deepseek-v4-1-flash-1214', 'deepseek-v4-1-flash', 'deepseek-v4-1-flash', 'max', 'DeepSeek V4.1 Flash 1214',
  "max, as for DeepSeek V4.1 Flash 1017; AA now lists this release under its bare slug (the capture ran at DeepSeek's default)"),
 ('kimi-k3-2-flash', 'kimi-k3-2-flash', 'kimi-k3-2-flash', 'max', 'Kimi K3.2 Flash',
  "max, the only effort AA lists and the endpoint's default (the capture ran at Moonshot's default)"),
 ('mistral-5-nano', 'mistral-5-0-nano', 'mistral-5-0-nano', 'max', 'Mistral 5 Nano',
  "max, the only effort AA lists (the capture ran at Mistral's default; equivalence unverified)"),
]
TDATES = {'claude-opus-5-6': '2026-12-21', 'claude-sonnet-5-6': '2026-12-21', 'gemini-helium': '2026-12-18', 'muse-glimmer-1-5': '2026-12-18',
          'deepseek-v4-1-flash': '2026-12-14', 'kimi-k3-2-flash': '2026-12-21', 'mistral-5-0-nano': '2026-12-17'}

def rows_of(slug):
    """Every row of the page /models/<slug>, decoded from its initialModels array."""
    url = 'https://artificialanalysis.ai/models/' + slug
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60) as r: body = r.read()
    flight = ''.join(json.loads(c) for c in re.findall(r'self\.__next_f\.push\(\[1,("(?:[^"\\]|\\.)*")\]\)', body.decode()))
    marks = list(re.finditer(r'"initialModels"\s*:', flight)); assert len(marks) == 1, (slug, len(marks))
    arr, _ = json.JSONDecoder().raw_decode(flight[marks[0].end():]); time.sleep(0.4)
    return [x for x in arr if isinstance(x, dict)], hashlib.sha256(body).hexdigest()
KEEP = set(LINK) | set(OLD.values()) | {'intelligenceIndex'}
def slim(x): return dict(slug=x['slug'], name=x.get('name'), suffix=x.get('suffix'), releaseDate=x.get('releaseDate'),
                         release=(x.get('release') or {}).get('slug'), **{k: x[k] for k in KEEP if x.get(k) is not None})

C = json.loads((G / 'capability-ladder.json').read_text())
TSITES = {t[0] for t in TARGETS}
aliases = {l.split('\t')[0]: l.split('\t') for l in (LAD / 'aliases.tsv').read_text().split('\n')[1:] if l}
store = HERE / 'own_rows.json'
if '--fetch' in sys.argv or not store.exists():
    own = {'anchors': {}, 'targets': {}, 'sha256': {}}
    for site, e in C['models'].items():
        aa = aliases.get(site, [''] * 6)[5]
        if site in TSITES: continue  # a target, once scored, must never calibrate its own link (Mira, 27 Dec)
        if e.get('status') != 'scored' or e.get('borrowed_from') or not e.get('rungs') or not aa: continue
        try: arr, h = rows_of(aa)
        except Exception as err: own['anchors'][site] = {'error': str(err)}; continue
        ex = [x for x in arr if x.get('slug') == aa]
        if len(ex) != 1: own['anchors'][site] = {'error': 'no exact row'}; continue
        rel = (ex[0].get('release') or {}).get('slug')
        own['anchors'][site] = dict(aa=aa, rows=[slim(x) for x in arr if (x.get('release') or {}).get('slug') == rel]); own['sha256'][aa] = h
    for site, rel, aa, eff, name, basis in TARGETS:
        arr, h = rows_of(rel); own['targets'][site] = [slim(x) for x in arr if (x.get('release') or {}).get('slug') == rel]; own['sha256'][rel] = h
    own['fetched'] = DATE; save('own_rows.json', own)
own = json.loads(store.read_text())

def theta_of(e):
    fit = {r['key']: r['points'] / 10 for r in e['rungs'] if r['how'] == 'fitted'}
    return min((sum((sig(a[k] * (t - b[k])) - p) ** 2 for k, p in fit.items()), t) for t in GRID)[1]
anchors, skipped = {}, {}
for site, o in own['anchors'].items():
    e = C['models'][site]
    if o.get('error') or site in TSITES: continue
    if site in REPOINTED: skipped[site] = REPOINTED[site]; continue
    pv = e.get('point_variant')
    if pv in EFF:
        hit = [x for x in o['rows'] if (x.get('suffix') or '').split(',')[0].strip().lower() == pv]
        # a release AA lists as one unlabelled row: that row is the one the score was read from (Reed, 27 Dec)
        if not hit and len(o['rows']) == 1 and o['rows'][0].get('suffix') is None and o['rows'][0]['slug'] == o['aa']: hit = o['rows']
    else: hit = [x for x in o['rows'] if x['slug'] == o['aa']]
    if len(hit) != 1: continue
    x = hit[0]; cells = {k: x[k] for k in LINK if k in x}
    if len(cells) < 6: continue
    anchors[site] = dict(row=x['slug'], theta=theta_of(e), ladder=e['ladder'], cells=cells, provisional=bool(e.get('provisional_note')),
                         old={r: x[f] for r, f in OLD.items() if f in x})
def fit_links(names, amax=0.20):
    out = {}
    for k in LINK:
        pairs = [(anchors[n]['theta'], anchors[n]['cells'][k]) for n in names if k in anchors[n]['cells']]
        best = min((sum((sig(aj * (t - bj)) - s) ** 2 for t, s in pairs), aj, bj)
                   for aj in [x / 400 for x in range(4, int(amax * 400) + 1)] for bj in [x / 2 for x in range(200, 560)])
        out[k] = dict(a=best[1], b=best[2], n=len(pairs), rms=round(math.sqrt(best[0] / len(pairs)), 4))
    return out
def estimate(cells, old, links):
    meas = {r: g['cc'](r, v) for r, v in old.items()}
    t = min((sum((sig(links[k]['a'] * (t - links[k]['b'])) - s) ** 2 for k, s in cells.items())
             + sum((sig(a[r] * (t - b[r])) - s) ** 2 for r, s in meas.items()), t) for t in GRID)[1]
    rows = []
    for r in RUNGS:
        k = r['key']; m = k in meas; p = meas[k] if m else sig(a[k] * (t - b[k]))
        rows.append(dict(how='measured' if m else 'fitted', key=k, max=10, name=r['name'], points=round(10 * p, 2), source_date=DATE if m else None))
    return t, round(sum(10 * (meas[r['key']] if r['key'] in meas else sig(a[r['key']] * (t - b[r['key']]))) for r in RUNGS), 1), rows, meas
names = sorted(anchors); links = fit_links(names)
strong = [n for n in names if not anchors[n]['provisional']]
links_steep = fit_links(names, amax=0.50); links_strong = fit_links(strong)  # sensitivity runs (Mira, 27 Dec)
capped = [LINK[k] for k, v in links.items() if v['a'] >= 0.20]; tmax = max(v['theta'] for v in anchors.values())
nmin, nmax = min(v['n'] for v in links.values()), max(v['n'] for v in links.values())
loo = []
for n in names:
    v = anchors[n]; t, L, _, _ = estimate(v['cells'], v['old'], fit_links([m for m in names if m != n]))
    loo.append(dict(site=n, row=v['row'], published=v['ladder'], linked=L, diff=round(L - v['ladder'], 1), provisional=v['provisional']))
def stats(sel): return dict(n=len(sel), mean_abs=round(statistics.mean(abs(x['diff']) for x in sel), 2),
                            median=round(statistics.median(x['diff'] for x in sel), 2), max_abs=max(abs(x['diff']) for x in sel))
top = [x for x in loo if x['published'] >= 150]
S_all, S_top = stats(loo), stats(top); over4 = sum(abs(x['diff']) > 4 for x in loo)
print('anchors', len(names), 'skipped', skipped); print('leave-one-out all', S_all, '| published >= 150', S_top)
for k, v in links.items(): print(f"  {LINK[k]:26s} a {v['a']:.4f} b {v['b']:6.1f} n {v['n']:2d} rms {v['rms']:.3f}")

SRC = ("Artificial Analysis per-benchmark results (public model pages), Intelligence Index v5.1 row, placed on the 2026-09-29 "
       "ladder through linked benchmarks (full refit pending); permission requested 2026-09-05")
entries, results = {}, {}
for site, rel, aa, eff, name, basis in TARGETS:
    hit = [x for x in own['targets'][site] if x['slug'] == aa]; assert len(hit) == 1, (site, aa)
    x = hit[0]; assert x['release'] == rel and x['releaseDate'] == TDATES[rel], (site, x['release'], x['releaseDate'])
    assert (x.get('suffix') or '').split(',')[0].strip().lower() == eff, (site, x.get('suffix'))
    cells = {k: x[k] for k in LINK if k in x}; old = {r: x[f] for r, f in OLD.items() if f in x}
    assert len(cells) >= 6, (site, cells)
    t, L, rows, meas = estimate(cells, old, links); n = len(meas)
    others = {y['slug']: estimate({k: y[k] for k in LINK if k in y}, {r: y[f] for r, f in OLD.items() if f in y}, links)[1]
              for y in own['targets'][site] if y['slug'] != aa and sum(k in y for k in LINK) >= 6}
    cellsof = lambda y: ({k: y[k] for k in LINK if k in y}, {r: y[f] for r, f in OLD.items() if f in y})
    L_steep = estimate(cells, old, links_steep)[1]; L_strong = estimate(cells, old, links_strong)[1]
    refs = [r for r in loo if r['site'] in ('fable-5-2', 'gpt-6-3-astra')]
    note = (f"Provisional, and a linked estimate, not a measurement on this ladder's rungs. Artificial Analysis measured this model only under "
            f"Intelligence Index v5.1 (exact row {aa}, read on {DATE}; slug, release and effort checked). Most v5.1 benchmarks are not "
            f"rungs of this ladder, and its AutomationBench (v1.5) and GDP.pdf (v1.1) are different versions from the ladder's, so only "
            f"{n} of 22 rungs {'is' if n == 1 else 'are'} measured ({', '.join(sorted(meas))}), below the usual three-rung floor. The model's ability is "
            f"instead estimated from {len(cells)} v5.1 benchmarks ({', '.join(LINK[k] for k in cells)}), each linked to the ladder by a curve fitted on "
            f"already-scored models that AA has also run under v5.1 ({nmin} to {nmax} models per benchmark, {len(names)} in all; every benchmark is "
            f"treated as having no chance floor); the 22 rungs are then filled in from that ability as usual. "
            f"Back-test: leaving each of those {len(names)} models out and predicting it this way disagrees with its published score by a mean "
            f"{S_all['mean_abs']} points, and by more than 4 points for {over4} of the {len(names)} (largest {S_all['max_abs']}; among the "
            f"{S_top['n']} scoring 150 or more, mean {S_top['mean_abs']}, largest {S_top['max_abs']}). That is a mean disagreement, not an error "
            f"bar, and {len(names) - len(strong)} of the {len(names)} anchor scores are themselves provisional. "
            f"The result also depends on fitting choices: {len(capped)} of the {len(links)} curves sit at the steepest slope the fit allows; "
            f"allowing steeper curves gives {L_steep} for this model, and fitting only on the {len(strong)} anchors from the full 2026-09-29 fit gives {L_strong}. ")
    if t > tmax:
        note += (f"This score is an extrapolation: the estimated ability ({t:g}) is above that of every model the curves were fitted on "
                 f"(highest {tmax:g}). ")
    note += ("Left out and predicted this way, " + '; '.join(
             f"{C['models'][r['site']]['matched_model']} comes out at {r['linked']} against a published {r['published']}" for r in refs)
             + ". The method cannot reliably order models within several points of each other; in particular it does not separate this model from "
               "others whose linked figure is close to its own, whatever their published scores. The next full pipeline run replaces it.")
    if others: note += " The same method on AA's other rows for this release gives " + ', '.join(f"{v} ({k})" for k, v in others.items()) + '.'
    entry = {"ladder": L, "ladder_max": 220, "match_confidence": "exact", "matched_model": name, "measured_rungs": n, "n_rungs": 22,
             "point_variant": eff, "linked_estimate": "aa-v5.1", "effort_basis": basis, "provisional_note": note, "rungs": rows, "source": SRC, "status": "scored"}
    entries[site] = entry; save(f'{site}_entry.json', entry)
    results[site] = dict(sensitivity=dict(slope_cap_0_50=L_steep, full_fit_anchors_only=L_strong), extrapolated=t > tmax, aa_slug=aa, effort=eff, link_cells=cells, compatible_rungs=old, theta=t, ladder=L, other_rows=others,
                         intelligence_index=x.get('intelligenceIndex'))
    print(site, aa, L, 'theta', t, 'measured', n, 'others', others)
save('result.json', dict(method='v5.1 link, 2026-12-27', anchors={n: {k: v for k, v in anchors[n].items()} for n in names}, skipped_anchors=skipped,
                         links={LINK[k]: v for k, v in links.items()}, misses_over_4=over4, highest_anchor_theta=tmax, full_fit_anchors=strong, leave_one_out=dict(all=S_all, published_150_plus=S_top, rows=loo), targets=results))
if '--write' not in sys.argv: sys.exit(0)

p = G / 'capability-ladder.json'; text = p.read_text()
for site, entry in entries.items():
    body = json.dumps(entry, indent=2, ensure_ascii=True, sort_keys=True).replace('\n', '\n    ')
    key = f'\n    "{site}": '
    if key in text:
        assert text.count(key) == 1, site; start = text.index(key) + len(key)
        prev, end = json.JSONDecoder().raw_decode(text, start); assert prev.get('status') != 'scored' or prev.get('linked_estimate'), site
        text = text[:start] + body + text[end:]
    else:
        last = '\n    "mistral-5-flash": '; assert text.count(last) == 1
        _, end = json.JSONDecoder().raw_decode(text, text.index(last) + len(last)); text = text[:end] + f',{key}' + body + text[end:]
json.loads(text); p.write_text(text)
txt = (G / 'models.json').read_text(); M = json.loads(txt)
for site, entry in entries.items():
    hit = [m for m in M if m['model'] == site]; assert len(hit) == 1, site
    hit[0]['capability'] = json.loads(json.dumps(entry, sort_keys=True))
(G / 'models.json').write_text(json.dumps(M, indent=2, ensure_ascii=False) + ('\n' if txt.endswith('\n') else ''))
al = LAD / 'aliases.tsv'; lines = al.read_text().split('\n')
for site, rel, aa, eff, name, basis in TARGETS:
    idx = [i for i, l in enumerate(lines) if l.startswith(site + '\t')]; assert len(idx) == 1, (site, idx)
    f = lines[idx[0]].split('\t'); assert len(f) == 8, f
    f[5], f[6] = aa, 'exact'
    if ' Earlier: ' in f[7] and 'provisional-20261227-v5-1-link' in f[7]: f[7] = f[7].split(' Earlier: ', 1)[1]  # rerun
    f[7] = (f"{DATE}: scored {entries[site]['ladder']} (provisional) from the exact AA row {aa}, effort {eff}, an Index v5.1 row, by the v5.1 link "
            f"in provisional-20261227-v5-1-link/ ({entries[site]['measured_rungs']} compatible rung(s) measured; ability from linked v5.1 benchmarks). Earlier: " + f[7])
    lines[idx[0]] = '\t'.join(f)
al.write_text('\n'.join(lines))
print('wrote', {s: e['ladder'] for s, e in entries.items()})
