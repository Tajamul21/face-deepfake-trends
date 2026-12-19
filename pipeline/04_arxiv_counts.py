#!/usr/bin/env python3
"""External check: yearly arXiv paper counts for face-understanding and deepfake topics.

ICLR is only the machine-learning-venue slice of this field. This script builds a
reproducible arXiv series so ICLR trends can be compared with the wider field:

  * 23 topic queries spanning the five areas plus cross-cutting themes (multimodal LLMs);
  * one union query per area and one union over all topic queries;
  * yearly denominators: cat:cs.CV, audio/speech (cat:cs.SD OR cat:eess.AS), all of arXiv;
  * calendar years 2020-2026, by original submission date (submittedDate); 2026 is a
    partial year that ends at the newest submission in the index at fetch time;
  * a consistency check per topic query (sum of the yearly counts = one 2020-2026 query);
  * spot checks: titles sampled at evenly spaced positions of the date-sorted result list
    of selected queries, judged by hand in a separate labels file (precision is computed
    here from those labels).

How queries are written (verified against the API on 2026-12-18): every term is searched in
the title (ti:) and the abstract (abs:); the search engine stems words ("deepfakes" =
"deepfake", "detection" = "detect", "faces" = "facing" = "face"), treats hyphens as spaces
("AI-generated" = "AI generated") and supports trailing wildcards (detect* also matches
detector). A query is an AND of groups; a group is an OR of terms. The exact search_query
string of every request is written to the output.

The arXiv API asks for at most one request every 3 seconds; this script waits MIN_GAP
seconds between requests and backs off on errors. Raw responses are cached (one Atom XML
file per request) so the output can be rebuilt offline; --refresh fetches again.

Usage (from the project root):
  /usr/bin/python3 -I site/pipeline/04_arxiv_counts.py                  # fetch (cached) + write JSON
  /usr/bin/python3 -I site/pipeline/04_arxiv_counts.py --print-queries  # show query strings only
  /usr/bin/python3 -I site/pipeline/04_arxiv_counts.py --probe 2025     # counts for one year, no output

Standard library only. Default paths are relative to this script:
  cache  <script dir>/../../work/survey/arxiv_cache/counts/
  labels <script dir>/../../work/survey/arxiv_spotcheck_labels.json
  output <script dir>/../../work/survey/arxiv_counts.json
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.normpath(os.path.join(SCRIPT_DIR, "..", "..", "work"))
DEFAULT_CACHE = os.path.join(WORK, "survey", "arxiv_cache", "counts")
DEFAULT_LABELS = os.path.join(WORK, "survey", "arxiv_spotcheck_labels.json")
DEFAULT_OUT = os.path.join(WORK, "survey", "arxiv_counts.json")

API = "https://export.arxiv.org/api/query"
LISTING = "https://arxiv.org/list/{cat}/{year}?skip=0&show=25"   # yearly listing page (cross-check)
USER_AGENT = "Mozilla/5.0 (research script)"
YEARS = list(range(2020, 2027))
PARTIAL_YEAR = 2026
MIN_GAP = 3.2                       # seconds between requests (arXiv: at most 1 per 3 s)
MAX_GAP = 12.0                      # the gap grows after HTTP 429/503 and decays back to MIN_GAP
MAX_GET_URL = 4000                  # longer requests are sent as POST (GET gives HTTP 414)
BACKOFF = [15, 30, 60, 120, 240, 300]   # then 300 s per retry ...
MAX_WAIT = 3600                     # ... until this many seconds of waiting for one request
SPOT_YEAR = 2025                    # last complete calendar year
SPOT_CHUNKS = 4                     # sample positions per spot-checked query
SPOT_CHUNK_SIZE = 10                # titles per position

NS = {
    "a": "http://www.w3.org/2005/Atom",
    "os": "http://a9.com/-/spec/opensearch/1.1/",
    "arxiv": "http://arxiv.org/schemas/atom",
}

AREAS = {
    1: "Face recognition & identity",
    2: "Facial analysis & understanding",
    3: "Face generation, editing & avatars",
    4: "Deepfake & synthetic-media forensics",
    5: "Face security, privacy & fairness",
}

# Shared term lists -----------------------------------------------------------------------
FR = ["face recognition", "facial recognition", "face verification", "face identification"]
DETECT = ["detect*", "forensic*"]
MLLM = ["large language model", "LLM", "MLLM", "LVLM", "VLM", "vision-language model",
        "multimodal language model", "GPT-4V", "GPT-4o"]
FACE_CONTEXT = ["facial", "face recognition", "face verification", "face image", "human face",
                "face understanding", "face perception", "face analysis", "face attribute",
                "face video"]
FORENSIC_CONTEXT = ["deepfake", "deep fake", "face forgery", "facial forgery", "forgery detection",
                    "forgery localization", "fake image", "fake video", "AI-generated image",
                    "AI-generated video", "synthetic image detection", "generated image detection",
                    "image forensics", "media forensics", "multimedia forensics",
                    "image manipulation detection", "face manipulation detection",
                    "video manipulation detection", "image manipulation localization"]

# Topic queries: groups are ANDed, terms inside a group are ORed (title or abstract). ------
QUERIES = [
    # Area 1 -------------------------------------------------------------------------------
    dict(id="face_recognition", area=1, label="Face recognition & verification",
         note="Identity recognition from faces: recognition, verification, identification.",
         groups=[FR]),
    dict(id="face_identity_repr", area=1, label="Face embeddings, clustering & retrieval",
         note="Identity representations of faces (embeddings, templates, clustering, retrieval).",
         groups=[["face embedding", "face representation", "facial representation",
                  "face clustering", "face retrieval", "face template"]]),
    # Area 2 -------------------------------------------------------------------------------
    dict(id="expression_emotion", area=2, label="Facial expression & emotion recognition",
         note="Expression/emotion recognition with a facial cue, plus micro-expressions.",
         groups=[["expression recognition", "emotion recognition", "facial expression analysis",
                  "facial affect", "micro-expression", "microexpression"],
                 ["facial", "micro-expression", "microexpression"]]),
    dict(id="action_units", area=2, label="Facial action units",
         note="Facial action unit detection/recognition and the Facial Action Coding System.",
         groups=[["action unit", "facial action coding"], ["facial", "face"]]),
    dict(id="face_3d_recon", area=2, label="3D face reconstruction & morphable models",
         note="Face shape/geometry reconstruction and 3D morphable models.",
         groups=[["3D face reconstruction", "face reconstruction", "facial reconstruction",
                  "3D morphable model", "3DMM", "3D face model", "facial geometry"]]),
    dict(id="face_restoration", area=2, label="Face restoration & super-resolution",
         note="Blind face restoration, face super-resolution (face hallucination).",
         groups=[["face restoration", "face super-resolution", "face hallucination",
                  "face image restoration", "facial image restoration", "face inpainting"]]),
    dict(id="mllm_face", area=2, theme="mllm", label="Multimodal LLMs for faces",
         note="LLM/VLM terms AND a face-specific term (face understanding by MLLMs, face VQA, benchmarks).",
         groups=[MLLM, FACE_CONTEXT]),
    # Area 3 -------------------------------------------------------------------------------
    dict(id="talking_head", area=3, label="Talking heads & lip sync",
         note="Audio/speech-driven talking faces, lip synchronisation, visual dubbing.",
         groups=[["talking head", "talking face", "talking portrait", "lip sync", "lipsync",
                  "lip synchronization", "audio-driven facial", "audio-driven face",
                  "speech-driven facial", "speech-driven face", "visual dubbing"]]),
    dict(id="face_swap_reenact", area=3, label="Face swapping & reenactment",
         note="Identity swapping and expression/pose reenactment of faces.",
         groups=[["face swap", "face swapping", "faceswap", "face reenactment",
                  "facial reenactment"]]),
    dict(id="portrait_animation", area=3, label="Portrait animation",
         note="Animating a portrait image or video (overlaps talking heads).",
         groups=[["portrait animation", "portrait image animation", "animate portrait",
                  "animating portraits", "portrait video generation"]]),
    dict(id="id_preserving_gen", area=3, label="Identity-preserving generation (ID customization)",
         note="Identity-preserving / ID-customized image or video generation with diffusion models.",
         groups=[["identity-preserving", "identity preservation", "ID-preserving",
                  "identity customization", "ID customization", "identity-consistent",
                  "face personalization", "personalized face"],
                 ["diffusion", "text-to-image", "text-to-video", "personaliz*", "customiz*"]]),
    dict(id="head_avatar", area=3, label="3D head & face avatars",
         note="Animatable 3D/4D head and face avatars, 3D portraits.",
         groups=[["head avatar", "face avatar", "facial avatar", "portrait avatar",
                  "3D portrait", "3D-aware portrait", "3D-aware face", "3D-aware head",
                  "3D head generation", "3D head synthesis", "3D head model",
                  "3D head reconstruction", "head reenactment"]]),
    dict(id="face_editing", area=3, label="Face editing & aging",
         note="Facial attribute editing/manipulation, face aging, portrait editing.",
         groups=[["face editing", "facial editing", "facial attribute editing",
                  "face attribute editing", "face image editing", "portrait editing",
                  "facial attribute manipulation", "face attribute manipulation",
                  "face aging", "face ageing"]]),
    # Area 4 -------------------------------------------------------------------------------
    dict(id="deepfake_detection", area=4, label="Deepfake detection",
         note="'deepfake' (or 'deep fake') AND detect*/forensic*; includes audio and video deepfakes.",
         groups=[["deepfake", "deep fake"], DETECT]),
    dict(id="face_forgery", area=4, label="Face forgery & manipulation detection",
         note="Face-forgery terminology of the forensics literature (FaceForensics++ era and later).",
         groups=[["face forgery", "facial forgery", "forged face", "face manipulation detection",
                  "facial manipulation detection", "manipulated face", "fake face",
                  "face tampering"]]),
    dict(id="aigi_detection", area=4, label="AI-generated image detection",
         note="'AI-generated image(s)' wording AND detect*/forensic* (diffusion-era terminology).",
         groups=[["AI-generated image", "AIGC image", "AI-synthesized image", "AI-created image",
                  "AIGI"], DETECT]),
    dict(id="synthetic_image_detection", area=4, label="Synthetic / fake image detection",
         note="Older and generic wording: synthetic, fake, GAN- or diffusion-generated image wording, AND detect*/forensic*.",
         groups=[["synthetic image detection", "synthetic image detector", "fake image detection",
                  "fake image detector", "generated image detection", "generated image detector",
                  "GAN-generated image", "diffusion-generated image", "detect synthetic images",
                  "detect fake images", "detect generated images"], DETECT]),
    dict(id="aigv_detection", area=4, label="AI-generated video detection",
         note="Detection of generated (non-deepfake-only) video, e.g. text-to-video outputs.",
         groups=[["AI-generated video", "AIGC video", "generated video detection",
                  "synthetic video detection", "fake video detection", "diffusion-generated video",
                  "generated video detector"], DETECT]),
    dict(id="audio_deepfake", area=4, label="Audio deepfake & speech anti-spoofing",
         note="Speech/audio deepfakes, spoofing countermeasures for speaker verification (ASVspoof).",
         groups=[["audio deepfake", "speech deepfake", "voice deepfake", "deepfake audio",
                  "deepfake speech", "deepfake voice", "fake audio", "fake speech",
                  "spoofed speech", "spoofed audio", "synthetic speech detection", "ASVspoof",
                  "spoofing countermeasure", "speech anti-spoofing", "audio anti-spoofing",
                  "voice anti-spoofing", "voice spoofing", "audio spoofing", "speech spoofing"]]),
    dict(id="mllm_forensics", area=4, theme="mllm", label="Multimodal LLMs for deepfake & forgery detection",
         note="LLM/VLM terms AND a forensics term (explainable / MLLM-based forensics).",
         groups=[MLLM, FORENSIC_CONTEXT]),
    # Area 5 -------------------------------------------------------------------------------
    dict(id="face_antispoofing", area=5, label="Face anti-spoofing / presentation attacks",
         note="Face presentation-attack detection and liveness; generic PAD/liveness terms need a face context.",
         groups=[["face anti-spoofing", "face antispoofing", "facial anti-spoofing",
                  "face presentation attack", "facial presentation attack", "face liveness",
                  "facial liveness", "presentation attack", "liveness detection"],
                 ["face anti-spoofing", "face antispoofing", "facial anti-spoofing",
                  "face presentation attack", "facial presentation attack", "face liveness",
                  "facial liveness", "facial", "face recognition", "face verification",
                  "face image", "face authentication", "face biometric"]]),
    dict(id="face_adversarial", area=5, label="Adversarial & backdoor attacks on face systems",
         note="Face recognition/verification terms AND adversarial-example or backdoor wording.",
         groups=[FR + ["face detection", "face detector"],
                 ["adversarial attack", "adversarial example", "adversarial perturbation",
                  "adversarial patch", "adversarial robustness", "adversarial makeup",
                  "adversarial mask", "physical adversarial", "impersonation attack",
                  "dodging attack", "backdoor"]]),
    dict(id="face_privacy", area=5, label="Face anonymization & privacy protection",
         note="Face anonymization/de-identification, facial privacy, protective perturbations.",
         groups=[["face anonymization", "face anonymisation", "facial anonymization",
                  "face de-identification", "facial de-identification", "face deidentification",
                  "anonymize faces", "face privacy", "facial privacy", "privacy-preserving face",
                  "face obfuscation", "anti-customization", "anti-dreambooth"]]),
    dict(id="face_bias", area=5, label="Demographic bias & fairness in face systems",
         note="Face-system terms AND demographic-bias wording ('fairness' alone is not used: it stems to 'fair').",
         groups=[FR + ["facial analysis", "face analysis", "face detection", "facial attribute",
                       "face attribute", "facial expression recognition"],
                 ["demographic bias", "racial bias", "gender bias", "skin tone",
                  "demographic fairness", "demographic disparity", "demographic group",
                  "racial fairness", "gender fairness", "algorithmic bias", "bias mitigation",
                  "debias*", "unfair"]]),
]

DENOMINATORS = [
    dict(id="cs_cv", label="arXiv cs.CV (primary or cross-list)", query="cat:cs.CV"),
    dict(id="audio_speech", label="arXiv audio & speech (cs.SD or eess.AS)",
         query="(cat:cs.SD OR cat:eess.AS)"),
    dict(id="all_arxiv", label="All of arXiv", query=None),
]

SPOT_CHECK_IDS = ["deepfake_detection", "mllm_face", "aigi_detection", "id_preserving_gen"]


# Query construction -----------------------------------------------------------------------
def term_clause(term):
    if term.endswith("*"):
        if not re.fullmatch(r"[A-Za-z0-9]+\*", term):
            raise ValueError(f"wildcards only on single words: {term!r}")
        return f"ti:{term} OR abs:{term}"
    if '"' in term:
        raise ValueError(f"no quotes inside terms: {term!r}")
    return f'ti:"{term}" OR abs:"{term}"'


def group_clause(terms):
    seen, parts = set(), []
    for t in terms:
        if t.lower() not in seen:
            seen.add(t.lower())
            parts.append(term_clause(t))
    return "(" + " OR ".join(parts) + ")"


def build_query(spec):
    return " AND ".join(group_clause(g) for g in spec["groups"])


def date_clause(y0, y1=None):
    y1 = y0 if y1 is None else y1
    return f"submittedDate:[{y0}01010000 TO {y1}12312359]"


def with_dates(query, y0, y1=None):
    return date_clause(y0, y1) if query is None else f"({query}) AND {date_clause(y0, y1)}"


# Fetching with cache ----------------------------------------------------------------------
class Fetcher:
    def __init__(self, cache_dir, refresh=False, verbose=True):
        self.cache_dir = cache_dir
        self.refresh = refresh
        self.verbose = verbose
        self.last = 0.0
        self.gap = MIN_GAP
        self.n_net = 0
        self.n_cache = 0
        os.makedirs(cache_dir, exist_ok=True)
        self.index_path = os.path.join(cache_dir, "index.json")
        self.index = {}
        if os.path.exists(self.index_path):
            with open(self.index_path, encoding="utf-8") as f:
                self.index = json.load(f)

    def log(self, msg):
        if self.verbose:
            print(msg, file=sys.stderr, flush=True)

    def save_index(self):
        tmp = self.index_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.index, f, indent=1, sort_keys=True)
        os.replace(tmp, self.index_path)

    def _http(self, url, body=None):
        wait = self.gap - (time.monotonic() - self.last)
        if wait > 0:
            time.sleep(wait)
        req = urllib.request.Request(url, data=body, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return r.status, r.read(), None
        except urllib.error.HTTPError as e:
            return e.code, b"", e.headers.get("Retry-After")
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            return 0, str(e).encode(), None
        finally:
            self.last = time.monotonic()
            self.n_net += 1

    def get(self, tag, params):
        """Return (totalResults, entries, meta) for one API request, using the cache.

        Requests are GET; queries too long for a URL (HTTP 414) are sent as a form POST,
        which the API accepts with the same parameters."""
        query = urllib.parse.urlencode(params, quote_via=urllib.parse.quote)
        url = API + "?" + query
        method = "GET" if len(url) <= MAX_GET_URL else "POST"
        key = hashlib.sha1(url.encode("utf-8")).hexdigest()[:12]
        safe = re.sub(r"[^A-Za-z0-9_.-]+", "-", tag)[:80]
        fname = f"{safe}__{key}.xml"
        path = os.path.join(self.cache_dir, fname)
        if not self.refresh and os.path.exists(path) and fname in self.index:
            with open(path, "rb") as f:
                total, entries = parse_feed(f.read())
            self.n_cache += 1
            return total, entries, self.index[fname]
        data = None
        zero_checked = False
        waited = 0
        for attempt in range(10_000):
            if method == "GET":
                status, body, retry_after = self._http(url)
            else:
                status, body, retry_after = self._http(API, body=query.encode("ascii"))
            err = None
            if 400 <= status < 500 and status != 429:
                raise RuntimeError(f"{tag}: HTTP {status} from the API (client error, not retried)")
            if status == 200:
                try:
                    total, entries = parse_feed(body)
                except (ET.ParseError, ValueError) as e:
                    err = f"bad feed: {e}"
                else:
                    if total == 0 and not zero_checked:
                        # The API occasionally returns an empty feed under load: confirm zeros once.
                        zero_checked = True
                        self.log(f"  zero for {tag}; re-checking once")
                        continue
                    data = body
                    self.gap = max(MIN_GAP, self.gap * 0.9)
                    break
            else:
                err = f"HTTP {status}" if status else f"network error: {body[:120]!r}"
                if status in (429, 503):
                    self.gap = min(MAX_GAP, self.gap * 2)
            if waited >= MAX_WAIT:
                raise RuntimeError(f"giving up on {tag} after {waited}s: {err}")
            pause = BACKOFF[min(attempt, len(BACKOFF) - 1)]
            if retry_after and retry_after.isdigit():
                pause = max(pause, min(int(retry_after), 300))
            self.log(f"  {tag}: {err}; retry in {pause}s (gap now {self.gap:.1f}s)")
            time.sleep(pause)
            waited += pause
        with open(path + ".tmp", "wb") as f:
            f.write(data)
        os.replace(path + ".tmp", path)
        meta = {
            "method": method,
            "url": url if method == "GET" else API,
            "params": params,
            "fetched_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "total_results": total,
            "zero_confirmed": bool(total == 0 and zero_checked),
        }
        self.index[fname] = meta
        self.save_index()
        self.log(f"  {tag}: {total}")
        return total, entries, meta

    def count(self, tag, search_query):
        total, _, meta = self.get(tag, {"search_query": search_query, "start": 0, "max_results": 1})
        return total, meta

    def page_number(self, tag, url, pattern):
        """GET an arXiv HTML page (cached) and return the first match of `pattern` as an int."""
        key = hashlib.sha1(url.encode("utf-8")).hexdigest()[:12]
        safe = re.sub(r"[^A-Za-z0-9_.-]+", "-", tag)[:80]
        fname = f"{safe}__{key}.html"
        path = os.path.join(self.cache_dir, fname)
        if not self.refresh and os.path.exists(path) and fname in self.index:
            with open(path, encoding="utf-8") as f:
                text = f.read()
            self.n_cache += 1
        else:
            waited = 0
            for attempt in range(10_000):
                status, body, _ = self._http(url)
                if status == 200:
                    text = body.decode("utf-8", "replace")
                    if not re.search(pattern, text):
                        raise RuntimeError(f"{tag}: page format changed ({pattern!r} not found)")
                    self.gap = max(MIN_GAP, self.gap * 0.9)
                    break
                if 400 <= status < 500 and status != 429:
                    raise RuntimeError(f"{tag}: HTTP {status}")
                if status in (429, 503):
                    self.gap = min(MAX_GAP, self.gap * 2)
                if waited >= MAX_WAIT:
                    raise RuntimeError(f"giving up on {tag} after {waited}s: HTTP {status}")
                pause = BACKOFF[min(attempt, len(BACKOFF) - 1)]
                self.log(f"  {tag}: HTTP {status}; retry in {pause}s")
                time.sleep(pause)
                waited += pause
            with open(path + ".tmp", "w", encoding="utf-8") as f:
                f.write(text)
            os.replace(path + ".tmp", path)
            self.index[fname] = {"method": "GET", "url": url,
                                 "fetched_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
            self.save_index()
        n = int(re.search(pattern, text).group(1).replace(",", ""))
        self.log(f"  {tag}: {n}")
        return n, self.index[fname]


def parse_feed(data):
    root = ET.fromstring(data)
    tr = root.find("os:totalResults", NS)
    if tr is None or not (tr.text or "").strip().isdigit():
        raise ValueError("no opensearch:totalResults")
    entries = []
    for e in root.findall("a:entry", NS):
        eid = (e.findtext("a:id", default="", namespaces=NS) or "").strip()
        title = " ".join((e.findtext("a:title", default="", namespaces=NS) or "").split())
        summary = " ".join((e.findtext("a:summary", default="", namespaces=NS) or "").split())
        if "/api/errors" in eid or title == "Error":
            raise ValueError(f"API error: {summary[:200]}")
        m = re.search(r"arxiv\.org/abs/([^\s]+?)(v\d+)?$", eid)
        cats = [c.get("term") for c in e.findall("a:category", NS)]
        prim = e.find("arxiv:primary_category", NS)
        entries.append({
            "arxiv_id": m.group(1) if m else eid,
            "title": title,
            "published": (e.findtext("a:published", default="", namespaces=NS) or "")[:10],
            "primary_category": prim.get("term") if prim is not None else (cats[0] if cats else ""),
            "abstract": summary,
        })
    return int(tr.text.strip()), entries


# Analysis helpers -------------------------------------------------------------------------
def per_k(num, den, k=1000):
    return None if not den else round(k * num / den, 3)


def summarize(counts, cv):
    """Share-based summary over years (shares avoid the partial-year problem of 2026)."""
    share = {y: per_k(counts[y], cv[y]) for y in YEARS}
    first10 = next((y for y in YEARS if counts[y] >= 10), None)
    def ratio(a, b):
        return None if not share[a] else round(share[b] / share[a], 2)
    return {
        "share_per_1000_cs_cv": share,
        "share_ratio_2023_to_2025": ratio(2023, 2025),
        "share_ratio_2023_to_2026": ratio(2023, 2026),
        "share_ratio_2025_to_2026": ratio(2025, 2026),
        "share_ratio_2020_to_2025": ratio(2020, 2025),
        "count_ratio_2024_to_2025": None if not counts[2024] else round(counts[2025] / counts[2024], 2),
        "first_year_with_10_papers": first10,
        "peak_share_year": max(YEARS, key=lambda y: (share[y] or 0)),
    }


def load_labels(path):
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


# Main ---------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--cache", default=DEFAULT_CACHE)
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--labels", default=DEFAULT_LABELS)
    ap.add_argument("--refresh", action="store_true", help="ignore the cache and fetch again")
    ap.add_argument("--print-queries", action="store_true", help="print query strings and exit")
    ap.add_argument("--probe", type=int, metavar="YEAR", help="print counts for one year and exit")
    ap.add_argument("--no-unions", action="store_true", help="skip area and field union queries")
    args = ap.parse_args()

    ids = [q["id"] for q in QUERIES]
    assert len(ids) == len(set(ids)), "duplicate query ids"
    for q in QUERIES:
        q["query"] = build_query(q)

    if args.print_queries:
        for q in QUERIES:
            print(f"[{q['area']}] {q['id']} ({len(q['query'])} chars)\n  {q['query']}\n")
        return 0

    fx = Fetcher(args.cache, refresh=args.refresh)

    if args.probe:
        y = args.probe
        cv, _ = fx.count(f"denom-cs_cv-{y}", with_dates("cat:cs.CV", y))
        print(f"cs.CV {y}: {cv}")
        for q in QUERIES:
            n, _ = fx.count(f"q-{q['id']}-{y}", with_dates(q["query"], y))
            print(f"{n:6d}  {per_k(n, cv):7.2f}/1k  [{q['area']}] {q['id']}", flush=True)
        return 0

    fetched = []

    # Denominators.
    denoms = []
    for d in DENOMINATORS:
        counts = {}
        for y in YEARS:
            n, meta = fx.count(f"denom-{d['id']}-{y}", with_dates(d["query"], y))
            counts[y] = n
            fetched.append(meta["fetched_at"])
        denoms.append({"id": d["id"], "label": d["label"],
                       "query_template": with_dates(d["query"], "YYYY"),
                       "counts": counts})
    cv = next(d for d in denoms if d["id"] == "cs_cv")["counts"]
    allx = next(d for d in denoms if d["id"] == "all_arxiv")["counts"]

    # Cross-check of the cs.CV denominator against arXiv's yearly listing pages.
    listing = {}
    for y in YEARS:
        n, meta = fx.page_number(f"listing-cs_cv-{y}", LISTING.format(cat="cs.CV", year=y),
                                 r"Total of ([0-9,]+) entries")
        listing[y] = n
        fetched.append(meta["fetched_at"])
    next(d for d in denoms if d["id"] == "cs_cv")["listing_check"] = {
        "source": "arXiv yearly listing pages https://arxiv.org/list/cs.CV/YYYY ('Total of N entries')",
        "counts": listing,
        "api_minus_listing_relative": {y: round((cv[y] - listing[y]) / listing[y], 4) for y in YEARS},
        "note": ("the listing groups papers by announcement (identifier) month, the API by submission "
                 "date, so small differences at year boundaries are expected"),
    }

    # Index cut-off for the partial year: newest submissions in the index.
    newest = []
    for tag, sq in [("cutoff-cs_cv", with_dates("cat:cs.CV", PARTIAL_YEAR)),
                    ("cutoff-all", date_clause(PARTIAL_YEAR))]:
        _, entries, meta = fx.get(tag, {"search_query": sq, "start": 0, "max_results": 5,
                                        "sortBy": "submittedDate", "sortOrder": "descending"})
        newest += [e["published"] for e in entries if e["published"]]
        fetched.append(meta["fetched_at"])
    cutoff = max(newest) if newest else None

    # Topic queries.
    out_queries = []
    for q in QUERIES:
        counts = {}
        for y in YEARS:
            n, meta = fx.count(f"q-{q['id']}-{y}", with_dates(q["query"], y))
            counts[y] = n
            fetched.append(meta["fetched_at"])
        rng, meta = fx.count(f"q-{q['id']}-range", with_dates(q["query"], YEARS[0], YEARS[-1]))
        fetched.append(meta["fetched_at"])
        rec = {
            "id": q["id"], "label": q["label"], "area": q["area"], "area_name": AREAS[q["area"]],
            "theme": q.get("theme"), "note": q["note"],
            "definition": {"all_of": q["groups"],
                           "reads": " AND ".join("any of [" + ", ".join(g) + "]" for g in q["groups"])
                                    + " (title or abstract)"},
            "search_query": q["query"],
            "search_query_year_template": with_dates(q["query"], "YYYY"),
            "counts": counts,
            "count_2020_2026_single_query": rng,
            "sum_matches_single_query": sum(counts.values()) == rng,
            "share_per_10000_all_arxiv": {y: per_k(counts[y], allx[y], 10000) for y in YEARS},
        }
        rec.update(summarize(counts, cv))
        out_queries.append(rec)

    # Unions per area and over all topic queries.
    unions = []
    if not args.no_unions:
        groups = [(f"area{a}", f"Area {a}: {AREAS[a]}", [q for q in QUERIES if q["area"] == a])
                  for a in sorted(AREAS)]
        groups.append(("field", "Any topic query (field union)", QUERIES))
        for uid, label, members in groups:
            uq = " OR ".join(f"({q['query']})" for q in members)
            counts = {}
            for y in YEARS:
                n, meta = fx.count(f"u-{uid}-{y}", with_dates(uq, y))
                counts[y] = n
                fetched.append(meta["fetched_at"])
            rec = {"id": uid, "label": label, "members": [q["id"] for q in members],
                   "search_query_chars": len(uq), "search_query": uq, "counts": counts,
                   "share_per_10000_all_arxiv": {y: per_k(counts[y], allx[y], 10000) for y in YEARS}}
            rec.update(summarize(counts, cv))
            unions.append(rec)

    # Spot checks: titles at evenly spaced positions of the date-sorted 2025 result list.
    labels = load_labels(args.labels)
    spots = []
    for qid in SPOT_CHECK_IDS:
        q = next(x for x in QUERIES if x["id"] == qid)
        sq = with_dates(q["query"], SPOT_YEAR)
        n = next(r for r in out_queries if r["id"] == qid)["counts"][SPOT_YEAR]
        starts = sorted({int(k * n / SPOT_CHUNKS) for k in range(SPOT_CHUNKS)})
        sample = []
        for s in starts:
            _, entries, meta = fx.get(f"spot-{qid}-{SPOT_YEAR}-{s}",
                                      {"search_query": sq, "start": s, "max_results": SPOT_CHUNK_SIZE,
                                       "sortBy": "submittedDate", "sortOrder": "descending"})
            fetched.append(meta["fetched_at"])
            for e in entries:
                if e["arxiv_id"] not in {x["arxiv_id"] for x in sample}:
                    sample.append({k: e[k] for k in ("arxiv_id", "title", "published",
                                                     "primary_category")})
        lab = labels.get(qid, {})
        judged = {"on": 0, "related": 0, "off": 0}
        for s in sample:
            j = lab.get("labels", {}).get(s["arxiv_id"])
            s["judgement"] = j
            if j in judged:
                judged[j] += 1
        nj = sum(judged.values())
        spots.append({
            "query_id": qid, "year": SPOT_YEAR, "positions": starts,
            "sampling": (f"{SPOT_CHUNK_SIZE} titles at each of {len(starts)} evenly spaced positions "
                         f"of the {n} {SPOT_YEAR} results sorted by submission date"),
            "n_sampled": len(sample), "n_judged": nj, "judged": judged,
            "precision_on_topic": None if not nj else round(judged["on"] / nj, 3),
            "precision_on_or_related": None if not nj else round((judged["on"] + judged["related"]) / nj, 3),
            "judgement_scale": {"on": "the topic is a main task or main evaluation domain",
                                "related": "a meaningful component of the paper, or an adjacent problem",
                                "off": "passing mention, other word sense, or unrelated"},
            "judge_notes": lab.get("notes"),
            "sample": sample,
        })

    def rank(rows, key):
        vals = [(r[key], r["id"]) for r in rows if r.get(key) is not None]
        return [{"id": i, key: v} for v, i in sorted(vals, key=lambda t: (-t[0], t[1]))]

    derived = {
        "note": ("share ratios compare shares of cs.CV (per 1,000 cs.CV papers); 2023->2026 is the "
                 "arXiv analogue of ICLR 2024->2027 and 2025->2026 of ICLR 2026->2027"),
        "queries_by_share_ratio_2023_to_2026": rank(out_queries, "share_ratio_2023_to_2026"),
        "queries_by_share_ratio_2025_to_2026": rank(out_queries, "share_ratio_2025_to_2026"),
        "unions_by_share_ratio_2023_to_2026": rank(unions, "share_ratio_2023_to_2026"),
    }

    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    result = {
        "title": "External check: arXiv papers per calendar year for face-understanding and deepfake topics",
        "source": "arXiv API, https://export.arxiv.org/api/query (opensearch:totalResults)",
        "built_at": now,
        "fetch_window_utc": [min(fetched), max(fetched)] if fetched else None,
        "years": YEARS,
        "partial_year": {
            "year": PARTIAL_YEAR,
            "newest_submission_in_index": cutoff,
            "note": (f"{PARTIAL_YEAR} counts cover submissions up to {cutoff} (newest submission date "
                     "in the arXiv index at fetch time); compare shares, not raw counts, for this year."),
        },
        "iclr_alignment": {
            "note": ("ICLR edition Y is submitted in September/October of year Y-1, so arXiv calendar "
                     "years 2023, 2024, 2025, 2026 line up roughly with ICLR 2024, 2025, 2026, 2027."),
            "arxiv_year_for_iclr_edition": {"2024": 2023, "2025": 2024, "2026": 2025, "2027": 2026},
        },
        "method": {
            "date_field": "submittedDate (first-version submission date, UTC); one request per year",
            "fields": "every term is matched in the title (ti:) or the abstract (abs:)",
            "matching": ("the arXiv search stems words (plural/verb forms match; 'faces' also matches the "
                         "verb 'facing'), treats hyphens as spaces, and supports trailing wildcards"),
            "query_form": "AND of groups; each group is an OR of terms; exact strings in search_query",
            "normalisation": ("share_per_1000_cs_cv divides by all cs.CV papers (primary or cross-list) "
                              "of the same year; topic counts include papers in any category, so this "
                              "is an index, not a strict proportion (audio queries are better read "
                              "against the audio & speech denominator)"),
            "rate_limit": f"one request at a time, at least {MIN_GAP} s apart; raw responses cached",
            "consistency_check": ("count_2020_2026_single_query is one request over 2020-2026; it equals "
                                  "the sum of the yearly counts when sum_matches_single_query is true"),
        },
        "areas": {str(k): v for k, v in AREAS.items()},
        "denominators": denoms,
        "queries": out_queries,
        "unions": unions,
        "derived": derived,
        "spot_checks": spots,
        "caveats": [
            "Keyword counts measure how often a topic's vocabulary appears in titles and abstracts; "
            "a match can be a passing mention, and papers using other wording are missed.",
            "Queries overlap (e.g. talking heads and portrait animation; deepfake detection and face "
            "forgery); unions are counted by the API, not by adding rows.",
            f"{PARTIAL_YEAR} is a partial year (see partial_year); late-December submissions are missing.",
            "arXiv is a preprint server: coverage differs by community (e.g. biometrics and speech "
            "venues post less to arXiv than ML venues), and arXiv itself grows every year, so raw "
            "counts rise for most topics; read shares of cs.CV (or of all arXiv) for trends.",
            "Stemming joins word forms: 'face' also matches 'faces'/'facing', so queries avoid the bare "
            "word except next to a face-specific term; 'fairness' stems to 'fair', so it is not used.",
            "Counts come from the live arXiv index at fetch time; re-running later changes recent years "
            "slightly (new versions do not change submittedDate, but late-indexed papers appear).",
        ],
        "fetch_stats": {"network_requests_this_run": fx.n_net, "cached_responses_used": fx.n_cache},
    }
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out + ".tmp", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1, ensure_ascii=False)
    os.replace(args.out + ".tmp", args.out)
    print(f"wrote {args.out}: {len(out_queries)} queries, {len(unions)} unions, "
          f"{len(spots)} spot checks; network {fx.n_net}, cache {fx.n_cache}")
    bad = [r["id"] for r in out_queries if not r["sum_matches_single_query"]]
    if bad:
        print("WARNING: yearly sums differ from the single 2020-2026 query for: " + ", ".join(bad))
    return 0


if __name__ == "__main__":
    sys.exit(main())
