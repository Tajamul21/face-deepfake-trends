"""Apply rules.json to the ICLR corpus.

Input : ../../work/corpus.jsonl  (one ICLR main-track submission per line)
Output: ../../work/candidates.jsonl (papers in at least one area)
        ../../work/match_stats.json  (per-year counts, incl. method counts over all ICLR)

Matching (see rules.json["matching"]): lower-case, hyphens/slashes -> spaces; sense filters blank out
non-face senses of "face"; signals are word-bounded regexes; an area fires if any of its clauses fires.
Stdlib only:  python3 -I 02_match.py
"""
import json
import os
import re
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
CORPUS = os.path.join(ROOT, 'work', 'corpus.jsonl')
OUT = os.path.join(ROOT, 'work', 'candidates.jsonl')
STATS = os.path.join(ROOT, 'work', 'match_stats.json')
RULES = os.path.join(HERE, 'rules.json')

AREA_ORDER = ['recog', 'analysis', 'forensics', 'security', 'gen']
_HY = re.compile(r"[\u2010-\u2015\u2212_/\-]")
_WS = re.compile(r"\s+")


def normalize(s):
    s = (s or '').lower().replace('\u2019', "'")
    return _WS.sub(' ', _HY.sub(' ', s)).strip()


def wrap(p):
    return re.compile(r'(?<![a-z0-9])(?:' + p + r')(?![a-z0-9])', re.I)


class Rules:
    def __init__(self, path):
        d = json.load(open(path, encoding='utf-8'))
        self.doc = d
        self.sense = [wrap(s['pattern']) for s in d['sense_filters']]
        self.signals = {s['id']: wrap(s['pattern']) for s in d['signals']}
        self.methods = {m['id']: wrap(m['pattern']) for m in d['methods']}
        self.areas = {a['id']: a for a in d['areas']}
        # optional paper-level exclusions: list of {pattern, areas}
        self.excl = [(wrap(e['pattern']), set(e.get('areas', AREA_ORDER)), e.get('field', 'any'))
                     for e in d.get('paper_exclusions', [])]

    def filtered(self, text):
        t = normalize(text)
        for rx in self.sense:
            t = rx.sub(' | ', t)
        return t

    def match(self, title, abstract):
        tt, ta = self.filtered(title), self.filtered(abstract)
        hits = {}
        for sid, rx in self.signals.items():
            ht = [m.group(0) for m in rx.finditer(tt)]
            ha = [m.group(0) for m in rx.finditer(ta)]
            if ht or ha:
                hits[sid] = (ht, ha)
        # methods are matched on raw normalized text (no sense filters needed)
        nt, na = normalize(title), normalize(abstract)
        meth = sorted(mid for mid, rx in self.methods.items() if rx.search(nt) or rx.search(na))

        def has(sid, where='any'):
            if sid.startswith('method:'):
                return sid[7:] in meth
            h = hits.get(sid)
            if not h:
                return False
            return bool(h[0]) if where == 'title' else bool(h[0] or h[1])

        def clause(cl, so_far):
            field = cl.get('field', 'any')
            for s in cl.get('all', []):
                if not has(s, 'title' if field == 'title' else 'any'):
                    return None
            if cl.get('any') and not any(has(s) for s in cl['any']):
                return None
            for s in cl.get('none', []):
                if has(s):
                    return None
            in_title = all(has(s, 'title') for s in cl.get('all', [])) and \
                (not cl.get('any') or any(has(s, 'title') for s in cl['any']))
            mf = 'title' if in_title else 'abstract'
            if mf == 'abstract' and cl.get('defer_to') and any(a in so_far for a in cl['defer_to']):
                return None
            terms = []
            n_abs = 0
            for s in cl.get('all', []) + cl.get('any', []):
                h = hits.get(s)
                if h:
                    terms += h[0] + h[1]
                    n_abs += len(h[1])
            if mf == 'abstract' and n_abs < 2:   # weak abstract-only match (precision fix)
                return None
            return mf, terms

        areas = {}
        for aid in AREA_ORDER:
            best = None
            for cl in self.areas[aid]['clauses']:
                r = clause(cl, areas)
                if r and (best is None or (r[0] == 'title' and best[0] != 'title')):
                    best = r
            if best:
                areas[aid] = best
        for rx, ars, field in self.excl:
            if rx.search(tt) or (field == 'any' and rx.search(ta)):
                for a in ars:
                    areas.pop(a, None)
        return areas, meth


def evidence(title, abstract, terms, width=90):
    nt = normalize(title)
    for term in terms:
        if term and term.lower() in nt:
            return title.strip(), 'title'
    na = normalize(abstract)
    for term in terms:
        i = na.find(term.lower()) if term else -1
        if i >= 0:
            s, e = max(0, i - width), min(len(na), i + len(term) + width)
            return ('...' if s else '') + na[s:e] + ('...' if e < len(na) else ''), 'abstract'
    return '', 'abstract'


def main():
    R = Rules(RULES)
    n_all = Counter()
    meth_all = defaultdict(Counter)
    n_field = Counter()
    area_n = defaultdict(Counter)
    out = []
    with open(CORPUS, encoding='utf-8') as f:
        for line in f:
            p = json.loads(line)
            y = p['year']
            n_all[y] += 1
            areas, meth = R.match(p.get('title', ''), p.get('abstract', ''))
            for m in meth:
                meth_all[y][m] += 1
            if not areas:
                continue
            n_field[y] += 1
            order = sorted(areas, key=lambda a: (areas[a][0] != 'title', AREA_ORDER.index(a)))
            for a in areas:
                area_n[y][a] += 1
            terms = []
            for a in order:
                terms += areas[a][1]
            ev, mf = evidence(p.get('title', ''), p.get('abstract', ''), terms)
            out.append({'id': p['id'], 'year': y, 'areas': [a for a in AREA_ORDER if a in areas],
                        'mf': mf, 'ev': ev, 'terms': sorted(set(t.lower() for t in terms))[:8],
                        'methods': meth})
    with open(OUT, 'w', encoding='utf-8') as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    stats = {str(y): {'all': n_all[y], 'field': n_field[y], 'areas': dict(area_n[y]),
                      'methods_all_iclr': dict(meth_all[y])} for y in sorted(n_all)}
    json.dump(stats, open(STATS, 'w'), indent=1)
    for y in sorted(n_all):
        print(y, n_all[y], n_field[y], f'{100 * n_field[y] / n_all[y]:.2f}%', dict(area_n[y]))


if __name__ == '__main__':
    main()
