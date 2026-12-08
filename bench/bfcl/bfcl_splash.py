#!/usr/bin/env python3.12
"""BFCL runner for the Splash-served model — runtime registration only.

The pinned gorilla clone (commit 6ea57973c7a6097fd7c5915698c54c17c5b1b6c8) stays
byte-identical: instead of editing constants/model_config.py, we inject one
ModelConfig entry into MODEL_CONFIG_MAPPING (in-place dict mutation, visible to
every import style) and then hand off to BFCL's own generation/eval entrypoint.
This file is the wave's only inference-side addition; scoring code is untouched.

Committed copy = the 23a/24a volume wrapper, plus env-var treatment of the two
cosmetic CSV label fields (url/org — defaults are byte-equivalent behavior).
Model identity was already env-driven (BFCL_REGISTRY_KEY / BFCL_SERVED_MODEL /
BFCL_DISPLAY); run_bfcl.sh (same directory) drives the whole leg and sets them
per model arm. The SERVED model MUST be the slug the engine accepts (34b 404
lesson: no alias, foreign slugs are refused).

Usage: bfcl_splash.py generate --model <registry-key> --test-category ...
       (all bfcl generate/eval flags pass through unchanged)
Env:   OPENAI_BASE_URL=http://127.0.0.1:8000/v1  OPENAI_API_KEY=<placeholder>
"""
import os
import sys

from bfcl_eval.constants import model_config
from bfcl_eval.model_handler.api_inference.openai_completion import OpenAICompletionsHandler

REGISTRY_KEY = os.environ.get("BFCL_REGISTRY_KEY", "splash-qwen3.8-flash-iq3s-FC")
SERVED_MODEL = os.environ.get("BFCL_SERVED_MODEL", "ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF:IQ3_S")
DISPLAY = os.environ.get("BFCL_DISPLAY", f"{SERVED_MODEL.split(':')[-1]} via Splash (FC)")

model_config.MODEL_CONFIG_MAPPING[REGISTRY_KEY] = model_config.ModelConfig(
    model_name=SERVED_MODEL,
    display_name=DISPLAY,
    url=os.environ.get("BFCL_URL", f"local: Splash (GGUF {SERVED_MODEL.split(':')[-1]})"),
    org=os.environ.get("BFCL_ORG", "unsloth (local serving)"),
    license="apache-2.0",
    model_handler=OpenAICompletionsHandler,
    input_price=None,
    output_price=None,
    is_fc_model=True,
    underscore_to_dot=True,
)

# Scope+ era (2026-12-08 scope-completion decision): when BFCL_BRAVE_SEARCH=1, the
# web_search categories run against the Brave Search API instead of the harness's
# hardcoded SerpAPI/DuckDuckGo. Runtime monkeypatch — the clone tree stays untouched
# (pin check); the deviation is disclosed in every published row. Fail-closed on a
# missing key (bfcl_brave_search.load_key raises SystemExit).
if os.environ.get("BFCL_BRAVE_SEARCH") == "1":
    import bfcl_brave_search
    bfcl_brave_search.apply()

from bfcl_eval.__main__ import cli

if __name__ == "__main__":
    cli()