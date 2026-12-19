# Face & Deepfake Trends at ICLR 2024–2027

Which face-understanding and deepfake-detection topics grew or shrank among ICLR main-track submissions, 2024–2027.

- Site: https://tajamul21.github.io/face-deepfake-trends/
- Survey of the wider field: https://tajamul21.github.io/face-deepfake-trends/survey.html

The site is static (plain HTML, CSS and vanilla JavaScript with inline SVG charts; no external scripts, fonts or CDNs).
All numbers come from `data/data.js`; `data/papers.csv` lists every matched paper.

## Data sources and attribution

- **Paper Copilot paperlists** (github.com/papercopilot/paperlists), ICLR 2024–2027 files at the pinned commit
  `03f0be82091af98090996193650af37c3951d11a` (2026-12-12). Each file is checked against its hash in git.
- **OpenReview** public data (titles, abstracts, decisions, ratings); every paper links to its OpenReview forum page.

Corpus: 81,652 ICLR main-track submissions (7,404 / 11,672 / 19,814 / 42,762 for 2024–2027). Workshop papers are excluded;
withdrawn and desk-rejected submissions are kept. 2027 decisions were not yet public when the site was built.

## Method

- Five areas: face recognition & identity; facial analysis & understanding (incl. MLLM/VLM face understanding);
  face generation, editing & avatars; deepfake & synthetic-media forensics; face security, privacy & fairness.
- Papers are assigned to areas and method families by hand-written regular-expression rules over title and abstract
  (`pipeline/rules.json`), with sense filters for non-face uses of "face" (e.g. "Hugging Face", "in the face of").
  A paper matched only in its abstract needs at least two hits. A paper can belong to several areas.
- Audit: one reader checked the title and abstract of a fixed-seed random sample of 60 matched papers:
  53 in scope, 4 borderline, 3 out of scope. No recall audit was done.
- Share = field papers / all ICLR main-track papers of that year (or of accepted papers, in the accepted view).
- `survey.html` is a short, selective literature survey drafted with heavy help from AI agents; every reference was
  checked to exist, but individual summaries may contain errors.

## Rebuild

Scripts use the Python 3 standard library only; paths are relative to each script. They read and write
`../raw` and `../work` next to this repository folder (not committed).

```
python3 -I pipeline/00_fetch_sources.py      # download + verify pinned Paper Copilot files -> ../raw
python3 -I pipeline/01_build_corpus.py       # -> ../work/corpus.jsonl, corpus_stats.json
python3 -I pipeline/02_match.py              # rules.json -> ../work/candidates.jsonl, match_stats.json (~4 min)
python3 -I pipeline/03_build_site_data.py    # -> data/data.js, data/papers.csv
```

`pipeline/04_arxiv_counts.py` is an unfinished experiment and is not used by the site.

## Caveats

- Keyword rules miss papers that describe their topic in unusual words and catch some off-topic ones; treat
  numbers as approximate, especially small ones (face recognition has fewer than 10 matched papers per year in 2024–2026).
- ICLR submissions roughly doubled each year, so a rising count can still be a falling share. Charts label share and count separately.
- 2027 has submissions only; accepted-paper views cover 2024–2026.
- Paper Copilot and OpenReview data can change after the pinned date.

## Credit

The format is inspired by GeoAI Trends (https://humblegamer.github.io/geoai-trends/). No code or text was copied from it.

## License

To be decided by the owner.
