---

## Architecture

```
search_system/
├── query_constructor_v5.py      # v5 - builds queries + mapping + diff + update
├── engines/
│   ├── __init__.py              # registry: name -> engine class
│   ├── base.py                  # BaseEngine - every engine must implement this
│   ├── duckduckgo.py            # DuckDuckGo HTML - easiest, no JS needed
│   ├── bing.py                  # Bing - HTML, works headless
│   ├── brave.py                 # Brave Search - HTML
│   ├── google.py                # Google - needs Playwright, CAPTCHA-prone
│   └── ecosia.py                # Ecosia - Bing-backed, HTML
├── run_search.py                # glue: constructor -> engine -> results.csv
└── terms.csv / mapping.csv
```

Rule: **`run_search.py` never knows which engine it’s using.** It only calls `engine.search(query) -> list[Result]`.

---

## 1. `engines/base.py` — The Contract

Every engine implements exactly this:

```python
# engines/base.py
from dataclasses import dataclass, field
from abc import ABC, abstractmethod

@dataclass
class SearchResult:
    title: str
    url: str
    snippet: str
    position: int

@dataclass
class SearchResponse:
    query: str
    engine: str
    results: list[SearchResult] = field(default_factory=list)
    error: str = ""
    # For diffing: what_search_heard is derived from these
    @property
    def top_titles(self) -> str:
        return "; ".join(r.title for r in self.results[:3])
    @property
    def top_snippets(self) -> str:
        return "; ".join(r.snippet for r in self.results[:3])

class BaseEngine(ABC):
    name: str = "base"
    needs_js: bool = False          # True = needs Playwright, False = plain HTTP
    needs_api_key: bool = False
    base_url: str = ""

    @abstractmethod
    def search(self, query: str, num_results: int = 10) -> SearchResponse:
        """Return top N results for query. Must never raise - return error in SearchResponse."""
        ...

    def close(self):
        """Optional cleanup - Playwright engines override this."""
        pass
```

---

## 2. `engines/**init**.py` — Registry

```python
# engines/__init__.py
from .duckduckgo import DuckDuckGoEngine
from .bing import BingEngine
from .brave import BraveEngine
from .ecosia import EcosiaEngine
from .google import GoogleEngine

ENGINES = {
    "duckduckgo": DuckDuckGoEngine,
    "ddg": DuckDuckGoEngine,
    "bing": BingEngine,
    "brave": BraveEngine,
    "ecosia": EcosiaEngine,
    "google": GoogleEngine,
}

def get_engine(name: str, **kwargs):
    name = name.lower().strip()
    if name not in ENGINES:
        raise ValueError(f"Unknown engine '{name}'. Available: {sorted(ENGINES)}")
    return ENGINES[name](**kwargs)

def list_engines() -> list[str]:
    return sorted(ENGINES.keys())
```

Adding a new engine = create `engines/myengine.py` + add 2 lines here. Nothing else changes.

---

## 3. `engines/duckduckgo.py` — No JS, Plain HTTP (Start Here)

```python
# engines/duckduckgo.py
import re
import time
from urllib.parse import quote_plus

import requests
from bs4 import BeautifulSoup

from .base import BaseEngine, SearchResult, SearchResponse

class DuckDuckGoEngine(BaseEngine):
    name = "duckduckgo"
    needs_js = False
    base_url = "https://html.duckduckgo.com/html/"

    def __init__(self, delay: float = 1.0, timeout: int = 15, user_agent: str | None = None):
        self.delay = delay
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": user_agent or "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        })

    def search(self, query: str, num_results: int = 10) -> SearchResponse:
        try:
            resp = self.session.post(
                self.base_url,
                data={"q": query},
                timeout=self.timeout,
            )
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")
            results = []
            for i, div in enumerate(soup.select(".result"), start=1):
                if len(results) >= num_results:
                    break
                link = div.select_one(".result__a")
                snippet_el = div.select_one(".result__snippet")
                if not link:
                    continue
                # DDG wraps URLs: /l/?uddg=<encoded>
                href = link.get("href", "")
                results.append(SearchResult(
                    title=link.get_text(strip=True),
                    url=href,
                    snippet=snippet_el.get_text(strip=True) if snippet_el else "",
                    position=i,
                ))
            time.sleep(self.delay)
            return SearchResponse(query=query, engine=self.name, results=results)
        except Exception as e:
            return SearchResponse(query=query, engine=self.name, error=str(e))
```

**Why start here:** DDG HTML endpoint has no JS, no CAPTCHA in normal use, and returns clean HTML.

---

## 4. `engines/bing.py` — HTML, Headless-Friendly

```python
# engines/bing.py
import time

import requests
from bs4 import BeautifulSoup

from .base import BaseEngine, SearchResult, SearchResponse

class BingEngine(BaseEngine):
    name = "bing"
    needs_js = False
    base_url = "https://www.bing.com/search"

    def __init__(self, delay: float = 1.5, timeout: int = 15, market: str = "en-US"):
        self.delay = delay
        self.timeout = timeout
        self.market = market
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36",
            "Accept-Language": "en-US,en;q=0.9",
        })

    def search(self, query: str, num_results: int = 10) -> SearchResponse:
        try:
            resp = self.session.get(
                self.base_url,
                params={"q": query, "count": num_results, "mkt": self.market},
                timeout=self.timeout,
            )
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")
            results = []
            for i, li in enumerate(soup.select("li.b_algo"), start=1):
                if len(results) >= num_results:
                    break
                link = li.select_one("h2 a")
                snippet_el = li.select_one("p, .b_caption p")
                if not link:
                    continue
                results.append(SearchResult(
                    title=link.get_text(strip=True),
                    url=link.get("href", ""),
                    snippet=snippet_el.get_text(strip=True) if snippet_el else "",
                    position=i,
                ))
            time.sleep(self.delay)
            return SearchResponse(query=query, engine=self.name, results=results)
        except Exception as e:
            return SearchResponse(query=query, engine=self.name, error=str(e))
```

---

## 5. `engines/brave.py` — HTML

```python
# engines/brave.py
import time

import requests
from bs4 import BeautifulSoup

from .base import BaseEngine, SearchResult, SearchResponse

class BraveEngine(BaseEngine):
    name = "brave"
    needs_js = False
    base_url = "https://search.brave.com/search"

    def __init__(self, delay: float = 1.5, timeout: int = 15):
        self.delay = delay
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        })

    def search(self, query: str, num_results: int = 10) -> SearchResponse:
        try:
            resp = self.session.get(
                self.base_url,
                params={"q": query, "source": "web"},
                timeout=self.timeout,
            )
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")
            results = []
            # Brave uses .snippet / .result - selectors change, so try both
            cards = soup.select("[data-type='web']") or soup.select(".snippet")
            for i, card in enumerate(cards, start=1):
                if len(results) >= num_results:
                    break
                link = card.select_one("a[href]")
                title_el = card.select_one(".title, .snippet-title")
                snippet_el = card.select_one(".snippet-description, .snippet-content")
                if not link:
                    continue
                results.append(SearchResult(
                    title=(title_el.get_text(strip=True) if title_el else link.get_text(strip=True)),
                    url=link.get("href", ""),
                    snippet=snippet_el.get_text(strip=True) if snippet_el else "",
                    position=i,
                ))
            time.sleep(self.delay)
            return SearchResponse(query=query, engine=self.name, results=results)
        except Exception as e:
            return SearchResponse(query=query, engine=self.name, error=str(e))
```

---

## 6. `engines/ecosia.py` — HTML, Bing-Backed

```python
# engines/ecosia.py
import time

import requests
from bs4 import BeautifulSoup

from .base import BaseEngine, SearchResult, SearchResponse

class EcosiaEngine(BaseEngine):
    name = "ecosia"
    needs_js = False
    base_url = "https://www.ecosia.org/search"

    def __init__(self, delay: float = 1.5, timeout: int = 15):
        self.delay = delay
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        })

    def search(self, query: str, num_results: int = 10) -> SearchResponse:
        try:
            resp = self.session.get(self.base_url, params={"q": query}, timeout=self.timeout)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")
            results = []
            for i, card in enumerate(soup.select(".result"), start=1):
                if len(results) >= num_results: break
                link = card.select_one("a[href]")
                snippet_el = card.select_one(".result__snippet, p")
                if not link: continue
                results.append(SearchResult(
                    title=link.get_text(strip=True),
                    url=link.get("href", ""),
                    snippet=snippet_el.get_text(strip=True) if snippet_el else "",
                    position=i,
                ))
            time.sleep(self.delay)
            return SearchResponse(query=query, engine=self.name, results=results)
        except Exception as e:
            return SearchResponse(query=query, engine=self.name, error=str(e))
```

---

## 7. `engines/google.py` — Playwright, Headless, CAPTCHA-Prone

Google blocks plain HTTP scraping. This one uses Playwright headless Chromium — same `search()` interface, different internals.

```python
# engines/google.py
# pip install playwright
# playwright install chromium
import time

from .base import BaseEngine, SearchResult, SearchResponse

class GoogleEngine(BaseEngine):
    name = "google"
    needs_js = True
    base_url = "https://www.google.com/search"

    def __init__(self, delay: float = 2.0, timeout: int = 30000, headless: bool = True):
        self.delay = delay
        self.timeout = timeout
        self.headless = headless
        self._playwright = None
        self._browser = None

    def _ensure_browser(self):
        if self._browser is not None:
            return
        from playwright.sync_api import sync_playwright
        self._playwright = sync_playwright().start()
        self._browser = self._playwright.chromium.launch(
            headless=self.headless,
            args=["--no-sandbox", "--disable-blink-features=AutomationControlled"],
        )

    def search(self, query: str, num_results: int = 10) -> SearchResponse:
        try:
            self._ensure_browser()
            page = self._browser.new_page(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
            )
            page.goto(f"{self.base_url}?q={query}&num={num_results}", timeout=self.timeout)
            # CAPTCHA / consent check - don't try to bypass, report it
            if "sorry" in page.url or "consent" in page.url or page.locator("text=not a robot").count() > 0:
                page.close()
                return SearchResponse(query=query, engine=self.name, error="CAPTCHA / consent wall - Google blocked headless request")
            page.wait_for_selector("div.g, div#search", timeout=10000)
            results = []
            for i, div in enumerate(page.query_selector_all("div.g"), start=1):
                if len(results) >= num_results:
                    break
                link = div.query_selector("a")
                title_el = div.query_selector("h3")
                snippet_el = div.query_selector("div.VwiC3b, div.IsZvec")
                if not link or not title_el:
                    continue
                results.append(SearchResult(
                    title=title_el.inner_text().strip(),
                    url=link.get_attribute("href") or "",
                    snippet=snippet_el.inner_text().strip() if snippet_el else "",
                    position=i,
                ))
            page.close()
            time.sleep(self.delay)
            return SearchResponse(query=query, engine=self.name, results=results)
        except Exception as e:
            return SearchResponse(query=query, engine=self.name, error=str(e))

    def close(self):
        if self._browser:
            self._browser.close()
        if self._playwright:
            self._playwright.stop()
```

**Honest note:** Google is the least reliable headless engine. DDG / Bing / Brave will work far more consistently. Use Google only for spot-checks, with `headless=False` if you hit CAPTCHA.

---

## 8. `run_search.py` — Glue: Constructor → Engine → `results.csv`

This is what ties v5 to the engines. It reuses the constructor to build queries, runs them through *one* engine, and writes a `results.csv` that v5 can diff.

```python
#!/usr/bin/env python3
"""
run_search.py - Glue between query constructor (v5) and headless engines.

  python run_search.py --input terms.csv --engine duckduckgo --output results_ddg.csv
  python run_search.py --input terms.csv --engine bing --num 10 --delay 1.5
  python run_search.py --input terms.csv --engine google --headless False --num 5
  python run_search.py --input terms.csv --engine duckduckgo,bing,brave --output results_all.csv
"""

import argparse
import csv
import sys
from pathlib import Path

# Import constructor pieces from v5 file (same folder)
sys.path.insert(0, str(Path(__file__).parent))
from query_constructor_v5 import load_terms, build_query, generate_all, generate_tested

from engines import get_engine, list_engines

def summarize_response(resp) -> tuple[str, str]:
    """
    Turn raw engine results into the two columns v5 expects:
      actual_heard, actual_hit
    Heuristic: use top-3 titles + snippets as the 'heard' signal.
    You can refine this later - e.g. keyword classify into Climate / Jan6 / etc.
    """
    if resp.error:
        return f"ERROR: {resp.error}", ""
    if not resp.results:
        return "No results returned", ""
    # actual_heard = top titles joined - human reads this to label it
    actual_heard = " | ".join(r.title for r in resp.results[:5])
    actual_hit = " | ".join(f"{r.title} - {r.snippet[:120]}" for r in resp.results[:3])
    return actual_heard, actual_hit

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input", "-i", required=True, help="terms.csv / terms.json")
    p.add_argument("--engine", "-e", default="duckduckgo", help=f"Comma-separated. Available: {list_engines()}")
    p.add_argument("--output", "-o", default="results.csv")
    p.add_argument("--mode", default="all", choices=["all", "tested"])
    p.add_argument("--num", type=int, default=10, help="Results per query")
    p.add_argument("--delay", type=float, default=1.5, help="Seconds between queries")
    p.add_argument("--headless", default="True", help="Google only: True/False")
    args = p.parse_args()

    terms = load_terms(Path(args.input))
    queries = generate_tested(terms) if args.mode == "tested" else generate_all(terms)
    print(f"Loaded {len(queries)} queries. Engines: {args.engine}")

    engine_names = [e.strip() for e in args.engine.split(",")]
    rows = []

    for engine_name in engine_names:
        print(f"\n=== Engine: {engine_name} ===")
        kwargs = {}
        if engine_name == "google":
            kwargs["headless"] = args.headless.lower() in ("true", "1", "yes")
            kwargs["delay"] = args.delay
        elif engine_name in ("duckduckgo", "bing", "brave", "ecosia"):
            kwargs["delay"] = args.delay

        engine = get_engine(engine_name, **kwargs)
        try:
            for i, q in enumerate(queries, start=1):
                print(f"  [{i}/{len(queries)}] {q.generated_query[:80]}...")
                resp = engine.search(q.generated_query, num_results=args.num)
                heard, hit = summarize_response(resp)
                rows.append({
                    "subject": q.subject,
                    "stage": q.stage,
                    "target": q.target,
                    "scope": q.scope,
                    "quoted": q.quoted,
                    "generated_query": q.generated_query,
                    "engine": engine_name,
                    "actual_heard": heard,
                    "actual_hit": hit,
                    "actual_notes": f"error={resp.error}" if resp.error else f"n_results={len(resp.results)}",
                })
        finally:
            engine.close()

    # Write results.csv - v5 can read this directly as --results
    fieldnames = ["subject", "stage", "target", "scope", "quoted", "generated_query",
                  "engine", "actual_heard", "actual_hit", "actual_notes"]
    with Path(args.output).open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nWrote {len(rows)} rows to {args.output}")

if __name__ == "__main__":
    main()
```

---

## Full Loop — Now Fully Automated

```bash
# 1. Install deps (only DDG/Bing/Brave/Ecosia need these)
pip install requests beautifulsoup4

# Google only:
pip install playwright
playwright install chromium

# 2. Build queries (v5) - or just use terms.csv directly
python query_constructor_v5.py --input terms.csv --mapping mapping.csv --output queries.csv

# 3. Run headless search on one engine
python run_search.py --input terms.csv --engine duckduckgo --output results_ddg.csv

# 4. Diff actual vs predicted, update mapping
python query_constructor_v5.py \
  --input terms.csv \
  --mapping mapping.csv \
  --results results_ddg.csv \
  --update-mapping mapping_v2.csv \
  --output report_ddg.csv

# 5. Same queries, different engine - compare engines
python run_search.py --input terms.csv --engine bing --output results_bing.csv
python run_search.py --input terms.csv --engine brave --output results_brave.csv

# 6. Compare: does Bing hear "Climate Criminals" where DDG hears "Jan 6"?
#    Just diff the two results files - they have identical generated_query keys
```

## Per-Engine Reality Check

| Engine | Needs JS? | Reliability headless | Notes |
| --- | --- | --- | --- |
| **DuckDuckGo** | No | High | Best starting point |
| **Bing** | No | High | Good, similar to DDG |
| **Brave** | No | Medium-High | Selectors change more often |
| **Ecosia** | No | Medium | Bing-backed, results similar to Bing |
| **Google** | Yes (Playwright) | Low-Medium | CAPTCHA / consent wall common, use sparingly |
