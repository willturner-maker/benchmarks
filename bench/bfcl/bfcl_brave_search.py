#!/usr/bin/env python3
"""Brave Search provider shim for BFCL's web_search categories (scope+ era, 2026-12-08).

WHY: the harness hardcodes SerpAPI (engine=duckduckgo, SERPAPI_API_KEY) in
`func_source_code/web_search.py`. The 23a plan excluded web_search for that reason;
the scope-completion decision (2026-12-08) adds the categories with this runtime
provider swap instead — the clone tree stays byte-identical (pin check), the
deviation lives in this repo and is disclosed in every published row.

DISCLOSED DEVIATION (travels with web_search leaves): board rows were produced with
SerpAPI/DuckDuckGo results; ours with Brave — different index/ranking, so our
web_search leaf is provider-mismatched against board rows (still far better than the
scorer's zero-fill for never-run categories: the agentic group carries 40% of the
Official Overall weight). Live web content is also non-reproducible across reruns —
the board has the same property.

INTEGRATION: `apply()` monkeypatches `WebSearchAPI.search_engine_query` with a
Brave-backed implementation preserving the harness contract:
  - signature (keywords, max_results=10, region="wt-wt") -> list of
    {title, href, body} (body only when self.show_snippet, as in the original)
  - failure contract: {"error": "..."} dict (the harness checks for an "error" key)
  - `fetch_url_content` is untouched (provider-agnostic: requests + BeautifulSoup)
The executor loads the class via importlib from sys.modules, so the class-object
patch is visible to every call site.

KEY HANDLING: the subscription key is read at RUNTIME from ~/.config/brave-keys.json
(field "search"; override with BFCL_BRAVE_KEYS_FILE). It is never copied into this
repo, any config, or any log. Fail-closed: apply() raises if the key is missing.

RATE LIMITS: Brave free/Data-for-AI tiers are 1 request/second. A process-global
lock enforces >= BFCL_BRAVE_MIN_INTERVAL (default 1.1 s) between calls even though
the harness generates with --num-threads 3. 429s are retried with Retry-After/
exponential backoff (bounded), then surfaced as the harness error shape.

Usage (from run_bfcl.sh / bfcl_splash.py): BFCL_BRAVE_SEARCH=1 + apply() before
bfcl_eval's cli() runs.
"""
import json
import os
import pathlib
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

BRAVE_ENDPOINT = "https://api.search.brave.com/res/v1/web/search"
BRAVE_KEYS_FILE = os.environ.get("BFCL_BRAVE_KEYS_FILE", "~/.config/brave-keys.json")
BRAVE_MIN_INTERVAL = float(os.environ.get("BFCL_BRAVE_MIN_INTERVAL", "1.1"))
BRAVE_MAX_COUNT = 20          # harness default max_results=10; cap is defensive
BRAVE_TIMEOUT = 15

# Harness region codes (SerpAPI `kl`) -> Brave `country` codes. Unmapped regions
# (incl. the default "wt-wt" = worldwide) omit country and let Brave decide.
REGION_MAP = {
    "us-en": "US", "gb-en": "GB", "au-en": "AU", "ca-en": "CA", "in-en": "IN",
    "de-de": "DE", "fr-fr": "FR", "jp-jp": "JP", "br-pt": "BR", "it-it": "IT",
    "es-es": "ES", "nl-nl": "NL", "se-se": "SE", "ch-de": "CH", "at-de": "AT",
    "ie-en": "IE", "nz-en": "NZ", "sg-en": "SG", "hk-tzh": "HK", "tw-tzh": "TW",
}

_lock = threading.Lock()
_last_call = [0.0]


def load_key() -> str:
    p = pathlib.Path(BRAVE_KEYS_FILE).expanduser()
    if not p.is_file():
        raise SystemExit(
            f"FATAL: BFCL_BRAVE_SEARCH=1 but brave key file missing: {p} — "
            "web_search categories need it (never-run categories zero-fill 40% "
            "of the Official Overall weight; refusing to run them keyless)")
    try:
        d = json.load(open(p))
    except Exception as e:
        raise SystemExit(f"FATAL: cannot parse {p}: {e}")
    key = d.get("search")
    if not key:
        raise SystemExit(f"FATAL: {p} has no 'search' field")
    return key


def _throttle():
    with _lock:
        wait = BRAVE_MIN_INTERVAL - (time.monotonic() - _last_call[0])
        if wait > 0:
            time.sleep(wait)
        _last_call[0] = time.monotonic()


def _brave_query(key: str, keywords: str, max_results: int, region: str) -> list:
    """One Brave web-search call -> harness-shaped results (title/href/body)."""
    params = {"q": keywords, "count": str(min(max_results, BRAVE_MAX_COUNT))}
    country = REGION_MAP.get((region or "").lower())
    if country:
        params["country"] = country
    url = BRAVE_ENDPOINT + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={
        "X-Subscription-Token": key,
        "Accept": "application/json",
        "Accept-Encoding": "identity",
    })
    backoff, attempts = 2.0, 0
    while True:
        attempts += 1
        _throttle()
        try:
            with urllib.request.urlopen(req, timeout=BRAVE_TIMEOUT) as resp:
                data = json.load(resp)
            break
        except urllib.error.HTTPError as e:
            body = ""
            try:
                body = e.read().decode("utf-8", "replace")[:200]
            except Exception:
                pass
            if e.code == 429 and attempts <= 5:
                retry_after = e.headers.get("Retry-After")
                delay = float(retry_after) if (retry_after or "").replace(".", "", 1).isdigit() else backoff
                print(f"[bfcl-brave-shim] 429 rate-limited; sleeping {delay:.1f}s (attempt {attempts})",
                      file=sys.stderr, flush=True)
                time.sleep(delay)
                backoff = min(backoff * 2, 16)
                continue
            if 500 <= e.code < 600 and attempts <= 3:
                time.sleep(backoff)
                backoff = min(backoff * 2, 16)
                continue
            raise RuntimeError(f"Brave HTTP {e.code}: {body or e.reason}")
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            if attempts <= 3:
                time.sleep(backoff)
                backoff = min(backoff * 2, 16)
                continue
            raise RuntimeError(f"Brave transport failure: {e}")
    if "web" not in data:
        raise RuntimeError(f"Brave response without 'web' key: {str(data)[:200]}")
    out = []
    for r in (data["web"].get("results") or [])[:max_results]:
        out.append({"title": r.get("title", ""), "href": r.get("url", ""),
                    "body": r.get("description", "") or ""})
    return out


def apply() -> None:
    """Monkeypatch the harness's WebSearchAPI.search_engine_query to Brave. Idempotent."""
    key = load_key()
    from bfcl_eval.eval_checker.multi_turn_eval.func_source_code import web_search as ws_mod

    if getattr(ws_mod.WebSearchAPI.search_engine_query, "_bfcl_brave", False):
        return  # already patched

    def search_engine_query(self, keywords: str, max_results=None, region=None):
        if max_results is None:
            max_results = 10
        if region is None:
            region = "wt-wt"
        t0 = time.monotonic()
        try:
            results = _brave_query(key, keywords, max_results, region)
        except Exception as e:
            # harness contract: a dict with an "error" key on failure
            print(f"[bfcl-brave-shim] search failure for {keywords[:60]!r}: {e}",
                  file=sys.stderr, flush=True)
            return {"error": f"Search failed ({e}). Please try again later."}
        shaped = []
        for r in results:
            item = {"title": r["title"], "href": r["href"]}
            if self.show_snippet:
                item["body"] = r["body"]
            shaped.append(item)
        print(f"[bfcl-brave-shim] q={keywords[:60]!r} region={region} -> {len(shaped)} results "
              f"in {time.monotonic() - t0:.2f}s", file=sys.stderr, flush=True)
        return shaped

    search_engine_query._bfcl_brave = True
    ws_mod.WebSearchAPI.search_engine_query = search_engine_query
    print("[bfcl-brave-shim] web_search provider: Brave (board rows use SerpAPI/DuckDuckGo — "
          "disclosed provider-mismatch deviation; key read at runtime, never stored)", flush=True)


if __name__ == "__main__":
    # standalone smoke: one live query, no model involved
    apply()
    from bfcl_eval.eval_checker.multi_turn_eval.func_source_code.web_search import WebSearchAPI
    api = WebSearchAPI()
    out = api.search_engine_query("Python 3.13 release date", 5)
    print(json.dumps(out, indent=1)[:600])
