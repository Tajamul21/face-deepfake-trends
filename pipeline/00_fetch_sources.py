#!/usr/bin/env python3
"""Fetch and verify the pinned Paper Copilot ICLR files (2024-2027).

Source: github.com/papercopilot/paperlists at one fixed commit (PIN). iclr2024.json is a
normal git file; iclr2025/2026/2027.json are Git LFS objects, served from
media.githubusercontent.com. Each file is checked against the hash recorded in git at PIN:
  - LFS files: sha256 and byte size from the LFS pointer (the pointer is re-read from
    raw.githubusercontent.com when --check-pointers is given);
  - iclr2024.json: git blob sha1 and byte size from the repository tree at PIN.
Writes <raw>/MANIFEST.json (url, bytes, sha256, fetched_at per file).

Usage (from the project root):
  python3 -I site/pipeline/00_fetch_sources.py               # verify files already in raw/
  python3 -I site/pipeline/00_fetch_sources.py --download    # download missing files first

Standard library only. Default paths are relative to this script: <script dir>/../../raw
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import sys
import time
import urllib.request

REPO = "papercopilot/paperlists"
PIN = "03f0be82091af98090996193650af37c3951d11a"
PIN_DATE = "2026-12-12T19:31:46Z"
PIN_MESSAGE = "Update ICLR 2027 reviews and daily archive"
USER_AGENT = "Mozilla/5.0 (research script)"

# Expected content at PIN (from the LFS pointers and the git tree at PIN).
EXPECTED = {
    2024: {"lfs": False, "bytes": 44505468, "git_blob_sha1": "92c001025e640a760cd2956f660dd9b9454902cd"},
    2025: {"lfs": True, "bytes": 54962845, "sha256": "d288d0348d121671156481f0939312a45abbc5f95511c15c4b9a6e9675d19549"},
    2026: {"lfs": True, "bytes": 109546539, "sha256": "3f5dd3a3b6279b8807cc2390974f2073fbb42cce7c52c8aa4a937c661a602165"},
    2027: {"lfs": True, "bytes": 210736040, "sha256": "1e4bba7ea82cda92c1e3306a556a0dbf2887d2a79da197204bfca9d19b7ec859"},
}

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_RAW = os.path.normpath(os.path.join(SCRIPT_DIR, "..", "..", "raw"))


def raw_url(year):
    return f"https://raw.githubusercontent.com/{REPO}/{PIN}/iclr/iclr{year}.json"


def media_url(year):
    return f"https://media.githubusercontent.com/media/{REPO}/{PIN}/iclr/iclr{year}.json"


def download_url(year):
    return media_url(year) if EXPECTED[year]["lfs"] else raw_url(year)


def http_get(url, dest, retries=5):
    """Download url to dest (via dest + '.part'); retry with a growing delay."""
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=120) as resp, open(dest + ".part", "wb") as out:
                while True:
                    chunk = resp.read(1 << 20)
                    if not chunk:
                        break
                    out.write(chunk)
            os.replace(dest + ".part", dest)
            return
        except Exception as exc:  # network errors: retry
            print(f"  attempt {attempt}/{retries} failed for {url}: {exc}", file=sys.stderr)
            if attempt == retries:
                raise
            time.sleep(5 * attempt)


def read_pointer(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as resp:
        text = resp.read().decode("utf-8")
    fields = dict(line.split(" ", 1) for line in text.strip().splitlines() if " " in line)
    return {"sha256": fields["oid"].split(":", 1)[1], "bytes": int(fields["size"])}


def hash_file(path):
    sha256 = hashlib.sha256()
    size = os.path.getsize(path)
    blob = hashlib.sha1(b"blob %d\0" % size)  # git blob id = sha1("blob <size>\0" + content)
    with open(path, "rb") as fh:
        while True:
            chunk = fh.read(1 << 20)
            if not chunk:
                break
            sha256.update(chunk)
            blob.update(chunk)
    return size, sha256.hexdigest(), blob.hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--raw", default=DEFAULT_RAW, help="folder for the downloaded files (default: <script dir>/../../raw)")
    ap.add_argument("--download", action="store_true", help="download files that are missing")
    ap.add_argument("--check-pointers", action="store_true", help="re-read the LFS pointers at PIN from GitHub")
    args = ap.parse_args()
    os.makedirs(args.raw, exist_ok=True)

    files, ok = [], True
    for year in sorted(EXPECTED):
        exp = EXPECTED[year]
        name = f"iclr{year}.json"
        path = os.path.join(args.raw, name)
        if not os.path.exists(path):
            if not args.download:
                print(f"{name}: missing (run with --download)", file=sys.stderr)
                ok = False
                continue
            print(f"{name}: downloading {download_url(year)}")
            http_get(download_url(year), path)
        if args.check_pointers and exp["lfs"]:
            ptr = read_pointer(raw_url(year))
            if ptr["sha256"] != exp["sha256"] or ptr["bytes"] != exp["bytes"]:
                print(f"{name}: LFS pointer at PIN differs from the expected values: {ptr}", file=sys.stderr)
                ok = False
        size, sha256, blob_sha1 = hash_file(path)
        if exp["lfs"]:
            verified = size == exp["bytes"] and sha256 == exp["sha256"]
            check = "sha256 and size match the Git LFS pointer at PIN"
        else:
            verified = size == exp["bytes"] and blob_sha1 == exp["git_blob_sha1"]
            check = "git blob sha1 and size match the repository tree at PIN"
        ok = ok and verified
        fetched = dt.datetime.fromtimestamp(os.path.getmtime(path), tz=dt.timezone.utc)
        entry = {
            "year": year,
            "file": name,
            "url": download_url(year),
            "bytes": size,
            "sha256": sha256,
            "fetched_at": fetched.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "storage": "git-lfs" if exp["lfs"] else "git",
            "verified": verified,
            "verification": check,
        }
        if exp["lfs"]:
            entry["lfs_pointer_url"] = raw_url(year)
            entry["lfs_oid_sha256"] = exp["sha256"]
        else:
            entry["git_blob_sha1"] = blob_sha1
        files.append(entry)
        print(f"{name}: {size} bytes, sha256 {sha256[:16]}..., verified={verified}")

    manifest = {
        "source": f"https://github.com/{REPO}",
        "pin": PIN,
        "pin_date": PIN_DATE,
        "pin_message": PIN_MESSAGE,
        "browse_url": f"https://github.com/{REPO}/tree/{PIN}/iclr",
        "files": files,
        "all_verified": ok and len(files) == len(EXPECTED),
        "written_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    with open(os.path.join(args.raw, "MANIFEST.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2)
        fh.write("\n")
    print("MANIFEST.json written; all_verified =", manifest["all_verified"])
    return 0 if manifest["all_verified"] else 1


if __name__ == "__main__":
    sys.exit(main())
