#!/usr/bin/env python3
"""Build the ICLR 2024-2027 main-track corpus from the pinned Paper Copilot files.

Input   <raw>/iclr2024.json ... iclr2027.json, checked against <raw>/MANIFEST.json
        (written by 00_fetch_sources.py); <script dir>/official_counts.json (optional).
Output  <work>/corpus.jsonl       one JSON object per ICLR main-track submission
        <work>/corpus_stats.json  per-year counts, score scales, mean-score histograms,
                                  cleaning counts and a comparison with official ICLR numbers

Rules
- One row per (year, OpenReview forum id). Repeated rows in the source are dropped (first kept).
- Only track == "main": workshop papers are excluded; withdrawn and desk-rejected papers are kept.
- decision: accepted (accept_type: oral / spotlight / poster / accept), reject, withdrawn,
  desk_rejected, or pending (reviews are public but no decision has been made yet, e.g. 2027).
- ratings: the public overall review ratings (source field "rating", ';'-separated) as floats;
  mean_score is their unrounded arithmetic mean (null when there is no rating); n_ratings counts them.
  Rating scales differ by year: compare scores within a year, not across years.
- Text: complete HTML character references are decoded; line-break hyphens that PDF copy-paste
  turned into U+0002 are repaired (the word is re-joined or a hyphen restored, whichever form is
  more common in the corpus); other control and zero-width characters are dropped and runs of
  whitespace collapsed. In abstracts and TL;DRs, links (bare URLs, Markdown and LaTeX links,
  code-hosting and project-page domains) become "[link removed]" (descriptive link text is kept)
  and e-mail addresses become "[email removed]". Titles and keywords keep their wording.

Usage (from the project root):
  python3 -I site/pipeline/01_build_corpus.py
  python3 -I site/pipeline/01_build_corpus.py --raw RAW_DIR --work WORK_DIR

Standard library only. Default folders are relative to this script: <script dir>/../../raw and
<script dir>/../../work.
"""
import argparse
import collections
import datetime as dt
import hashlib
import html
import json
import os
import re
import sys
from fractions import Fraction

YEARS = (2024, 2025, 2026, 2027)
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_RAW = os.path.normpath(os.path.join(SCRIPT_DIR, "..", "..", "raw"))
DEFAULT_WORK = os.path.normpath(os.path.join(SCRIPT_DIR, "..", "..", "work"))
DEFAULT_OFFICIAL = os.path.join(SCRIPT_DIR, "official_counts.json")
FORUM_URL = "https://openreview.net/forum?id={}"
LINK_MARK = "[link removed]"
EMAIL_MARK = "[email removed]"

# Raw Paper Copilot status -> (decision, accept_type). Matched case-insensitively.
STATUS_MAP = {
    "oral": ("accepted", "oral"),
    "accept (oral)": ("accepted", "oral"),
    "spotlight": ("accepted", "spotlight"),
    "accept (spotlight)": ("accepted", "spotlight"),
    "poster": ("accepted", "poster"),
    "accept (poster)": ("accepted", "poster"),
    "accept": ("accepted", "accept"),
    "reject": ("reject", None),
    "withdraw": ("withdrawn", None),
    "withdrawn": ("withdrawn", None),
    "desk reject": ("desk_rejected", None),
    "desk rejected": ("desk_rejected", None),
    "active": ("pending", None),
}
DECISIONS = ("accepted", "reject", "withdrawn", "desk_rejected", "pending")
ACCEPT_TYPES = ("oral", "spotlight", "poster", "accept")

# ----------------------------------------------------------------------------------------------
# Text normalisation
# ----------------------------------------------------------------------------------------------
ENTITY_RE = re.compile(r"&(?:#[0-9]{1,7}|#[xX][0-9a-fA-F]{1,6}|[A-Za-z][A-Za-z0-9]{1,31});")
INVISIBLE_RE = re.compile("[\u00ad\u200b\u200c\u200d\u2060\ufeff]")
CONTROL_RE = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]")
WORD_RE = re.compile(r"[^\W\d_]+")
HYPHENATED_RE = re.compile(r"[^\W\d_]+(?:-[^\W\d_]+)+")
SOFT_HYPHEN_RE = re.compile(r"([^\W\d_]+)\x02([^\W\d_]+)")


def decode_entities(text, counts):
    """Decode complete character references such as '&mdash;' or '&#x20;' (never bare '&not')."""
    def repl(m):
        out = html.unescape(m.group(0))
        if out != m.group(0):
            counts["entities_decoded"] += 1
        return out
    return ENTITY_RE.sub(repl, text) if "&" in text else text


class Vocabulary:
    """Word and hyphenated-pair frequencies, used to repair U+0002 line-break hyphens."""

    def __init__(self):
        self.words = collections.Counter()
        self.pairs = collections.Counter()

    def add(self, text):
        low = text.lower()
        self.words.update(WORD_RE.findall(low))
        for compound in HYPHENATED_RE.findall(low):
            parts = compound.split("-")
            self.pairs.update(a + "-" + b for a, b in zip(parts, parts[1:]))


def repair_soft_hyphens(text, vocab, counts):
    """'lan\\x02guage' -> 'language'; 'super\\x02resolution' -> 'super-resolution'."""
    if "\x02" not in text:
        return text

    def repl(m):
        left, right = m.group(1), m.group(2)
        joined = vocab.words[(left + right).lower()]
        hyphen = vocab.pairs[left.lower() + "-" + right.lower()]
        if joined > hyphen or (joined == hyphen and right[0].islower()):
            counts["soft_hyphens_joined"] += 1
            return left + right
        counts["soft_hyphens_hyphenated"] += 1
        return left + "-" + right

    text = SOFT_HYPHEN_RE.sub(repl, text)
    rest = text.count("\x02")
    if rest:
        counts["soft_hyphens_dropped"] += rest
        text = text.replace("\x02", "")
    return text


def tidy(text, vocab, counts):
    """Entities, soft hyphens, invisible/control characters and whitespace (no link removal)."""
    text = decode_entities(text, counts)
    text = repair_soft_hyphens(text, vocab, counts)
    text, n = INVISIBLE_RE.subn("", text)
    counts["invisible_chars_removed"] += n
    text, n = CONTROL_RE.subn(" ", text)
    counts["control_chars_replaced"] += n
    return " ".join(text.split())


# --- links and e-mail addresses ----------------------------------------------------------------
_URL_CHAR = r"[^\s<>\"'{}\[\]]"
_SCHEME = r"(?:https?|ftp)\s?\\?:?\s?//"  # also broken forms seen in the data: "https: //", "http//", "https\\://"
_TLDS = (r"(?:com|org|net|edu|gov|io|ai|dev|app|science|co|me|info|xyz|site|page|cc|tech|cn|uk|de|fr|"
         r"jp|kr|ch|ca|au|in|eu|us|sg|hk|tw|nl|it|es|se|il|ru|br)")
_LINK_HOSTS = (r"github\.com|gitlab\.com|bitbucket\.org|huggingface\.co|hf\.co|anonymous\.4open\.science|"
               r"sites\.google\.com|drive\.google\.com|docs\.google\.com|colab\.research\.google\.com|"
               r"zenodo\.org|figshare\.com|osf\.io|kaggle\.com|dropbox\.com|youtube\.com|youtu\.be|"
               r"tinyurl\.com|bit\.ly|arxiv\.org|doi\.org|openreview\.net|paperswithcode\.com|"
               r"(?:[a-z0-9-]+\.)+(?:github\.io|gitlab\.io|pages\.dev|hf\.space|netlify\.app|vercel\.app|"
               r"readthedocs\.io|streamlit\.app|notion\.site)")

MD_LINK_RE = re.compile(r"\[((?:[^\[\]\n]|\[[^\[\]\n]*\]){0,300})\]\(\s*<?([^()\s<>]+(?:\([^()\s<>]*\)[^()\s<>]*)*)>?\s*\)")
HREF_RE = re.compile(r"\\href\s*\{([^{}]*)\}\s*\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}")
URL_CMD_RE = re.compile(r"\\(?:url|nolinkurl)\s*\{[^{}]*\}")
ANGLE_RE = re.compile(r"<\s*(?:" + _SCHEME + r"|www\.)[^<>\s]*\s*>", re.I)
SCHEME_URL_RE = re.compile(_SCHEME + _URL_CHAR + "*", re.I)
WWW_RE = re.compile(r"(?<![\w./@-])www\.[A-Za-z0-9-]+\." + _URL_CHAR + "+")  # lower-case only: "WWW.Serve" is a name
HOST_RE = re.compile(r"(?<![\w./@-])(?:[a-z0-9-]+\.)*(?:" + _LINK_HOSTS + r")\b(?:/" + _URL_CHAR + "*)?", re.I)
PATH_URL_RE = re.compile(r"(?<![\w./@-])(?:[a-z0-9-]+\.)+" + _TLDS + r"/" + _URL_CHAR + "*", re.I)
DOMAIN_ONLY_RE = re.compile(r"(?:[a-z0-9-]+\.)+" + _TLDS + r"/?", re.I)
EMAIL_RE = re.compile(r"(?<![\w.+-])(?:mailto:)?[A-Za-z0-9][A-Za-z0-9._%+-]*@(?:[A-Za-z0-9-]+\.)+" + _TLDS + r"\b")
EMAIL_GROUP_RE = re.compile(r"\{[^{}]{1,200}\}\s*@(?:[A-Za-z0-9-]+\.)+" + _TLDS + r"\b")
URLISH_RE = re.compile(r"(?:" + _SCHEME + r"|www\.|mailto:)", re.I)
GENERIC_ANCHOR_RE = re.compile(r"(?:(?:click|see|visit|at|this|the|our|an?|anonymous|official|project|code|github)\s+)*"
                               r"(?:https?\s+)?(?:url|urls|link|links|here|code|codes|repo|repository|github|website|"
                               r"webpage|page|homepage|project page|demo|demos)", re.I)
LATEX_COLOR_RE = re.compile(r"\\(?:textcolor|color)\s*\{[^{}]*\}")
LATEX_CMD_RE = re.compile(r"\\[A-Za-z]+\*?")
# A lower-case domain right after "at", "on", "from", "via", "visit", "see", ":" or "(" is a link
# ("available at tbench.ai"); capitalised names such as "Character.AI" or "Agar.io" are kept.
DOMAIN_MENTION_RE = re.compile(r"(?:(?<=\bat )|(?<=\bon )|(?<=\bfrom )|(?<=\bvia )|(?<=\bvisit )|(?<=\bsee )|"
                               r"(?<=: )|(?<=:)|(?<=\())(?:[a-z0-9-]+\.)+" + _TLDS + r"(?![\w-]|\.[A-Za-z0-9])")
# Wrappers left around a link when the source has unbalanced brackets, e.g. "\href{[link removed]}".
LEFTOVER_RES = (
    re.compile(r"\\href\s*\{\s*" + re.escape(LINK_MARK) + r"\s*\}?(?:\s*\{[^{}]*\}?)?"),
    re.compile(r"\\(?:url|nolinkurl)\s*\{\s*" + re.escape(LINK_MARK) + r"\s*\}?"),
)
MD_LEFTOVER_RE = re.compile(r"\]\(\s*" + re.escape(LINK_MARK) + r"\s*\)?")
MARK_RUN_RE = re.compile(re.escape(LINK_MARK) + r"(?:\s*[,;/|&+]?\s*" + re.escape(LINK_MARK) + r")+")
# Every pattern above needs one of these; texts without them are skipped (speed only).
LINK_HINT_RE = re.compile(r"://|www\.|\\href|\\url|\\nolinkurl|\]\(|@|\.[A-Za-z]{2,}")


def _looks_like_link(target):
    return bool(URLISH_RE.match(target) or HOST_RE.match(target) or PATH_URL_RE.match(target)
                or DOMAIN_ONLY_RE.fullmatch(target))


def _anchor_text(text):
    """Descriptive link text to keep, or None when the text is itself a URL or just 'here'/'link'."""
    t = LATEX_CMD_RE.sub(" ", LATEX_COLOR_RE.sub(" ", text)).replace("{", " ").replace("}", " ")
    t = " ".join(t.split()).strip(" *_`~.,:;[]")
    if (not t or GENERIC_ANCHOR_RE.fullmatch(t) or URLISH_RE.search(t) or HOST_RE.search(t)
            or PATH_URL_RE.search(t) or DOMAIN_ONLY_RE.fullmatch(t)):
        return None
    return t


def _split_trailing(url):
    """Separate sentence punctuation (and unbalanced closing brackets) from the end of a bare URL."""
    tail = ""
    while url:
        ch = url[-1]
        if ch in ".,;:!?*`~" or (ch == ")" and url.count("(") < url.count(")")):
            tail = ch + tail
            url = url[:-1]
        else:
            break
    return url, tail


def remove_links(text, counts):
    """Replace links and e-mail addresses; returns (text, number removed)."""
    if not LINK_HINT_RE.search(text):
        return text, 0
    removed = 0

    def md(m):
        nonlocal removed
        if not _looks_like_link(m.group(2)):
            return m.group(0)
        removed += 1
        return _anchor_text(m.group(1)) or LINK_MARK

    def href(m):
        nonlocal removed
        removed += 1
        return _anchor_text(m.group(2)) or LINK_MARK

    def mark(m):
        nonlocal removed
        removed += 1
        return LINK_MARK

    def email(m):
        nonlocal removed
        removed += 1
        counts["emails_removed"] += 1
        return EMAIL_MARK

    def bare(m):
        nonlocal removed
        removed += 1
        return LINK_MARK + _split_trailing(m.group(0))[1]

    text = MD_LINK_RE.sub(md, text)
    text = HREF_RE.sub(href, text)
    text = URL_CMD_RE.sub(mark, text)
    text = ANGLE_RE.sub(mark, text)
    text = EMAIL_GROUP_RE.sub(email, text)
    text = EMAIL_RE.sub(email, text)
    for rx in (SCHEME_URL_RE, WWW_RE, HOST_RE, PATH_URL_RE, DOMAIN_MENTION_RE):
        text = rx.sub(bare, text)
    for rx in LEFTOVER_RES:
        text = rx.sub(LINK_MARK, text)
    text = MD_LEFTOVER_RE.sub(" " + LINK_MARK, text)
    text = MARK_RUN_RE.sub(LINK_MARK, text)
    counts["links_removed"] += removed
    return text, removed


def clean_text(text, vocab, counts, links=False):
    text = tidy(text or "", vocab, counts)
    removed = 0
    if links and text:
        text, removed = remove_links(text, counts)
        text = " ".join(text.split())
    return text, removed


# ----------------------------------------------------------------------------------------------
# Input
# ----------------------------------------------------------------------------------------------
def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_manifest(raw_dir, verify):
    path = os.path.join(raw_dir, "MANIFEST.json")
    if not os.path.exists(path):
        sys.exit(f"missing {path}: run 00_fetch_sources.py first")
    with open(path, encoding="utf-8") as fh:
        manifest = json.load(fh)
    by_year = {entry["year"]: entry for entry in manifest["files"]}
    for year in YEARS:
        if year not in by_year:
            sys.exit(f"MANIFEST.json has no entry for {year}")
        if verify:
            actual = sha256_of(os.path.join(raw_dir, by_year[year]["file"]))
            if actual != by_year[year]["sha256"]:
                sys.exit(f"{by_year[year]['file']}: sha256 {actual} differs from MANIFEST.json; re-run 00_fetch_sources.py")
    return manifest, by_year


SLIM_FIELDS = ("id", "title", "abstract", "keywords", "primary_area", "tldr", "status", "rating", "rating_avg")


def read_year(raw_dir, name):
    """Main-track rows of one year, de-duplicated by forum id, keeping only the fields we use."""
    with open(os.path.join(raw_dir, name), encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, list):
        sys.exit(f"{name}: expected a JSON list")
    info = {"raw_rows": len(data), "tracks": collections.Counter(), "duplicate_rows": 0,
            "duplicate_rows_differing": 0}
    rows, first = {}, {}
    for rec in data:
        track = rec.get("track", "")
        info["tracks"][track] += 1
        if track != "main":
            continue
        pid = rec.get("id") or rec.get("openreview_forum")
        if not pid:
            sys.exit(f"{name}: a main-track row has no id")
        digest = hashlib.sha256(json.dumps(rec, sort_keys=True).encode("utf-8")).hexdigest()
        if pid in rows:
            info["duplicate_rows"] += 1
            if digest != first[pid]:
                info["duplicate_rows_differing"] += 1
            continue
        first[pid] = digest
        rows[pid] = {k: rec.get(k) for k in SLIM_FIELDS}
    info["tracks"] = dict(info["tracks"])
    return rows, info


def parse_ratings(value, counts):
    ratings = []
    for token in (value or "").split(";"):
        token = token.strip()
        if not token:
            continue
        try:
            ratings.append(float(token))
        except ValueError:
            counts["unparsed_rating_tokens"] += 1
    return ratings


def as_number(x):
    """6.0 -> 6 for tidy JSON scale lists; keep fractional values as floats."""
    return int(x) if float(x).is_integer() else x


# ----------------------------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--raw", default=DEFAULT_RAW, help="folder with iclrYYYY.json and MANIFEST.json")
    ap.add_argument("--work", default=DEFAULT_WORK, help="output folder for corpus.jsonl and corpus_stats.json")
    ap.add_argument("--official", default=DEFAULT_OFFICIAL, help="official ICLR counts used for the comparison")
    ap.add_argument("--no-verify", action="store_true", help="skip the sha256 check against MANIFEST.json")
    args = ap.parse_args()

    manifest, files = load_manifest(args.raw, verify=not args.no_verify)

    # Pass 1: read the four files (main track only) and build the vocabulary for hyphen repair.
    vocab, years_rows, years_info = Vocabulary(), {}, {}
    for year in YEARS:
        rows, info = read_year(args.raw, files[year]["file"])
        years_rows[year], years_info[year] = rows, info
        scratch = collections.Counter()
        for rec in rows.values():
            for field in ("title", "abstract", "tldr", "keywords"):
                if rec.get(field):
                    vocab.add(decode_entities(rec[field], scratch))

    # Pass 2: build the corpus rows.
    os.makedirs(args.work, exist_ok=True)
    corpus_path = os.path.join(args.work, "corpus.jsonl")
    stats_years = {}
    unknown_status = collections.Counter()
    tmp_path = corpus_path + ".part"
    with open(tmp_path, "w", encoding="utf-8") as out:
        for year in YEARS:
            rows, info = years_rows[year], years_info[year]
            counts = collections.Counter()
            decision_counts = collections.Counter()
            accept_type_counts = collections.Counter()
            status_counts = collections.Counter()
            scored_by_decision = collections.Counter()
            rating_values = collections.Counter()
            n_ratings_hist = collections.Counter()
            mean_all, mean_acc = collections.Counter(), collections.Counter()
            reviews = scored = 0
            empty_abs = wordless_abs = short_abs = abs_with_links = tldr_present = 0
            avg_mismatch = 0
            for pid in sorted(rows):
                rec = rows[pid]
                status = (rec.get("status") or "").strip()
                status_counts[status] += 1
                mapped = STATUS_MAP.get(status.lower())
                if mapped is None:
                    unknown_status[(year, status)] += 1
                    continue
                decision, accept_type = mapped
                decision_counts[decision] += 1
                if accept_type:
                    accept_type_counts[accept_type] += 1

                title, _ = clean_text(rec.get("title"), vocab, counts)
                raw_abstract = rec.get("abstract") or ""
                abstract, n_abs_links = clean_text(raw_abstract, vocab, counts, links=True)
                tldr, n_tldr_links = clean_text(rec.get("tldr"), vocab, counts, links=True)
                keywords = []
                for kw in (rec.get("keywords") or "").split(";"):
                    kw, _ = clean_text(kw, vocab, counts)
                    if kw:
                        keywords.append(kw)
                primary_area = " ".join((rec.get("primary_area") or "").split()) or None

                ratings = parse_ratings(rec.get("rating"), counts)
                n = len(ratings)
                mean = float(Fraction(sum(Fraction(r) for r in ratings), n)) if n else None
                if n:
                    scored += 1
                    reviews += n
                    scored_by_decision[decision] += 1
                    rating_values.update(ratings)
                    exact = Fraction(sum(Fraction(r) for r in ratings), n)
                    mean_all[exact] += 1
                    if decision == "accepted":
                        mean_acc[exact] += 1
                    avg = rec.get("rating_avg")
                    if isinstance(avg, list) and avg and abs(float(avg[0]) - mean) > 1e-9:
                        avg_mismatch += 1
                n_ratings_hist[n] += 1

                if not raw_abstract.strip():
                    empty_abs += 1
                letters = abstract.replace(LINK_MARK, "").replace(EMAIL_MARK, "")
                if not WORD_RE.search(letters):
                    wordless_abs += 1
                if len(abstract) < 100:
                    short_abs += 1
                if n_abs_links:
                    abs_with_links += 1
                if tldr:
                    tldr_present += 1

                row = {
                    "id": pid,
                    "year": year,
                    "title": title,
                    "abstract": abstract,
                    "keywords": keywords,
                    "primary_area": primary_area,
                    "tldr": tldr or None,
                    "status": status,
                    "decision": decision,
                    "accept_type": accept_type,
                    "ratings": ratings,
                    "mean_score": mean,
                    "n_ratings": n,
                    "forum_url": FORUM_URL.format(pid),
                    "links_removed": n_abs_links + n_tldr_links,
                }
                out.write(json.dumps(row, ensure_ascii=False) + "\n")

            total = sum(decision_counts.values())
            stats_years[str(year)] = {
                "file": files[year]["file"],
                "sha256": files[year]["sha256"],
                "raw_rows": info["raw_rows"],
                "raw_tracks": info["tracks"],
                "excluded_non_main_rows": info["raw_rows"] - sum(v for k, v in info["tracks"].items() if k == "main"),
                "duplicate_rows_dropped": info["duplicate_rows"],
                "duplicate_rows_differing": info["duplicate_rows_differing"],
                "total": total,
                "status_counts": dict(sorted(status_counts.items(), key=lambda kv: -kv[1])),
                "decision_counts": {d: decision_counts.get(d, 0) for d in DECISIONS},
                "accept_type_counts": {t: accept_type_counts.get(t, 0) for t in ACCEPT_TYPES if accept_type_counts.get(t)},
                "accepted": decision_counts.get("accepted", 0),
                "decisions_available": bool(decision_counts.get("accepted") or decision_counts.get("reject")),
                "scored": scored,
                "unscored": total - scored,
                "reviews": reviews,
                "scored_by_decision": {d: scored_by_decision.get(d, 0) for d in DECISIONS},
                "rating_values": [as_number(v) for v in sorted(rating_values)],
                "rating_value_counts": {str(as_number(v)): c for v, c in sorted(rating_values.items())},
                "n_ratings_hist": {str(k): v for k, v in sorted(n_ratings_hist.items())},
                "mean_hist_all": [[float(m), c] for m, c in sorted(mean_all.items())],
                "mean_hist_accepted": [[float(m), c] for m, c in sorted(mean_acc.items())],
                "rating_avg_mismatches": avg_mismatch,
                "empty_abstracts": empty_abs,
                "abstracts_without_words": wordless_abs,
                "short_abstracts_lt_100_chars": short_abs,
                "abstracts_with_links_removed": abs_with_links,
                "tldr_present": tldr_present,
                "cleaning": dict(sorted(counts.items())),
            }
            print(f"{year}: {total} papers ({decision_counts.get('accepted', 0)} accepted), "
                  f"{scored} scored, {reviews} reviews, scale {stats_years[str(year)]['rating_values']}")

    if unknown_status:
        os.remove(tmp_path)
        sys.exit("unknown status values (add them to STATUS_MAP): "
                 + ", ".join(f"{y} {s!r} x{c}" for (y, s), c in sorted(unknown_status.items())))
    os.replace(tmp_path, corpus_path)

    # Comparison with official ICLR numbers (different definitions; see official_counts.json).
    official_cmp = {}
    if os.path.exists(args.official):
        with open(args.official, encoding="utf-8") as fh:
            official = json.load(fh)
        metric_map = {
            "submissions": lambda s: s["total"],
            "accepted": lambda s: s["accepted"],
            "orals": lambda s: s["accept_type_counts"].get("oral", 0),
            "desk_rejected": lambda s: s["decision_counts"]["desk_rejected"],
            "withdrawn": lambda s: s["decision_counts"]["withdrawn"],
            "rejected": lambda s: s["decision_counts"]["reject"],
            "decided": lambda s: s["decision_counts"]["accepted"] + s["decision_counts"]["reject"],
            "reviews": lambda s: s["reviews"],
        }
        for year, facts in sorted(official.get("years", {}).items()):
            if year not in stats_years:
                continue
            cmp_year = {}
            for metric, getter in metric_map.items():
                if isinstance(facts.get(metric), int):
                    ours = getter(stats_years[year])
                    cmp_year[metric] = {"official": facts[metric], "snapshot": ours, "difference": ours - facts[metric]}
            cmp_year["source_url"] = facts.get("source_url")
            official_cmp[year] = cmp_year

    decided = [y for y in YEARS if stats_years[str(y)]["decisions_available"]]
    stats = {
        "generated_by": "site/pipeline/01_build_corpus.py",
        "generated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": {
            "repository": manifest.get("source"),
            "pin": manifest.get("pin"),
            "pin_date": manifest.get("pin_date"),
            "browse_url": manifest.get("browse_url"),
        },
        "definitions": {
            "total": "ICLR main-track submissions in the snapshot, one per (year, OpenReview forum id); "
                     "withdrawn and desk-rejected papers included, workshop papers excluded",
            "scored": "papers with at least one public overall rating",
            "reviews": "number of public overall ratings",
            "mean_score": "unrounded arithmetic mean of a paper's public overall ratings",
            "mean_hist_all / mean_hist_accepted": "[exact mean score, number of papers], sorted by mean",
            "decisions_available": "false when the snapshot has no accept/reject decisions (pending year)",
            "empty_abstracts": "abstract field empty in the source",
            "abstracts_without_words": "cleaned abstract has no word at all, e.g. '-' or '...' (placeholder submissions)",
            "short_abstracts_lt_100_chars": "cleaned abstract shorter than 100 characters (mostly withdrawn placeholders)",
        },
        "years": stats_years,
        "totals": {
            "papers": sum(s["total"] for s in stats_years.values()),
            "accepted_by_year": {y: stats_years[str(y)]["accepted"] for y in decided},
            "accepted_total_decided_years": sum(stats_years[str(y)]["accepted"] for y in decided),
            "decided_years": decided,
            "accepted_total_2024_2026": sum(stats_years[str(y)]["accepted"] for y in (2024, 2025, 2026)),
            "reviews": sum(s["reviews"] for s in stats_years.values()),
        },
        "official_comparison": official_cmp,
    }
    with open(os.path.join(args.work, "corpus_stats.json"), "w", encoding="utf-8") as fh:
        json.dump(stats, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    print(f"wrote {corpus_path} ({stats['totals']['papers']} rows) and corpus_stats.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
