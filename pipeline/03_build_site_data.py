"""Build site/data/data.js (window.FD) and site/data/papers.csv.

Inputs : ../../work/corpus.jsonl, ../../work/candidates.jsonl, ../../work/match_stats.json (from 02_match.py),
         rules.json, ../../work/audit/audit_final.json (optional; quick relevance audit result)
Outputs: ../data/data.js, ../data/papers.csv
Stdlib only:  python3 -I 03_build_site_data.py
"""
import csv
import datetime
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
W = os.path.join(ROOT, 'work')
DATA = os.path.normpath(os.path.join(HERE, '..', 'data'))

YEARS = [2024, 2025, 2026, 2027]
ACC_YEARS = [2024, 2025, 2026]
ACCEPTED = {'oral', 'spotlight', 'poster'}
AREAS = [
    ('recog', 'Face recognition & identity',
     'Verifying, identifying, searching or clustering people by their faces, and the identity representations behind it.'),
    ('analysis', 'Facial analysis & understanding',
     'Reading a face: detection, landmarks, 3D shape, expression and affect, attributes, gaze, restoration and quality, '
     'and face understanding by multimodal LLMs.'),
    ('gen', 'Face generation, editing & avatars',
     'Creating or changing faces: talking heads, portrait animation, face swapping and editing, identity-preserving '
     'generation of people, and 3D head avatars.'),
    ('forensics', 'Deepfake & synthetic-media forensics',
     'Telling real from fake: deepfake detection, AI-generated image, video and audio detection, manipulation '
     'localization, attribution, and watermarking used for detection.'),
    ('security', 'Face security, privacy & fairness',
     'Protecting face systems and people: anti-spoofing, attacks on face models, anonymization, protective '
     'perturbations, demographic bias and identity unlearning.'),
]
AREA_NAME = {a[0]: a[1] for a in AREAS}
METHOD_DESC = {
    'vlm': 'Multimodal LLMs and vision-language models (CLIP-style models, MLLMs, LVLMs).',
    'diffusion': 'Diffusion and flow-matching models, including video diffusion.',
    'gan': 'Generative adversarial networks such as StyleGAN.',
    'gs3d': '3D Gaussian splatting, NeRFs and neural rendering.',
    'rl': 'Reinforcement learning, RLHF and preference optimization (e.g. DPO, GRPO).',
    'agents': 'LLM agents, tool use and multi-agent systems.',
    'foundation': 'Foundation models and large-scale or self-supervised pretraining.',
}


def pct(n, d):
    return round(100.0 * n / d, 2) if d else None


def dec_of(p):
    d = p.get('decision')
    if d == 'accepted':
        return p.get('accept_type') if p.get('accept_type') in ACCEPTED else 'poster'
    return d if d in ('reject', 'withdrawn', 'desk_rejected', 'pending') else 'pending'


def clean(s):
    return re.sub(r'\s+', ' ', s or '').strip()


def clause_text(cl, sig_names):
    parts = [sig_names.get(s, s) for s in cl.get('all', [])]
    t = ' AND '.join(parts)
    if cl.get('any'):
        t += ' AND any of (' + ', '.join(sig_names.get(s, s) for s in cl['any']) + ')'
    if cl.get('none'):
        t += ' AND NOT (' + ', '.join(sig_names.get(s, s) for s in cl['none']) + ')'
    if cl.get('field') == 'title':
        t += ' [in the title]'
    if cl.get('defer_to'):
        t += ' [abstract-only matches skipped if already ' + '/'.join(cl['defer_to']) + ']'
    return t


def main():
    rules = json.load(open(os.path.join(HERE, 'rules.json'), encoding='utf-8'))
    mstats = json.load(open(os.path.join(W, 'match_stats.json')))
    cands = {}
    with open(os.path.join(W, 'candidates.jsonl'), encoding='utf-8') as f:
        for line in f:
            r = json.loads(line)
            cands[r['id'] + ':' + str(r['year'])] = r

    totals = {str(y): {'all': 0, 'accepted': 0, 'scored': 0} for y in YEARS}
    papers = []
    with open(os.path.join(W, 'corpus.jsonl'), encoding='utf-8') as f:
        for line in f:
            p = json.loads(line)
            y = str(p['year'])
            dec = dec_of(p)
            t = totals[y]
            t['all'] += 1
            t['accepted'] += dec in ACCEPTED
            t['scored'] += bool(p.get('n_ratings'))
            c = cands.get(p['id'] + ':' + y)
            if not c:
                continue
            sc = p.get('mean_score')
            papers.append({'id': p['id'], 'y': p['year'], 't': clean(p['title']), 'a': clean(p.get('abstract')),
                           'dec': dec, 'sc': round(sc, 2) if isinstance(sc, (int, float)) else None,
                           'nr': p.get('n_ratings') or 0, 'ar': c['areas'], 'me': c['methods'],
                           'ev': clean(c['ev'])[:260], 'mf': c['mf'], 'url': p.get('forum_url')})
    totals['2027']['accepted'] = None
    papers.sort(key=lambda p: (-p['y'], p['t'].lower()))

    method_ids = [m['id'] for m in rules['methods']]
    by_year = {}
    for y in YEARS:
        ys = str(y)
        fp = [p for p in papers if p['y'] == y]
        fa = [p for p in fp if p['dec'] in ACCEPTED]
        by_year[ys] = {
            'field': len(fp),
            'field_accepted': len(fa) if y in ACC_YEARS else None,
            'areas': {a: sum(a in p['ar'] for p in fp) for a, _, _ in AREAS},
            'areas_accepted': {a: sum(a in p['ar'] for p in fa) for a, _, _ in AREAS} if y in ACC_YEARS else None,
            'methods': {m: sum(m in p['me'] for p in fp) for m in method_ids},
            'methods_all_iclr': {m: mstats[ys]['methods_all_iclr'].get(m, 0) for m in method_ids},
        }

    # ---------- findings (templated; numbers from stats) ----------
    def series(num_fn, den_fn, years=YEARS):
        return [{'year': y, 'value': pct(num_fn(y), den_fn(y)), 'num': num_fn(y), 'den': den_fn(y)} for y in years]

    allc = lambda y: totals[str(y)]['all']
    field = lambda y: by_year[str(y)]['field']
    findings = []
    s = series(field, allc)
    findings.append({'id': 'field_share', 'metric': 'share', 'series': s,
                     'headline': f"Face and deepfake papers: {s[0]['value']}% of ICLR submissions in 2024, "
                                 f"{s[-1]['value']}% in 2027",
                     'lead': f"{s[0]['num']} of {s[0]['den']:,} submissions in 2024 and {s[-1]['num']} of "
                             f"{s[-1]['den']:,} in 2027 match at least one of the five areas at ICLR."})

    def area_share(a):
        return series(lambda y: by_year[str(y)]['areas'][a], allc)

    elig = [a for a, _, _ in AREAS if all(by_year[str(y)]['areas'][a] >= 10 for y in (2026, 2027))]
    ch = {a: area_share(a)[3]['value'] - area_share(a)[2]['value'] for a in elig}
    if ch:
        up = max(ch, key=ch.get)
        s = area_share(up)
        findings.append({'id': 'area_up', 'metric': 'share', 'series': s,
                         'headline': f"{AREA_NAME[up]} grew the most from 2026 to 2027",
                         'lead': f"Its share of ICLR submissions went from {s[2]['value']}% ({s[2]['num']} papers) "
                                 f"to {s[3]['value']}% ({s[3]['num']} papers)."})
        dn = min(ch, key=ch.get)
        if dn != up and ch[dn] < 0:
            s = area_share(dn)
            findings.append({'id': 'area_down', 'metric': 'share', 'series': s,
                             'headline': f"{AREA_NAME[dn]} lost share from 2026 to 2027",
                             'lead': f"Its share of ICLR submissions went from {s[2]['value']}% ({s[2]['num']} "
                                     f"papers) to {s[3]['value']}% ({s[3]['num']} papers), although total ICLR "
                                     f"submissions roughly doubled."})
    if all(by_year[str(y)]['areas']['forensics'] >= 10 for y in YEARS):
        s = series(lambda y: by_year[str(y)]['areas']['forensics'], lambda y: 1)
        sh = area_share('forensics')
        for i, v in enumerate(s):
            v['value'] = v['num']
            v['den'] = sh[i]['den']
        findings.append({'id': 'forensics_count', 'metric': 'count', 'series': s,
                         'headline': f"Deepfake and synthetic-media forensics papers: {s[0]['num']} in 2024, "
                                     f"{s[-1]['num']} in 2027",
                         'lead': f"That is {sh[0]['value']}% and {sh[-1]['value']}% of all ICLR submissions in "
                                 f"those years."})
    vlm_f = lambda y: by_year[str(y)]['methods'].get('vlm', 0)
    vy = [y for y in YEARS if vlm_f(y) >= 10]
    if len(vy) >= 2 and vy == YEARS[YEARS.index(vy[0]):]:
        s = series(vlm_f, field, vy)
        alls = [pct(by_year[str(y)]['methods_all_iclr']['vlm'], allc(y)) for y in vy]
        findings.append({'id': 'mllm', 'metric': 'share', 'series': s,
                         'headline': f"Multimodal LLMs and VLMs appear in {s[-1]['value']}% of face and deepfake "
                                     f"papers in {vy[-1]}",
                         'lead': f"{s[0]['value']}% in {vy[0]} ({s[0]['num']} papers). Across all ICLR submissions "
                                 f"the share was {alls[0]}% in {vy[0]} and {alls[-1]}% in {vy[-1]}."})
    if all(by_year[str(y)]['field_accepted'] >= 10 for y in ACC_YEARS):
        s = series(lambda y: by_year[str(y)]['field_accepted'], field, ACC_YEARS)
        allr = [pct(totals[str(y)]['accepted'], allc(y)) for y in ACC_YEARS]
        findings.append({'id': 'acceptance', 'metric': 'share', 'series': s,
                         'headline': "Acceptance rate of face and deepfake papers vs all ICLR, 2024–2026",
                         'lead': f"Field papers: {', '.join(str(v['value']) + '%' for v in s)}. All ICLR "
                                 f"submissions: {', '.join(str(v) + '%' for v in allr)} (2024, 2025, 2026; "
                                 f"withdrawn papers count as not accepted)."})

    # ---------- rules for display ----------
    sig_names = {x['id']: x['name'] for x in rules['signals']}
    disp = []
    for x in rules['sense_filters']:
        disp.append({'kind': 'signal', 'id': x['id'], 'name': 'Ignored: ' + x['name'], 'pattern': x['pattern']})
    for x in rules['signals']:
        if x.get('role') != 'lens':
            disp.append({'kind': 'signal', 'id': x['id'], 'name': x['name'], 'pattern': x['pattern']})
    for a in rules['areas']:
        disp.append({'kind': 'area', 'id': a['id'], 'name': AREA_NAME[a['id']],
                     'pattern': ' OR '.join('(' + clause_text(c, sig_names) + ')' for c in a['clauses'])})
    for m in rules['methods']:
        disp.append({'kind': 'method', 'id': m['id'], 'name': m['name'], 'pattern': m['pattern']})

    ap = os.path.join(W, 'audit', 'audit_final.json')
    audit = json.load(open(ap)) if os.path.exists(ap) else {'sample_n': 0, 'in_scope': 0, 'borderline': 0,
                                                            'out_of_scope': 0, 'note': 'not audited'}
    audit = {k: audit[k] for k in ('sample_n', 'in_scope', 'borderline', 'out_of_scope', 'note')}

    FD = {
        'meta': {'title': 'Face & Deepfake Trends at ICLR 2024–2027',
                 'pin': '03f0be82091af98090996193650af37c3951d11a', 'pin_date': '2026-12-12',
                 'built': datetime.date.today().isoformat(), 'years': YEARS, 'accepted_years': ACC_YEARS},
        'totals': totals,
        'areas': [{'id': a, 'name': n, 'desc': d} for a, n, d in AREAS],
        'methods': [{'id': m['id'], 'name': m['name'], 'desc': METHOD_DESC.get(m['id'], '')} for m in rules['methods']],
        'rules': disp,
        'papers': papers,
        'stats': {'by_year': by_year},
        'findings': findings,
        'audit': audit,
    }
    os.makedirs(DATA, exist_ok=True)
    js = 'window.FD=' + json.dumps(FD, ensure_ascii=False, separators=(',', ':')) + ';\n'
    with open(os.path.join(DATA, 'data.js'), 'w', encoding='utf-8') as f:
        f.write(js)
    with open(os.path.join(DATA, 'papers.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['id', 'year', 'title', 'decision', 'mean_score', 'n_ratings', 'areas', 'methods', 'url'])
        for p in papers:
            w.writerow([p['id'], p['y'], p['t'], p['dec'], '' if p['sc'] is None else p['sc'], p['nr'],
                        ';'.join(p['ar']), ';'.join(p['me']), p['url']])
    print('papers', len(papers), 'data.js bytes', len(js.encode()))
    for y in YEARS:
        print(y, by_year[str(y)]['field'], by_year[str(y)]['areas'])
    for x in findings:
        print('-', x['headline'], '|', x['lead'])


if __name__ == '__main__':
    main()
