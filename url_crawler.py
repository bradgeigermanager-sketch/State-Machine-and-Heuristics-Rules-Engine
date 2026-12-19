#!/usr/bin/env python3
"""
url_crawler.py — Extract URLs from CSV / JSON / MD / HTML files and retrieve them.

Usage:
    python url_crawler.py ./gaap-graph --out report.csv
    python url_crawler.py ./gaap-graph --out report.json --format json
    python url_crawler.py ./file.md --out report.csv --check --timeout 10 --workers 8
    python url_crawler.py ./ --out report.csv --include "*.md" "*.csv" --exclude "node_modules/*"

What it does:
    1. Walks a file or directory, finds .csv / .json / .md / .markdown / .html / .htm
    2. Extracts URLs per-file-type (not just regex — HTML parsed, JSON walked, CSV parsed)
    3. Normalizes + dedupes (strips trailing punctuation, fragments, tracking params)
    4. Optionally retrieves each URL: HEAD first, GET fallback, follows redirects
    5. Writes a report: url, status, final_url, title, content_type, size, error, sources

No external deps — stdlib only. Python 3.10+
"""

from __future__ import annotations

import argparse
import csv
import fnmatch
import html.parser
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Iterable

# [STRIPPED 75 bytes]
# 1. URL extraction
# [STRIPPED 75 bytes]

# Bare URLs in text / markdown / csv. Deliberately conservative:
# stops at whitespace, quotes, angle brackets, backticks, parens in markdown.
URL_RE = re.compile(
    r"https?://[^\s\"'<>`\]\)]+",
    re.IGNORECASE,
)

# Markdown links: [text](https://...) and [text][ref] + [ref]: https://...
MD_LINK_RE = re.compile(r"\[[^\]]*\]\(\s*(https?://[^\s\)]+)", re.IGNORECASE)
MD_REF_RE = re.compile(r"^\s*\[[^\]]+\]:\s*(https?://[^\s]+)", re.IGNORECASE | re.MULTILINE)

# Trailing punctuation that is almost never part of a URL in prose.
TRAILING_PUNCT = ".,;:!?)]}'\""

# Tracking params to strip for dedupe. Keep utm? No — they don't change content.
TRACKING_PARAMS = {
    "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content",
    "utm_id", "gclid", "fbclid", "mc_cid", "mc_eid", "_ga", "_gl",
}

def clean_url(raw: str) -> str | None:
    """Strip prose punctuation, balance parens, normalize."""
    url = raw.strip().rstrip(TRAILING_PUNCT)
    # Markdown: [text](https://en.wikipedia.org/wiki/Foo_(bar)) — keep balanced parens.
    # Our regex stops at first ')', so this is best-effort: if url has unbalanced '(',
    # it's likely truncated. Leave it — retrieval will report the error.
    if not url or " " in url:
        return None
    # Drop fragment — #section doesn't change the page.
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return None
    # Strip tracking params, keep the rest, sort for stable dedupe.
    qs = urllib.parse.parse_qsl(parsed.query, keep_blank_values=True)
    qs = [(k, v) for k, v in qs if k not in TRACKING_PARAMS]
    qs.sort()
    cleaned = parsed._replace(
        query=urllib.parse.urlencode(qs),
        fragment="",
    )
    return urllib.parse.urlunparse(cleaned)

class _HTMLURLExtractor(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.urls: list[str] = []

    def handle_starttag(self, tag, attrs):
        for attr, value in attrs:
            if attr in ("href", "src", "action", "cite", "data", "poster"):
                if value and value.startswith(("http://", "https://")):
                    self.urls.append(value)
        # <link rel="canonical" href="..."> already covered by href.

def extract_from_html(text: str) -> list[str]:
    parser = _HTMLURLExtractor()
    try:
        parser.feed(text)
    except Exception:
        pass
    # Also catch bare URLs in text nodes / comments.
    return parser.urls + URL_RE.findall(text)

def extract_from_json(obj, out: list[str]) -> None:
    """Walk JSON recursively — URLs can be in keys, values, nested lists."""
    if isinstance(obj, str):
        out.extend(URL_RE.findall(obj))
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(k, str):
                out.extend(URL_RE.findall(k))
            extract_from_json(v, out)
    elif isinstance(obj, list):
        for item in obj:
            extract_from_json(item, out)

def extract_from_csv(text: str) -> list[str]:
    """Parse CSV properly — don't split quoted fields on commas."""
    urls: list[str] = []
    try:
        reader = csv.reader(text.splitlines())
        for row in reader:
            for cell in row:
                urls.extend(URL_RE.findall(cell))
    except csv.Error:
        urls.extend(URL_RE.findall(text))
    return urls

def extract_from_markdown(text: str) -> list[str]:
    urls: list[str] = []
    urls.extend(MD_LINK_RE.findall(text))
    urls.extend(MD_REF_RE.findall(text))
    urls.extend(URL_RE.findall(text))
    return urls

def extract_urls_from_file(path: Path) -> list[str]:
    """Dispatch by extension. Falls back to regex for unknown types."""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError as e:
        print(f"WARN: cannot read {path}: {e}", file=sys.stderr)
        return []

    suffix = path.suffix.lower()
    if suffix in (".html", ".htm"):
        raw = extract_from_html(text)
    elif suffix == ".json":
        raw: list[str] = []
        try:
            extract_from_json(json.loads(text), raw)
        except json.JSONDecodeError:
            # JSONL / broken JSON — fall back to regex per line.
            raw = URL_RE.findall(text)
    elif suffix == ".csv":
        raw = extract_from_csv(text)
    elif suffix in (".md", ".markdown", ".txt"):
        raw = extract_from_markdown(text)
    else:
        raw = URL_RE.findall(text)

    cleaned = []
    for u in raw:
        c = clean_url(u)
        if c:
            cleaned.append(c)
    return cleaned

# [STRIPPED 75 bytes]
# 2. Retrieval
# [STRIPPED 75 bytes]

@dataclass
class URLResult:
    url: str
    status: int | None = None
    final_url: str = ""
    title: str = ""
    content_type: str = ""
    size_bytes: int | None = None
    elapsed_ms: int | None = None
    error: str = ""
    sources: list[str] = field(default_factory=list)  # files that contained it

    def to_dict(self):
        d = asdict(self)
        d["sources"] = ";".join(self.sources)
        return d

TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.IGNORECASE | re.DOTALL)
WS_RE = re.compile(r"\s+")

def fetch_one(
    url: str,
    timeout: int = 15,
    user_agent: str = "url-crawler/1.0 (+https://example.com/crawler)",
    respect_robots: bool = False,
    max_bytes: int = 512_000,
) -> URLResult:
    """HEAD first (cheap), GET fallback if HEAD is blocked / missing."""
    result = URLResult(url=url, final_url=url)
    start = time.monotonic()

    if respect_robots:
        try:
            parsed = urllib.parse.urlparse(url)
            rp = urllib.robotparser.RobotFileParser()
            rp.set_url(f"{parsed.scheme}://{parsed.netloc}/robots.txt")
            rp.read()
            if not rp.can_fetch(user_agent, url):
                result.error = "blocked by robots.txt"
                result.elapsed_ms = int((time.monotonic() - start) * 1000)
                return result
        except Exception:
            pass  # robots.txt unreadable — proceed, don't fail the URL

    req = urllib.request.Request(
        url,
        method="HEAD",
        headers={"User-Agent": user_agent, "Accept": "*/*"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            result.status = resp.status
            result.final_url = resp.geturl()
            result.content_type = resp.headers.get("Content-Type", "").split(";")[0]
            length = resp.headers.get("Content-Length")
            result.size_bytes = int(length) if length and length.isdigit() else None
            # HEAD gives no body — no title. That's fine for a status check.
            if "text/html" not in result.content_type:
                result.elapsed_ms = int((time.monotonic() - start) * 1000)
                return result
    except urllib.error.HTTPError as e:
        # 405 / 403 on HEAD is common (Cloudflare, S3). Fall through to GET.
        if e.code not in (403, 405, 501):
            result.status = e.code
            result.final_url = e.geturl()
            result.elapsed_ms = int((time.monotonic() - start) * 1000)
            return result
    except Exception as e:
        # HEAD failed at network level — try GET once before giving up.
        pass

    # GET — needed for title, and for servers that reject HEAD.
    req = urllib.request.Request(
        url,
        method="GET",
        headers={
            "User-Agent": user_agent,
            "Accept": "text/html,application/xhtml+xml,application/json,*/*",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            result.status = resp.status
            result.final_url = resp.geturl()
            result.content_type = resp.headers.get("Content-Type", "").split(";")[0]
            body = resp.read(max_bytes)
            result.size_bytes = len(body)
            if "text/html" in result.content_type:
                try:
                    html = body.decode("utf-8", errors="replace")
                    m = TITLE_RE.search(html)
                    if m:
                        result.title = WS_RE.sub(" ", m.group(1)).strip()[:200]
                except Exception:
                    pass
    except urllib.error.HTTPError as e:
        result.status = e.code
        result.final_url = e.geturl()
        result.error = f"HTTP {e.code}"
    except Exception as e:
        result.error = f"{type(e).__name__}: {e}"

    result.elapsed_ms = int((time.monotonic() - start) * 1000)
    return result

# [STRIPPED 75 bytes]
# 3. Crawl orchestration
# [STRIPPED 75 bytes]

DEFAULT_EXTS = {".csv", ".json", ".md", ".markdown", ".html", ".htm"}

def find_files(
    root: Path,
    include: list[str] | None = None,
    exclude: list[str] | None = None,
) -> list[Path]:
    if root.is_file():
        return [root]
    files: list[Path] = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix.lower() not in DEFAULT_EXTS:
            continue
        rel = str(path.relative_to(root))
        if include and not any(fnmatch.fnmatch(rel, pat) for pat in include):
            continue
        if exclude and any(fnmatch.fnmatch(rel, pat) for pat in exclude):
            continue
        files.append(path)
    return sorted(files)

def main() -> int:
    ap = argparse.ArgumentParser(description="Extract + retrieve URLs from CSV/JSON/MD/HTML")
    ap.add_argument("path", help="File or directory to crawl")
    ap.add_argument("--out", required=True, help="Output report: report.csv or report.json")
    ap.add_argument("--format", choices=["csv", "json"], default=None, help="Override output format (default: from --out extension)")
    ap.add_argument("--check", action="store_true", help="Actually retrieve each URL (default: extract only)")
    ap.add_argument("--timeout", type=int, default=15, help="Per-request timeout seconds")
    ap.add_argument("--workers", type=int, default=8, help="Concurrent fetch workers")
    ap.add_argument("--delay", type=float, default=0.0, help="Delay seconds between requests per worker (politeness)")
    ap.add_argument("--robots", action="store_true", help="Respect robots.txt")
    ap.add_argument("--include", nargs="*", help="Glob(s) to include, e.g. '*.md' 'gaap*'")
    ap.add_argument("--exclude", nargs="*", help="Glob(s) to exclude, e.g. 'node_modules/*'")
    ap.add_argument("--user-agent", default="url-crawler/1.0 (+https://example.com/crawler)")
    args = ap.parse_args()

    root = Path(args.path)
    if not root.exists():
        print(f"ERROR: {root} does not exist", file=sys.stderr)
        return 2

    # --- Extract ---
    url_to_sources: dict[str, list[str]] = {}
    files = find_files(root, args.include, args.exclude)
    print(f"Scanning {len(files)} file(s)...", file=sys.stderr)
    for f in files:
        for url in extract_urls_from_file(f):
            url_to_sources.setdefault(url, []).append(str(f))

    print(f"Found {len(url_to_sources)} unique URL(s).", file=sys.stderr)

    # --- Retrieve (optional) ---
    results: list[URLResult] = []
    if args.check:
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures = {}
            for url in url_to_sources:
                if args.delay:
                    time.sleep(args.delay)
                fut = pool.submit(
                    fetch_one, url,
                    timeout=args.timeout,
                    user_agent=args.user_agent,
                    respect_robots=args.robots,
                )
                futures[fut] = url
            for fut in as_completed(futures):
                r = fut.result()
                r.sources = url_to_sources[futures[fut]]
                results.append(r)
        results.sort(key=lambda r: (r.status or 999, r.url))
        ok = sum(1 for r in results if r.status and 200 <= r.status < 400)
        print(f"Retrieved: {ok}/{len(results)} OK (2xx/3xx).", file=sys.stderr)
        broken = [r for r in results if not r.status or r.status >= 400]
        for r in broken:
            print(f"  BROKEN {r.status or '-'} {r.url} — {r.error} (in: {';'.join(r.sources)})", file=sys.stderr)
    else:
        for url, sources in sorted(url_to_sources.items()):
            results.append(URLResult(url=url, sources=sources))

    # --- Write report ---
    out = Path(args.out)
    fmt = args.format or ("json" if out.suffix.lower() == ".json" else "csv")
    if fmt == "json":
        out.write_text(json.dumps([r.to_dict() for r in results], indent=2), encoding="utf-8")
    else:
        fieldnames = ["url", "status", "final_url", "title", "content_type", "size_bytes", "elapsed_ms", "error", "sources"]
        with out.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=fieldnames)
            w.writeheader()
            for r in results:
                w.writerow(r.to_dict())
    print(f"Wrote {out} ({fmt})", file=sys.stderr)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
