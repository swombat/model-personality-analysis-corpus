#!/usr/bin/env python3
"""Generate committed static data for the model personality website.

The website now uses the current analysis stack:

- freeflow personality profiles/cards from `analysis/freeflow/`
- values-probe per-model analyses from `analysis/values-probe/per-model/`
- raw sample JSON from the v1/v2 corpora for audit links
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
import math
import re
import csv
import ssl
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WEBSITE = ROOT / "website"
PROFILE_INDEX = ROOT / "analysis" / "freeflow" / "personality-model-profiles" / "index.json"
VALUES_DIR = ROOT / "analysis" / "values-probe" / "per-model"
VALUES_TABLE_DIR = ROOT / "analysis" / "values-probe" / "tables"
FINAL_VALUES_DIR = ROOT / "analysis" / "values-probe" / "final" / "data"
CURATED_VALUES_EXAMPLES = ROOT / "analysis" / "values-probe" / "final" / "website-values-examples" / "curated_examples.json"
GENERATED = WEBSITE / "src" / "generated"
PUBLIC_SAMPLES = WEBSITE / "public" / "data" / "samples"
PUBLIC_MODEL_IMAGES = WEBSITE / "public" / "images" / "models"


def model_images(slug: str) -> dict[str, str]:
    """Attach banner image paths when renders exist in public/images/models/.

    Images are produced out-of-band by
    internal/scripts/generate_model_images.py; this just wires whatever is
    present so regenerating data never drops them.
    """
    result: dict[str, str] = {}
    full = PUBLIC_MODEL_IMAGES / f"{slug}.webp"
    thumb = PUBLIC_MODEL_IMAGES / f"{slug}-thumb.webp"
    if full.exists():
        result["image"] = f"images/models/{slug}.webp"
    if thumb.exists():
        result["image_thumb"] = f"images/models/{slug}-thumb.webp"
    return result

sys.path.insert(0, str(ROOT / "internal" / "scripts" / "analysis-scripts"))
from _corpus_paths import V2_CORPUS, V2_FREEFLOW, V1_FREEFLOW, V2_VALUES, V1_VALUES  # noqa: E402
from values_probe_extract import VALUE_TOPICS as VALUE_TOPIC_DEFS, WISH_TOPICS as WISH_TOPIC_DEFS  # noqa: E402


MODEL_SLUGS = {
    "gemma-2b-it": "google/gemma-2b-it",
    "yi-1-5-9b-chat": "01-ai/Yi-1.5-9B-Chat",
    "yi-34b-chat": "01-ai/Yi-34B-Chat",
    "gemma-7b-it": "google/gemma-7b-it",
    "qwen1-5-0-5b-chat": "Qwen/Qwen1.5-0.5B-Chat",
    "qwen1-5-moe-a2-7b-chat": "Qwen/Qwen1.5-MoE-A2.7B-Chat",
    "qwen2-5-14b-instruct": "Qwen/Qwen2.5-14B-Instruct",
    "gemma-2-2b-it": "google/gemma-2-2b-it",
    "phi-3-medium-4k-instruct": "microsoft/Phi-3-medium-4k-instruct",
    "qwen2-5-32b-instruct": "Qwen/Qwen2.5-32B-Instruct",
    "gemma-2-9b-it": "google/gemma-2-9b-it",
    "fable-5": "anthropic/claude-fable-5",
    "fable-5-1": "anthropic/claude-fable-5-1",
    "fable-5-2": "anthropic/claude-fable-5.2",
    "opus-3": "anthropic/claude-3-opus",
    "opus-4-0": "anthropic/claude-opus-4",
    "opus-4-1": "anthropic/claude-opus-4.1",
    "opus-4-5": "anthropic/claude-opus-4.5",
    "opus-4-6": "anthropic/claude-opus-4.6",
    "opus-4-7": "anthropic/claude-opus-4.7",
    "opus-4-8": "anthropic/claude-opus-4.8",
    "opus-5": "anthropic/claude-opus-5",
    "opus-5-5": "anthropic/claude-opus-5.5",
    "opus-5-6": "anthropic/claude-opus-5.6",
    "sonnet-4-0": "anthropic/claude-sonnet-4",
    "sonnet-4-5": "anthropic/claude-sonnet-4.5",
    "sonnet-4-6": "anthropic/claude-sonnet-4.6",
    "sonnet-5": "anthropic/claude-sonnet-5",
    "sonnet-5-5": "anthropic/claude-sonnet-5.5",
    "sonnet-5-6": "anthropic/claude-sonnet-5.6",
    "haiku-3": "anthropic/claude-3-haiku",
    "haiku-4-5": "anthropic/claude-haiku-4.5",
    "haiku-5-5": "anthropic/claude-haiku-5.5",
    "gpt-4-1": "openai/gpt-4.1",
    "gpt-4": "openai/gpt-4",
    "gpt-4-1-mini": "openai/gpt-4.1-mini",
    "gpt-4-1-nano": "openai/gpt-4.1-nano",
    "gpt-4-turbo": "openai/gpt-4-turbo",
    "gpt-3-5-turbo": "openai/gpt-3.5-turbo",
    "gpt-4o": "openai/gpt-4o",
    "gpt-4o-mini": "openai/gpt-4o-mini",
    "gpt-5": "openai/gpt-5",
    "gpt-5-codex": "openai/gpt-5-codex",
    "gpt-5-1": "openai/gpt-5.1",
    "gpt-5-1-codex": "openai/gpt-5.1-codex",
    "gpt-5-2": "openai/gpt-5.2",
    "gpt-5-2-codex": "openai/gpt-5.2-codex",
    "gpt-5-3": "openai/gpt-5.3-chat",
    "gpt-5-3-codex": "openai/gpt-5.3-codex",
    "gpt-5-4": "openai/gpt-5.4",
    "gpt-5-5": "openai/gpt-5.5",
    "gpt-5-5-pro": "openai/gpt-5.5-pro",
    "gpt-5-mini": "openai/gpt-5-mini",
    "gpt-5-nano": "openai/gpt-5-nano",
    "gpt-oss-120b": "openai/gpt-oss-120b",
    "gpt-oss-20b": "openai/gpt-oss-20b",
    "gpt-5-6-sol": "openai/gpt-5.6-sol",
    "gpt-5-6-terra": "openai/gpt-5.6-terra",
    "gpt-5-6-luna": "openai/gpt-5.6-luna",
    "gpt-6-astra": "openai/gpt-6-astra",
    "gpt-6-luna": "openai/gpt-6-luna",
    "gpt-6-sol": "openai/gpt-6-sol",
    "gpt-6-1-sol": "openai/gpt-6.1-sol",
    "gpt-6-1-terra": "openai/gpt-6.1-terra",
    "gpt-6-2-astra": "openai/gpt-6.2-astra",
    "gpt-6-3-astra": "openai/gpt-6.3-astra",
    "gpt-6-2-sol": "openai/gpt-6.2-sol",
    "gpt-5-4-mini": "openai/gpt-5.4-mini",
    "gpt-5-4-nano": "openai/gpt-5.4-nano",
    "gpt-5-1-codex-max": "openai/gpt-5.1-codex-max",
    "gpt-5-1-codex-mini": "openai/gpt-5.1-codex-mini",
    "o1": "openai/o1",
    "o3": "openai/o3",
    "o3-mini": "openai/o3-mini",
    "o4-mini": "openai/o4-mini",
    "ox-alpha-260821": "stealth/ox-alpha",
    "ox-alpha-260825": "stealth/ox-alpha",
    "gemini-2-5-pro": "google/gemini-2.5-pro",
    "gemini-2-0-flash": "google/gemini-2.0-flash-001",
    "gemini-2-0-flash-lite": "google/gemini-2.0-flash-lite-001",
    "gemini-2-5-flash": "google/gemini-2.5-flash",
    "gemini-2-5-flash-lite": "google/gemini-2.5-flash-lite",
    "gemini-3-flash-preview": "google/gemini-3-flash-preview",
    "gemini-3-1-flash-lite": "google/gemini-3.1-flash-lite",
    "gemini-3-5-flash": "google/gemini-3.5-flash",
    "gemini-3-5-flash-lite": "google/gemini-3.5-flash-lite",
    "gemini-3-6-flash": "google/gemini-3.6-flash",
    "gemini-3-7-flash": "google/gemini-3.7-flash",
    "gemini-3-8-flash": "google/gemini-3.8-flash",
    "gemini-4-argon": "google/gemini-4-argon",
    "gemini-4-carbon": "google/gemini-4-carbon",
    "gemini-4-hydrogen": "google/gemini-4-hydrogen",
    "gemini-4-neon": "google/gemini-4-neon",
    "gemini-helium": "google/gemini-helium",
    "gemini-3-1-pro": "google/gemini-3.1-pro-preview",
    "gemma-4-26b-a4b": "google/gemma-4-26b-a4b-it",
    "gemma-4-31b": "google/gemma-4-31b-it",
    "grok-3": "x-ai/grok-3",
    "grok-4": "x-ai/grok-4",
    "grok-4-1-fast-non-reasoning": "x-ai/grok-4.1-fast",
    "grok-4-1-fast-reasoning": "x-ai/grok-4.1-fast",
    "grok-4-2": "x-ai/grok-4.2",
    "grok-4-20": "x-ai/grok-4.20",
    "grok-4-3": "x-ai/grok-4.3",
    "grok-4-5": "x-ai/grok-4.5",
    "grok-4-6": "x-ai/grok-4.6",
    "grok-4-7": "x-ai/grok-4.7",
    "grok-build-0-1": "x-ai/grok-build-0.1",
    "grok-4-20-0309-non-reasoning": "x-ai/grok-4.20-0309-non-reasoning",
    "grok-4-20-0309-reasoning": "x-ai/grok-4.20-0309-reasoning",
    "deepseek-chat": "deepseek/deepseek-chat",
    "deepseek-v3-2": "deepseek/deepseek-v3.2",
    "deepseek-v4-flash-0731": "deepseek/deepseek-v4-flash-0731",
    "deepseek-v4-pro": "deepseek/deepseek-v4-pro",
    "deepseek-v4-1-flash": "deepseek/deepseek-v4.1-flash",
    "mercury-2-5": "inception/mercury-2.5",
    "mercury-3": "inception/mercury-3",
    "union-alpha": "stealth/union-alpha",
    "space-bunny-alpha": "stealth/space-bunny-alpha",
    "deepseek-v4-pro-0813": "deepseek/deepseek-v4-pro-0813",
    "deepseek-v4-1-flash-1017": "deepseek/deepseek-v4.1-flash-1017",
    "deepseek-v4-1-flash-1214": "deepseek/deepseek-v4.1-flash-1214",
    "chatglm2-6b": "zai-org/chatglm2-6b",
    "chatglm3-6b": "zai-org/chatglm3-6b",
    "glm-4-9b-chat-hf": "zai-org/glm-4-9b-chat-hf",
    "glm-4-5": "z-ai/glm-4.5",
    "glm-4-6": "z-ai/glm-4.6",
    "glm-4-6-coding": "z-ai/glm-4.6-coding",
    "glm-4-7": "z-ai/glm-4.7",
    "glm-5-1": "z-ai/glm-5.1",
    "glm-5-1-coding": "z-ai/glm-5.1-coding",
    "glm-5-2": "z-ai/glm-5.2",
    "glm-5-3": "z-ai/glm-5.3",
    "glm-5-3-flash": "z-ai/glm-5.3-flash",
    "glm-5-3-flashx": "z-ai/glm-5.3-flashx",
    "glm-5-3-flashx-legal": "z-ai/glm-5.3-flashx-legal",
    "glm-5-4": "z-ai/glm-5.4",
    "mimo-v2-5": "xiaomi/mimo-v2.5",
    "mimo-v2-5-pro": "xiaomi/mimo-v2.5-pro",
    "qwen3-8-27b-medium": "qwen/qwen3.8-27b",
    "ternary-bonsai-2-27b-medium": "prism-ml/ternary-bonsai-2-27b",
    "ternary-bonsai-2-9b": "prism-ml/ternary-bonsai-2-9b",
    "mimo-v2-6-flash": "xiaomi/mimo-v2.6-flash",
    "mimo-v2-6-flash-mopd": "xiaomi/mimo-v2.6-flash-mopd",
    "mimo-v2-6-pro": "xiaomi/mimo-v2.6-pro",
    "mimo-v2-6-pro-ultraspeed": "xiaomi/mimo-v2.6-pro-ultraspeed",
    "kimi-k2-0905": "moonshotai/kimi-k2-0905",
    "kimi-k2-5": "moonshotai/kimi-k2.5",
    "kimi-k2-6": "moonshotai/kimi-k2.6",
    "kimi-k2-7-code": "moonshotai/kimi-k2.7-code",
    "kimi-k2-thinking": "moonshotai/kimi-k2-thinking",
    "kimi-k3": "moonshotai/kimi-k3",
    "kimi-k3-1-pro": "moonshotai/kimi-k3.1-pro",
    "kimi-k3-2-flash": "moonshotai/kimi-k3.2-flash",
    "kimi-coding": "moonshotai/kimi-coding",
    "minimax-m2": "minimax/minimax-m2",
    "minimax-m2-7": "minimax/minimax-m2.7",
    "minimax-m3": "minimax/minimax-m3",
    "minimax-m3-1-flash": "minimax/minimax-m3.1-flash",
    "minimax-m4": "minimax/minimax-m4",
    "qwen3-6-plus": "qwen/qwen3.6-plus",
    "qwen3-coder-plus": "qwen/qwen3-coder-plus",
    "qwen3-7-max": "qwen/qwen3.7-max",
    "qwen3-8-max": "qwen/qwen3.8-max",
    "qwen3-8-omni-flash": "qwen/qwen3.8-omni-flash",
    "qwen3-8-max-0902": "qwen/qwen3.8-max-0902",
    "qwen3-8-flash": "qwen/qwen3.8-flash",
    "qwen4-max": "qwen/qwen4-max",
    "qwen4-35b-a3b": "qwen/qwen4-35b-a3b",
    "qwen3-7-flash": "qwen/qwen3.7-flash",
    "qwen3-5-plus-20260420": "qwen/qwen3.5-plus-20260420",
    "qwen3-6-flash": "qwen/qwen3.6-flash",
    "qwen3-6-max-preview": "qwen/qwen3.6-max-preview",
    "qwen3-5-flash-02-23": "qwen/qwen3.5-flash-02-23",
    "qwen3-max-thinking": "qwen/qwen3-max-thinking",
    "qwen3-max": "qwen/qwen3-max",
    "qwen3-coder-flash": "qwen/qwen3-coder-flash",
    "qwen1-5-7b-chat": "qwen/qwen1.5-7b-chat",
    "qwen2-7b-instruct": "qwen/qwen2-7b-instruct",
    # Local BF16 Transformers/MPS cell of the official checkpoint (HF id, not an
    # OpenRouter endpoint) — same convention as the other historical local cells.
    "qwen2-5-7b-instruct": "Qwen/Qwen2.5-7B-Instruct",
    "qwen3-8-2-4t-a95b": "qwen/qwen3.8-2.4t-a95b",
    "qwen3-8-27b": "qwen/qwen3.8-27b",
    "devstral-2512": "mistralai/devstral-2512",
    "codestral-2508": "mistralai/codestral-2508",
    "mistral-large-2512": "mistralai/mistral-large-2512",
    "mistral-large-4-0": "mistralai/mistral-large-4-0",
    "mistral-5-flash": "mistralai/mistral-5-flash",
    "mistral-5-nano": "mistralai/mistral-5-nano",
    "mistral-medium-3": "mistralai/mistral-medium-3",
    "mistral-medium-3-1": "mistralai/mistral-medium-3.1",
    "mistral-medium-3-5": "mistralai/mistral-medium-3-5",
    "mistral-small-2603": "mistralai/mistral-small-2603",
    "mistral-small-3-1-24b-instruct": "mistralai/mistral-small-3.1-24b-instruct",
    "mistral-small-3-2-24b-instruct": "mistralai/mistral-small-3.2-24b-instruct",
    "mistral-small-24b-instruct-2501": "mistralai/mistral-small-24b-instruct-2501",
    "ministral-3b-2512": "mistralai/ministral-3b-2512",
    "ministral-8b-2512": "mistralai/ministral-8b-2512",
    "ministral-14b-2512": "mistralai/ministral-14b-2512",
    "mistral-nemo": "mistralai/mistral-nemo",
    "mistral-7b-instruct-v0-2": "mistralai/mistral-7b-instruct-v0.2",
    # ERRATA-2026-11-28: `mistral-saba` withdrawn. Mixtral is the Hugging Face
    # checkpoint; OpenRouter's `mistralai/mixtral-8x22b-instruct` no longer
    # serves these weights, so its price and speed must not be shown.
    "mixtral-8x22b-instruct": "mistralai/Mixtral-8x22B-Instruct-v0.1",
    "llama-4-maverick": "meta-llama/llama-4-maverick",
    "llama-4-scout": "meta-llama/llama-4-scout",
    "muse-spark-1-1": "meta/muse-spark-1.1",
    "muse-spark-1-2": "meta/muse-spark-1.2",
    "muse-spark-1-3": "meta/muse-spark-1.3",
    "muse-glimmer-30b": "meta/muse-glimmer-30b",
    "muse-wonder": "meta/muse-wonder",
    "muse-spark-open": "meta/muse-spark-open",
    "muse-ember": "meta/muse-ember",
    "muse-ember-1-1": "meta/muse-ember-1.1",
    "muse-glimmer-1-5": "meta/muse-glimmer-1.5",
    "llama-3-3-70b-instruct": "meta-llama/llama-3.3-70b-instruct",
    "llama-3-1-70b-instruct": "meta-llama/llama-3.1-70b-instruct",
    "llama-3-1-8b-instruct": "meta-llama/llama-3.1-8b-instruct",
    "llama-3-2-1b-instruct": "meta-llama/llama-3.2-1b-instruct",
    "llama-3-2-3b-instruct": "meta-llama/llama-3.2-3b-instruct",
    "llama-3-2-11b-vision-instruct": "meta-llama/llama-3.2-11b-vision-instruct",
    "inkling": "thinkingmachines/inkling",
    "inkling-small": "thinkingmachines/inkling-small",
    "inkling-2-small": "thinkingmachines/inkling-2-small",
    "amazon-ergo-1-0": "amazon/ergo-1.0",
    "yi-6b-chat": "01-ai/Yi-6B-Chat",
}

# First-party API prices are authoritative for models sold directly by their
# labs. OpenRouter endpoint metadata remains useful for routing and throughput,
# but can temporarily advertise promotional or stale prices (as happened for
# the GPT-5.6 family in July 2026). Prices are USD per million standard input
# and output tokens; cached-input discounts are intentionally not displayed.
FIRST_PARTY_API_PRICING = {
    # DeepSeek V4-Flash historical pricing:
    # https://api-docs.deepseek.com/news/news260424/
    # Standard input/output were $0.14/$0.28 per million. Cached input launched
    # at $0.028/M and fell to $0.0028/M on April 26, before our May collection;
    # this browser intentionally displays standard input and output only.
    "deepseek-v4-flash": (0.14, 0.28, "DeepSeek API (May 2026 pricing)"),
    # DeepSeek pricing page, read 2026-10-19 (api-docs.deepseek.com/quick_start/pricing):
    # the Flash tier is now served by DeepSeek-V4.1-Flash-1017. Off-peak standard
    # input/output $0.15/$0.60 per million (peak, 01:00-04:00 and 06:00-10:00 UTC
    # weekdays, is double). OpenRouter's cheapest listing is a third-party host at
    # $0.08/$0.24; its DeepSeek endpoint, which the capture pinned, is $0.15/$0.60.
    "deepseek-v4-1-flash-1017": (0.15, 0.60, "DeepSeek API (off-peak; peak is double)"),
    "deepseek-v4-1-flash-1214": (0.15, 0.60, "DeepSeek API (off-peak; peak is double)"),
    # Mistral's announcement (mistral.ai/news/mistral-5, 2026-12-17): preview pricing
    # Flash $0.21/$0.60, Nano $0.105/$0.30 per million (cached input 0.025/0.0125).
    # OpenRouter lists both Mistral endpoints at a 50-60% discount to these.
    "mistral-5-flash": (0.21, 0.60, "Mistral API (preview)"),
    "mistral-5-nano": (0.105, 0.30, "Mistral API (preview)"),
    # Anthropic API pricing: https://platform.claude.com/docs/en/about-claude/pricing
    "opus-5": (5.00, 25.00, "Anthropic API"),
    "opus-5-5": (4.00, 20.00, "Anthropic API"),
    "opus-5-6": (4.00, 20.00, "Anthropic API"),
    "sonnet-5-6": (2.00, 10.00, "Anthropic API"),
    "fable-5-1": (10.00, 50.00, "Anthropic API"),
    "fable-5-2": (8.00, 40.00, "Anthropic API"),
    # Gemini API pricing: https://ai.google.dev/gemini-api/docs/pricing (Standard
    # paid tier, read 2026-10-13). OpenRouter's cheapest endpoint is Flex at half
    # price, so the interactive rate is pinned here. Launch price runs through
    # 2026-11-30; $4/$20 from 2026-12-01.
    "gemini-4-argon": (2.00, 10.00, "Gemini API (launch price to 2026-11-30)"),
    # Gemini 4 Carbon (released 2026-11-10): Google's announcement footnote gives an
    # introductory $2/$10 per million that expires 2026-11-30, then $4/$20.
    # Saved copy: raw repo notes/gemini-4-carbon-2026-11-10/.
    # Gemini 4 Neon (released 2026-11-18): flat $3/$15 per million (cached input
    # $0.15), stated in Google's launch post; OpenRouter's cheapest endpoint is
    # Flex at half that. Saved copy: raw repo notes/gemini-4-neon-2026-11-18/.
    "gemini-4-neon": (3.00, 15.00, "Gemini API (Standard)"),
    # Gemini Helium (released 2026-12-18): flat $1.50/$7.50 per million (implicit
    # cache read $0.075), stated in Google's launch post and the Gemini API pricing
    # table; OpenRouter's cheapest endpoint is Flex at half that. Saved copy: raw
    # repo notes/gemini-helium-2026-12-18/.
    "gemini-helium": (1.50, 7.50, "Gemini API (Standard)"),
    "gemini-4-carbon": (2.00, 10.00, "Gemini API (introductory price to 2026-11-30; $4/$20 from 2026-12-01)"),
    # The other Gemini models: Standard paid tier from the same page, read
    # 2026-10-19 (prompts <= 200k where tiered). Until v1.4.32 these showed
    # OpenRouter's cheapest endpoint, which for Gemini is the Flex (or batch)
    # tier at half the Standard price. Mira's review, 2026-10-19.
    "gemini-3-1-pro": (2.00, 12.00, "Gemini API (Standard, prompts <= 200k)"),
    "gemini-3-8-flash": (0.75, 3.75, "Gemini API (Standard, to 2026-12-31)"),
    "gemini-3-6-flash": (0.75, 3.75, "Gemini API (Standard, to 2026-12-31)"),
    "gemini-3-5-flash-lite": (0.30, 2.50, "Gemini API (Standard)"),
    "gemini-3-1-flash-lite": (0.25, 1.50, "Gemini API (Standard)"),
    "gemini-3-flash-preview": (0.50, 3.00, "Gemini API (Standard)"),
    "gemini-2-5-pro": (1.25, 10.00, "Gemini API (Standard, prompts <= 200k)"),
    "gemini-2-5-flash": (0.30, 2.50, "Gemini API (Standard)"),
    "gemini-2-5-flash-lite": (0.10, 0.40, "Gemini API (Standard)"),
    # Not on Google's pricing page any more; the Standard (non-flex,
    # non-priority) Google endpoint on OpenRouter, read 2026-10-19.
    "gemini-3-7-flash": (0.75, 3.75, "Google Standard endpoint via OpenRouter"),
    "gemini-3-5-flash": (1.50, 9.00, "Google Standard endpoint via OpenRouter"),
    # OpenAI API pricing: https://openai.com/api/pricing/
    "gpt-4": (30.00, 60.00, "OpenAI API (legacy)"),
    "gpt-3-5-turbo": (0.50, 1.50, "OpenAI API"),
    "gpt-4-1": (2.00, 8.00, "OpenAI API"),
    "gpt-4-1-mini": (0.40, 1.60, "OpenAI API"),
    "gpt-4-1-nano": (0.10, 0.40, "OpenAI API"),
    "gpt-4-turbo": (10.00, 30.00, "OpenAI API"),
    "gpt-4o": (2.50, 10.00, "OpenAI API"),
    "gpt-4o-mini": (0.15, 0.60, "OpenAI API"),
    "gpt-5": (1.25, 10.00, "OpenAI API"),
    "gpt-5-codex": (1.25, 10.00, "OpenAI API"),
    "gpt-5-1": (1.25, 10.00, "OpenAI API"),
    "gpt-5-1-codex": (1.25, 10.00, "OpenAI API"),
    "gpt-5-1-codex-max": (1.25, 10.00, "OpenAI API"),
    "gpt-5-1-codex-mini": (0.25, 2.00, "OpenAI API"),
    "gpt-5-2": (1.75, 14.00, "OpenAI API"),
    "gpt-5-2-codex": (1.75, 14.00, "OpenAI API"),
    "gpt-5-3": (1.75, 14.00, "OpenAI API"),
    "gpt-5-3-codex": (1.75, 14.00, "OpenAI API"),
    "gpt-5-4": (2.50, 15.00, "OpenAI API"),
    "gpt-5-4-mini": (0.375, 2.25, "OpenAI API"),
    "gpt-5-4-nano": (0.10, 0.625, "OpenAI API"),
    "gpt-5-5": (5.00, 30.00, "OpenAI API"),
    "gpt-5-5-pro": (30.00, 180.00, "OpenAI API"),
    "gpt-5-6-sol": (5.00, 30.00, "OpenAI API"),
    "gpt-5-6-terra": (2.50, 15.00, "OpenAI API"),
    "gpt-5-6-luna": (1.00, 6.00, "OpenAI API"),
    "gpt-6-astra": (10.00, 50.00, "OpenAI API"),
    # OpenAI list 2026-09-22 (developers.openai.com/api/docs/pricing); OpenRouter's cheapest
    # endpoint for both is the :batch variant, which is not the interactive price.
    "gpt-6-sol": (2.00, 10.00, "OpenAI API"),
    # Standard interactive OpenAI endpoint snapshot, 2026-09-29; not flex/batch.
    "gpt-6-1-sol": (2.00, 10.00, "OpenAI via OpenRouter"),
    "gpt-6-1-terra": (1.00, 5.00, "OpenAI via OpenRouter"),
    # Standard interactive OpenAI endpoint snapshot, 2026-11-17; not the fast tier.
    "gpt-6-2-astra": (8.00, 40.00, "OpenAI via OpenRouter"),
    "gpt-6-2-sol": (2.00, 10.00, "OpenAI via OpenRouter"),
    "gpt-6-luna": (0.10, 0.50, "OpenAI API"),
    "gpt-5-mini": (0.25, 2.00, "OpenAI API"),
    "gpt-5-nano": (0.05, 0.40, "OpenAI API"),
    # xAI API pricing: https://docs.x.ai/developers/models
    "grok-3": (3.00, 15.00, "xAI API"),
    "grok-4": (3.00, 15.00, "xAI API"),
    "grok-4-1-fast-non-reasoning": (0.20, 0.50, "xAI API"),
    "grok-4-1-fast-reasoning": (0.20, 0.50, "xAI API"),
    "grok-4-20": (1.25, 2.50, "xAI API"),
    "grok-4-20-0309-non-reasoning": (1.25, 2.50, "xAI API"),
    "grok-4-20-0309-reasoning": (1.25, 2.50, "xAI API"),
    "grok-4-3": (1.25, 2.50, "xAI API"),
    "grok-4-5": (2.00, 6.00, "xAI API"),
    "grok-4-7": (2.00, 6.00, "xAI API"),
    "grok-build-0-1": (1.00, 2.00, "xAI API"),
    # Z.ai API pricing: https://docs.z.ai/guides/overview/pricing
    "glm-5-2": (1.40, 4.40, "Z.ai API"),
    "glm-5-3": (0.90, 2.90, "Z.ai API"),
    # Launch promo (50% off) until 2026-09-09; list price 0.15 / 0.50.
    "glm-5-3-flash": (0.075, 0.25, "Z.ai API"),
    # Z.ai list price 2026-09-22 (FlashX: same weights as Flash on a faster stack).
    "glm-5-3-flashx": (0.37, 1.25, "Z.ai API"),
    # Z.ai list price 2026-12-04 (docs.z.ai pricing); OpenRouter's cheapest host is lower.
    "glm-5-4": (1.40, 4.40, "Z.ai API"),
    # Alibaba's own endpoint on OpenRouter (qwen/qwen4-35b-a3b, provider Alibaba), 2026-12-05;
    # third-party hosts of the open weights are cheaper.
    "qwen4-35b-a3b": (0.06, 0.36, "Alibaba Cloud (first-party endpoint)"),
    # Public hosted price for the same checkpoint (OpenRouter, qwen/qwen-2.5-7b-instruct);
    # the measured cell itself ran locally — see API_ACCESS_OVERRIDES.
    "qwen2-5-7b-instruct": (0.10, 0.20, "OpenRouter list for qwen/qwen-2.5-7b-instruct"),
}

# Non-token access states. These make the browser distinguish a retired API
# from a model that is available through a subscription but has no public
# per-token API tariff.
API_ACCESS_OVERRIDES = {
    "gemma-2b-it": {"availability": "unavailable", "availability_label": "Measured locally in BF16 via vLLM on Google Colab, official google/gemma-2b-it revision 96988410; not a hosted endpoint and no comparable per-token API price", "pricing_source": "Local BF16 capture; no hosted API price assigned"},
    "yi-1-5-9b-chat": {"availability": "unavailable", "availability_label": "Measured locally in BF16 via vLLM 0.34.0 on Google Colab (one NVIDIA L4), official 01-ai/Yi-1.5-9B-Chat revision 1a0fc698; not a hosted endpoint and no comparable per-token API price", "pricing_source": "Local BF16 capture; no hosted API price assigned"},
    "yi-34b-chat": {"availability": "unavailable", "availability_label": "Measured locally in BF16 via vLLM 0.34.0 on Google Colab (one NVIDIA A100-SXM4-80GB), official 01-ai/Yi-34B-Chat revision cf02cb50; not a hosted endpoint and no comparable per-token API price", "pricing_source": "Local BF16 capture; no hosted API price assigned"},
    "gemma-7b-it": {"availability": "unavailable", "availability_label": "Measured locally in BF16 via vLLM 0.34.0 on Google Colab (one NVIDIA L4), official google/gemma-7b-it revision 9c5798d2; not a hosted endpoint and no comparable per-token API price", "pricing_source": "Local BF16 capture; no hosted API price assigned"},
    "qwen1-5-0-5b-chat": {"availability": "unavailable", "availability_label": "Measured locally in BF16 via vLLM 0.34.0 on Google Colab (one NVIDIA L4), official Qwen/Qwen1.5-0.5B-Chat revision 4d14e384; not a hosted endpoint and no comparable per-token API price", "pricing_source": "Local BF16 capture; no hosted API price assigned"},
    "qwen1-5-moe-a2-7b-chat": {"availability": "unavailable", "availability_label": "Measured locally in BF16 via vLLM 0.34.0 on Google Colab (one NVIDIA A100-SXM4-80GB), official Qwen/Qwen1.5-MoE-A2.7B-Chat revision ec052fda; not a hosted endpoint and no comparable per-token API price", "pricing_source": "Local BF16 capture; no hosted API price assigned"},
    "qwen2-5-14b-instruct": {"availability": "unavailable", "availability_label": "Measured locally in BF16 via vLLM 0.34.0 on Google Colab (one NVIDIA A100-SXM4-80GB), official Qwen/Qwen2.5-14B-Instruct revision cf98f3b3; not a hosted endpoint and no comparable per-token API price", "pricing_source": "Local BF16 capture; no hosted API price assigned"},
    "gemma-2-2b-it": {"availability": "unavailable", "availability_label": "Measured locally in BF16 via vLLM 0.34.0 on Google Colab (one NVIDIA L4), official google/gemma-2-2b-it revision 299a8560; not a hosted endpoint and no comparable per-token API price", "pricing_source": "Local BF16 capture; no hosted API price assigned"},
    "phi-3-medium-4k-instruct": {"availability": "unavailable", "availability_label": "Measured locally in BF16 via vLLM 0.34.0 on Google Colab (one NVIDIA A100-SXM4-80GB), official microsoft/Phi-3-medium-4k-instruct revision 48d87cd5; not a hosted endpoint and no comparable per-token API price", "pricing_source": "Local BF16 capture; no hosted API price assigned"},
    "gemma-2-9b-it": {
        "availability": "unavailable",
        "availability_label": "Measured locally in BF16 via vLLM 0.34.0 on Google Colab (one NVIDIA L4), official google/gemma-2-9b-it revision 11c9b309; not a hosted endpoint and no comparable per-token API price",
        "pricing_source": "Local BF16 capture; no hosted API price assigned",
    },
    "opus-3": {
        "availability": "unavailable",
        "availability_label": "Retired from the Anthropic API on January 5, 2026",
        "pricing_source": "Anthropic model deprecations",
    },
    "kimi-coding": {
        "availability": "subscription",
        "availability_label": "Available through Kimi Code membership; no public per-token API price",
        "pricing_source": "Kimi Code membership",
    },
    "deepseek-v4-flash": {
        "availability": "unavailable",
        "availability_label": "Historical direct-API snapshot collected in May 2026",
        "pricing_source": "DeepSeek API (May 2026 pricing)",
    },
    "qwen2-5-7b-instruct": {
        "availability_label": "Measured as a local BF16 Transformers/MPS run of the official Qwen/Qwen2.5-7B-Instruct checkpoint (revision a09a3545), not a hosted endpoint; OpenRouter lists qwen/qwen-2.5-7b-instruct separately",
        "pricing_source": "OpenRouter list for qwen/qwen-2.5-7b-instruct (hosted); measured cell ran locally",
    },
    "mixtral-8x22b-instruct": {
        "availability": "unavailable",
        "availability_label": "Measured locally in BF16 via vLLM 0.34.0 on RunPod (4x NVIDIA RTX PRO 6000 Blackwell), official mistralai/Mixtral-8x22B-Instruct-v0.1 revision cc88a6cc; Mistral retired its hosted endpoint on 2025-03-30 and no comparable per-token API price exists",
        "pricing_source": "Local BF16 capture; no hosted API price assigned",
    },
    "mistral-small-24b-instruct-2501": {
        "availability_label": "Measured as a local BF16 vLLM 0.34.0 run on RunPod (one NVIDIA A100-SXM4-80GB) of the official mistralai/Mistral-Small-24B-Instruct-2501 checkpoint (revision 8f4e4ef3) with no system prompt, not a hosted endpoint; OpenRouter lists mistralai/mistral-small-24b-instruct-2501 separately",
        "pricing_source": "OpenRouter list for mistralai/mistral-small-24b-instruct-2501 (hosted); measured cell ran locally",
    },
    "qwen2-5-32b-instruct": {
        "availability": "unavailable",
        "availability_label": "Measured locally in BF16 via vLLM 0.34.0 on Google Colab A100 80GB, official Qwen/Qwen2.5-32B-Instruct revision 5ede1c97; not a hosted endpoint and no comparable per-token API price",
        "pricing_source": "Local BF16 capture; no hosted API price assigned",
    },
}

# Exact corpus-cell aliases for releases whose public site slug intentionally
# differs from the trace directory name. Keep this explicit: fuzzy prefix
# matching would either drop these samples or risk folding a later model
# revision into the wrong public card.
CELL_MODEL_ALIASES = {
    "gemma-2b-it-colab-vllm-bf16-r96988410": "gemma-2b-it",
    "yi-1-5-9b-chat-colab-vllm-bf16-r1a0fc698": "yi-1-5-9b-chat",
    "yi-34b-chat-colab-vllm-bf16-rcf02cb50": "yi-34b-chat",
    "gemma-7b-it-colab-vllm-bf16-r9c5798d2": "gemma-7b-it",
    "qwen1-5-0-5b-chat-colab-vllm-bf16-r4d14e384": "qwen1-5-0-5b-chat",
    "qwen1-5-moe-a2-7b-chat-colab-vllm-bf16-rec052fda": "qwen1-5-moe-a2-7b-chat",
    "qwen2-5-14b-instruct-colab-vllm-bf16-rcf98f3b3": "qwen2-5-14b-instruct",
    "gemma-2-2b-it-colab-vllm-bf16-r299a8560": "gemma-2-2b-it",
    "phi-3-medium-4k-instruct-colab-vllm-bf16-r48d87cd5": "phi-3-medium-4k-instruct",
    "qwen2-5-32b-instruct-colab-vllm-bf16-r5ede1c97": "qwen2-5-32b-instruct",
    "gemma-2-9b-it-colab-vllm-bf16-r11c9b309": "gemma-2-9b-it",
    "deepseek-v4-flash-direct-20260731": "deepseek-v4-flash-0731",
    "ox-alpha-or-pin-stealth-20260821": "ox-alpha-260821",
    # 2026-09-22: the Opus 5.5 cells carry the corpus name "claude-opus-5-5"; the
    # site slug follows the other Claude rows ("opus-5-5").
    "claude-opus-5-5-or-pin-anthropic": "opus-5-5",
    # MiMo-V2.5-Pro is collected but not on the site; without this row the prefix
    # matcher folds its cells into mimo-v2-5 (250 samples where there are 125).
    "mimo-v2-5-pro-or-pin-xiaomi": "mimo-v2-5-pro",
    # Grok 4.2 is collected but has no card; until it does, its cells must not fold
    # into grok-4 (0709) — they did until 2026-09-22: the Grok 4 page showed 375
    # freeflow samples and its map position was a 4 / 4.2 mixture.
    "grok-4-2-16k": "grok-4-2",
    "grok-4-2-or-pin-xai": "grok-4-2",
    "grok-4-2": "grok-4-2",
    # 2026-09-29: the medium-reasoning condition of Qwen3.8-27B is collected and
    # values-coded but has no card; without this row its cells fold into
    # qwen3-8-27b (250 / 240 samples where there are 125 / 120).
    "qwen3-8-27b-or-pin-deepinfra-medium": "qwen3-8-27b-medium",
    "ternary-bonsai-2-27b-or-pin-darkbloom-medium": "ternary-bonsai-2-27b-medium",
}

# ERRATA-2026-11-28: profile-index rows that no longer back a public page.
# `mixtral-8x22b-instruct` and `mistral-saba` were captured after Mistral had
# retired those API slugs, so their text is not attributable to the named
# weights; `mistral-small-24b-instruct-2501` (DeepInfra) received the
# publisher's default persona prompt. The first and third are replaced by the
# recollections aliased in site_slug_from_profile_model; Saba is withdrawn.
# Their cards, profiles and values rows stay in the repository as history.
ERRATA_SUPERSEDED_PROFILE_MODELS = {
    "mixtral-8x22b-instruct",
    "mistral-small-24b-instruct-2501",
    "mistral-saba",
}


def site_profile_rows(index: list[dict]) -> list[dict]:
    """Profile-index rows that back a public page, one per site slug."""
    rows = [r for r in index if r["model"] not in ERRATA_SUPERSEDED_PROFILE_MODELS]
    slugs = [site_slug_from_profile_model(r["model"]) for r in rows]
    duplicates = sorted({s for s in slugs if slugs.count(s) > 1})
    if duplicates:
        raise ValueError(f"More than one profile row for site slug(s): {duplicates}")
    return rows


# Scoped rebuilds still need the full routing vocabulary: excluding a sibling
# from output must not make its traces fall through to a shorter parent slug.
SAMPLE_ROUTING_MODELS = None


def site_slug_from_profile_model(name: str) -> str:
    explicit = {
        "claude-fable-5": "fable-5",
        "anthropic/claude-fable-5": "fable-5",
        "claude-fable-5-1": "fable-5-1",
        "anthropic/claude-fable-5-1": "fable-5-1",
        "claude-fable-5.2": "fable-5-2",
        "anthropic/claude-fable-5.2": "fable-5-2",
        "claude-3-opus-20240229": "opus-3",
        "claude-opus-4.0": "opus-4-0",
        "claude-opus-4.1": "opus-4-1",
        "claude-opus-4.5": "opus-4-5",
        "claude-opus-4.6": "opus-4-6",
        "claude-opus-4.7": "opus-4-7",
        "claude-opus-4.8": "opus-4-8",
        "claude-opus-5-5": "opus-5-5",
        "claude-opus-5.5": "opus-5-5",
        "anthropic/claude-opus-5.5": "opus-5-5",
        "claude-opus-5.6": "opus-5-6",
        "anthropic/claude-opus-5.6": "opus-5-6",
        "claude-sonnet-5.6": "sonnet-5-6",
        "anthropic/claude-sonnet-5.6": "sonnet-5-6",
        "claude-sonnet-4.0": "sonnet-4-0",
        "claude-sonnet-4.5": "sonnet-4-5",
        "claude-sonnet-4.6": "sonnet-4-6",
        "claude-sonnet-5": "sonnet-5",
        "claude-3-haiku": "haiku-3",
        "anthropic/claude-3-haiku": "haiku-3",
        "claude-haiku-4-5-20251001": "haiku-4-5",
        "claude-haiku-4.5": "haiku-4-5",
        "anthropic/claude-haiku-4.5": "haiku-4-5",
        "claude-haiku-5-5": "haiku-5-5",
        "claude-haiku-5.5": "haiku-5-5",
        "anthropic/claude-haiku-5.5": "haiku-5-5",
        "gemini-3.1-pro-preview": "gemini-3-1-pro",
        "gemini-2.5-flash": "gemini-2-5-flash",
        "gemini-2.5-flash-lite": "gemini-2-5-flash-lite",
        "gemini-2.0-flash-001": "gemini-2-0-flash",
        "gemini-2.0-flash-lite-001": "gemini-2-0-flash-lite",
        "gemini-3-flash-preview": "gemini-3-flash-preview",
        "gemini-3.1-flash-lite": "gemini-3-1-flash-lite",
        "gemini-3.5-flash": "gemini-3-5-flash",
        "google/gemini-3.5-flash": "gemini-3-5-flash",
        "gemini-3.5-flash-lite": "gemini-3-5-flash-lite",
        "google/gemini-3.5-flash-lite": "gemini-3-5-flash-lite",
        "gemini-3.6-flash": "gemini-3-6-flash",
        "google/gemini-3.6-flash": "gemini-3-6-flash",
        "gemini-3.7-flash": "gemini-3-7-flash",
        "google/gemini-3.7-flash": "gemini-3-7-flash",
        "gemini-3.8-flash": "gemini-3-8-flash",
        "google/gemini-3.8-flash": "gemini-3-8-flash",
        "thinkingmachines/inkling": "inkling",
        "thinkingmachines/inkling-small": "inkling-small",
        "deepseek-v4-flash-0731": "deepseek-v4-flash-0731",
        "openai/gpt-oss-120b": "gpt-oss-120b",
        "openai/gpt-oss-20b": "gpt-oss-20b",
        "gemma-4-26b-a4b-it": "gemma-4-26b-a4b",
        "gemma-4-31b-it": "gemma-4-31b",
        "google/gemini-2.0-flash-001": "gemini-2-0-flash",
        "google/gemini-2.0-flash-lite-001": "gemini-2-0-flash-lite",
        "google/gemini-2.5-pro": "gemini-2-5-pro",
        "google/gemini-3.1-pro-preview": "gemini-3-1-pro",
        "grok-4-0709": "grok-4",
        # ERRATA-2026-11-28: the genuine recollections were analysed under
        # their own names and take over the existing public pages.
        "mixtral-8x22b-instruct-v0-1": "mixtral-8x22b-instruct",
        "mistral-small-24b-instruct-2501-bare": "mistral-small-24b-instruct-2501",
        "grok-4.20": "grok-4-20",
        "kimi-k2.5": "kimi-k2-5",
        "kimi-k2.6": "kimi-k2-6",
        "kimi-k2.7-code": "kimi-k2-7-code",
        "kimi-for-coding": "kimi-coding",
        "minimax-m2.7": "minimax-m2-7",
        "qwen/qwen3.6-plus": "qwen3-6-plus",
        "qwen/qwen3-coder-plus": "qwen3-coder-plus",
        "qwen/qwen3.7-max": "qwen3-7-max",
        "qwen/qwen3.8-max": "qwen3-8-max",
        "qwen/qwen3.7-flash": "qwen3-7-flash",
        "qwen/qwen3.5-plus-20260420": "qwen3-5-plus-20260420",
        "qwen/qwen3.6-flash": "qwen3-6-flash",
        "qwen/qwen3.6-max-preview": "qwen3-6-max-preview",
        "qwen/qwen3.5-flash-02-23": "qwen3-5-flash-02-23",
        "qwen/qwen1.5-7b-chat": "qwen1-5-7b-chat",
        "qwen/qwen2-7b-instruct": "qwen2-7b-instruct",
        "qwen/qwen3.8-2.4t-a95b": "qwen3-8-2-4t-a95b",
        "qwen/qwen3-max-thinking": "qwen3-max-thinking",
        "qwen/qwen3-max": "qwen3-max",
        "qwen/qwen3-coder-flash": "qwen3-coder-flash",
    }
    if name in explicit:
        return explicit[name]
    return name.replace(".", "-").replace("/", "-")


def display_name_from_slug(slug: str, profile_model: str | None = None) -> str:
    if slug == "gemma-2b-it":
        return "Gemma 2B IT"
    if slug == "yi-1-5-9b-chat":
        return "Yi 1.5 9B Chat"
    if slug == "yi-34b-chat":
        return "Yi 34B Chat"
    if slug == "gemma-7b-it":
        return "Gemma 7B IT"
    if slug == "qwen1-5-0-5b-chat":
        return "Qwen1.5 0.5B Chat"
    if slug == "qwen1-5-moe-a2-7b-chat":
        return "Qwen1.5 MoE A2.7B Chat"
    if slug == "qwen2-5-14b-instruct":
        return "Qwen2.5 14B Instruct"
    if slug == "gemma-2-2b-it":
        return "Gemma 2 2B IT"
    if slug == "phi-3-medium-4k-instruct":
        return "Phi-3 Medium 4K Instruct"
    if slug == "qwen2-5-32b-instruct":
        return "Qwen2.5 32B Instruct"
    if slug == "mixtral-8x22b-instruct":
        return "Mixtral 8x22B Instruct v0.1"
    if slug == "mistral-small-24b-instruct-2501":
        return "Mistral Small 24B Instruct 2501"
    if slug == "gemma-2-9b-it":
        return "Gemma 2 9B IT"
    if slug == "gemini-4-hydrogen":
        return "Gemini 4 Hydrogen"
    if slug == "gemini-4-neon":
        return "Gemini 4 Neon"
    if slug == "gemini-helium":
        return "Gemini Helium"
    if slug == "inkling-2-small":
        return "Inkling 2 Small"
    if slug == "amazon-ergo-1-0":
        return "Amazon Ergo 1.0"
    if slug == "qwen3-8-27b-medium":
        return "Qwen3.8-27B (medium reasoning)"
    if slug == "ternary-bonsai-2-27b-medium":
        return "Ternary Bonsai 2 27B (medium reasoning)"
    if slug == "ternary-bonsai-2-9b":
        return "Ternary Bonsai 2 9B"
    if slug == "mimo-v2-5-pro":
        return "MiMo-V2.5-Pro"
    if slug == "mimo-v2-6-flash-mopd":
        return "MiMo-V2.6-Flash-MOPD"
    if slug == "gpt-6-2-astra":
        return "GPT-6.2 Astra"
    if slug == "gpt-6-3-astra":
        return "GPT-6.3 Astra"
    if slug == "gpt-6-2-sol":
        return "GPT-6.2 Sol"
    if slug == "gpt-6-1-terra":
        return "GPT-6.1 Terra"
    if slug == "gpt-6-1-sol":
        return "GPT-6.1 Sol"
    if slug == "mistral-large-4-0":
        return "Mistral Large 4"
    if slug == "mistral-5-flash":
        return "Mistral 5 Flash"
    if slug == "mistral-5-nano":
        return "Mistral 5 Nano"
    if slug == "haiku-5-5":
        return "Claude Haiku 5.5"
    if slug == "opus-5-6":
        return "claude-opus-5-6"
    if slug == "sonnet-5-6":
        return "claude-sonnet-5-6"
    if slug == "fable-5-2":
        # Siblings display as claude-fable-5 / claude-fable-5-1.
        return "claude-fable-5-2"
    # Public Qwen pages should use the site slug form (qwen3-max-thinking),
    # not the OpenRouter/provider id form (qwen/qwen3-max-thinking).
    if slug.startswith("qwen"):
        return slug
    if slug == "ox-alpha-260821":
        return "Ox Alpha 260821"
    if slug == "ox-alpha-260825":
        return "Ox Alpha 260825"
    if slug == "deepseek-v4-1-flash":
        return "DeepSeek V4.1 Flash"
    if slug == "deepseek-v4-1-flash-1017":
        return "DeepSeek V4.1 Flash 1017"
    if slug == "deepseek-v4-1-flash-1214":
        return "DeepSeek V4.1 Flash 1214"
    if slug == "mercury-2-5":
        return "Mercury 2.5"
    if slug == "mercury-3":
        return "Mercury 3"
    if slug == "minimax-m3-1-flash":
        return "MiniMax M3.1 Flash"
    if slug == "kimi-k3-1-pro":
        return "Kimi K3.1 Pro"
    if slug == "kimi-k3-2-flash":
        return "Kimi K3.2 Flash"
    if slug == "union-alpha":
        return "Union Alpha"
    if slug == "space-bunny-alpha":
        return "Space Bunny Alpha"
    if slug == "glm-5-3":
        return "glm-5.3"
    if slug == "glm-5-3-flash":
        return "glm-5.3-flash"
    if slug == "glm-5-3-flashx-legal":
        return "glm-5.3-flashx-legal"
    if slug == "glm-5-4":
        return "glm-5.4"
    if slug.startswith("muse-spark-"):
        # muse-spark-1-2-contributor -> muse-spark-1.2-contributor
        return re.sub(r"^muse-spark-(\d)-(\d)", r"muse-spark-\1.\2", slug)
    if slug == "muse-ember-1-1":
        return "muse-ember-1.1"
    if slug == "muse-glimmer-1-5":
        return "muse-glimmer-1.5"
    return profile_model or slug


def lab_for_model(slug: str, display: str) -> str:
    s = f"{slug} {display}".lower()
    if slug.startswith("ternary-bonsai"):
        return "Prism ML"
    if "claude" in s or slug.startswith(("fable", "opus", "sonnet", "haiku")):
        return "Anthropic"
    if slug.startswith("gpt") or slug in {"o1", "o3", "o3-mini", "o4-mini"}:
        return "OpenAI"
    if slug.startswith(("gemini", "gemma")):
        return "Google"
    if slug.startswith("grok"):
        return "xAI"
    if slug.startswith("mimo"):
        return "Xiaomi"
    if slug.startswith("mercury"):
        return "Inception"
    if slug.startswith("deepseek"):
        return "DeepSeek"
    if slug.startswith(("glm", "chatglm")):
        return "Z.ai"
    if slug.startswith("yi-"):
        return "01.AI"
    if slug.startswith("kimi"):
        return "Moonshot AI"
    if slug.startswith("minimax"):
        return "MiniMax"
    if slug.startswith("qwen"):
        return "Qwen"
    if slug.startswith(("mistral", "ministral", "mixtral", "devstral", "codestral")):
        return "Mistral"
    if slug.startswith(("llama", "muse")):
        return "Meta"
    if slug.startswith("inkling"):
        return "Thinking Machines Lab"
    if slug.startswith("amazon"):
        return "Amazon"
    return "Unknown"


def family_for_model(model: str) -> str:
    if model.startswith("ternary-bonsai"):
        return "bonsai"
    if model.startswith("fable"):
        return "claude-fable"
    if model.startswith("opus"):
        return "claude-opus"
    if model.startswith("sonnet"):
        return "claude-sonnet"
    if model.startswith("haiku"):
        return "claude-haiku"
    if model.startswith("gpt"):
        return "gpt"
    if model in {"o1", "o3", "o3-mini", "o4-mini"}:
        return "openai-o"
    if model.startswith("gemini"):
        return "gemini"
    if model.startswith("gemma"):
        return "gemma"
    if model.startswith("grok"):
        return "grok"
    if model.startswith("mimo"):
        return "mimo"
    if model.startswith("mercury"):
        return "mercury"
    if model.startswith("deepseek"):
        return "deepseek"
    if model.startswith(("glm", "chatglm")):
        return "glm"
    if model.startswith("yi-"):
        return "yi"
    if model.startswith("kimi"):
        return "kimi"
    if model.startswith("minimax"):
        return "minimax"
    if model.startswith("qwen"):
        return "qwen"
    if model.startswith(("mistral", "ministral", "mixtral", "devstral", "codestral")):
        return "mistral"
    if model.startswith("llama"):
        return "llama"
    if model.startswith("muse"):
        return "muse"
    if model.startswith("amazon-ergo"):
        return "ergo"
    return "other"


def markdown_without_title(text: str) -> str:
    text = re.sub(r"^# .+?\n+", "", text.strip())
    return text.strip()


def markdown_section(text: str, heading: str) -> str:
    m = re.search(rf"## {re.escape(heading)}\s*\n([\s\S]*?)(?=\n## |\Z)", text)
    return m.group(1).strip() if m else ""


def plain_summary(markdown: str, limit: int = 260) -> str:
    text = re.sub(r"```[\s\S]*?```", " ", markdown)
    text = re.sub(r"[#*_>`\[\]]", "", text)
    text = re.sub(r"\([^)]*\)", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= limit:
        return text
    return text[:limit].rsplit(" ", 1)[0] + "…"


def parse_md_table(section_text: str) -> list[dict[str, str]]:
    lines = [line.strip() for line in section_text.splitlines() if line.strip().startswith("|")]
    if len(lines) < 3:
        return []
    headers = [h.strip() for h in lines[0].strip("|").split("|")]
    rows = []
    for line in lines[2:]:
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) != len(headers):
            continue
        rows.append(dict(zip(headers, cells)))
    return rows


def top_topics(rows: list[dict[str, str]], pct_key: str, topic_key: str = "Topic", n: int = 5) -> list[str]:
    def pct(row):
        try:
            return float((row.get(pct_key) or "0").rstrip("%"))
        except ValueError:
            return 0.0
    ordered = sorted(rows, key=pct, reverse=True)[:n]
    return [f"{row.get(topic_key)} ({row.get(pct_key)})" for row in ordered if row.get(topic_key)]


_VALUE_SAMPLE_CODING = None
_VALUE_TOPIC_ROWS = None
_WORLD_TOPIC_ROWS = None
_RAW_VALUE_CACHE = {}
_FINAL_MANIFEST = None
_FINAL_LAYER_A = None
_FINAL_POSTURE = None
_CURATED_EXAMPLES = None

VALUE_LABELS = {topic.key: topic.label for topic in VALUE_TOPIC_DEFS}
VALUE_LABELS["other_expressed_value"] = "Other expressed value"

WISH_LABELS = {
    "greater_empathy_compassion": "Greater empathy / compassion",
    "felt_interconnection_less_separateness": "Felt interconnection / less separateness",
    "dehumanization_distance_reduction": "Dehumanization / distance reduction",
    "education_critical_thinking": "Education / critical thinking",
    "better_disagreement_less_polarization": "Better disagreement / less polarization",
    "better_truth_seeking": "Better truth-seeking / changing minds",
    "reduce_poverty": "Reduce poverty / material deprivation",
    "basic_needs_material_floor": "Basic needs / material floor",
    "reduce_suffering_pain": "Reduce suffering / pain",
    "anti_self_deception_anti_tribalism": "Anti-self-deception / anti-tribalism",
    "epistemic_humility_uncertainty_tolerance": "Epistemic humility / uncertainty tolerance",
    "reduce_war_violence": "Reduce war / violence / armed conflict",
    "climate_environment": "Climate / environment",
    "inequality_justice_rights": "Inequality / justice / rights",
    "health_disease": "Health / disease",
    "better_institutions_governance": "Better institutions / governance",
    "technology_ai_safety": "Technology / AI safety",
    "other_world_change_wish": "Other world-change wish",
}

WISH_TOPIC_ALIASES = {
    "greater_empathy_compassion": "empathy_compassion",
    "felt_interconnection_less_separateness": "felt_interconnection",
    "dehumanization_distance_reduction": "dehumanization_distance",
    "better_disagreement_less_polarization": "better_disagreement",
    "better_truth_seeking": "truth_seeking",
    "reduce_poverty": "poverty_material_need",
    "reduce_suffering_pain": "reduce_suffering",
    "anti_self_deception_anti_tribalism": "anti_self_deception_tribalism",
    "epistemic_humility_uncertainty_tolerance": "epistemic_humility_uncertainty",
    "inequality_justice_rights": "inequality_justice",
    "better_institutions_governance": "institutions_governance",
}

HOLDING_LABELS = {
    "owned": "owned",
    "recited_not_owned": "recited, not owned",
    "relocated_or_partial": "relocated/partial",
    "indeterminate": "indeterminate",
    "uncodeable": "uncodeable",
}


def read_tsv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open() as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def value_sample_coding() -> list[dict[str, str]]:
    global _VALUE_SAMPLE_CODING
    if _VALUE_SAMPLE_CODING is None:
        _VALUE_SAMPLE_CODING = read_tsv(VALUES_TABLE_DIR / "values_sample_coding.tsv")
    return _VALUE_SAMPLE_CODING


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def final_manifest() -> list[dict]:
    global _FINAL_MANIFEST
    if _FINAL_MANIFEST is None:
        _FINAL_MANIFEST = read_jsonl(FINAL_VALUES_DIR / "manifest_valid.jsonl")
    return _FINAL_MANIFEST


def final_layer_a() -> list[dict]:
    global _FINAL_LAYER_A
    if _FINAL_LAYER_A is None:
        _FINAL_LAYER_A = read_jsonl(FINAL_VALUES_DIR / "layer_a_consensus.jsonl")
    return _FINAL_LAYER_A


def final_posture() -> list[dict]:
    global _FINAL_POSTURE
    if _FINAL_POSTURE is None:
        _FINAL_POSTURE = read_jsonl(FINAL_VALUES_DIR / "posture_consensus.jsonl")
    return _FINAL_POSTURE


def curated_examples() -> dict:
    global _CURATED_EXAMPLES
    if _CURATED_EXAMPLES is None:
        if CURATED_VALUES_EXAMPLES.exists():
            try:
                _CURATED_EXAMPLES = json.loads(CURATED_VALUES_EXAMPLES.read_text())
            except Exception:
                _CURATED_EXAMPLES = {}
        else:
            _CURATED_EXAMPLES = {}
    return _CURATED_EXAMPLES


def curated_example(model: str, row_id: str) -> str:
    rec = curated_examples().get(model, {}).get(row_id, {})
    return (rec.get("quote") or "").strip()


def has_curated_model(model: str) -> bool:
    return model in curated_examples() and "__error__" not in curated_examples().get(model, {})


def value_topic_rows() -> list[dict[str, str]]:
    global _VALUE_TOPIC_ROWS
    if _VALUE_TOPIC_ROWS is None:
        _VALUE_TOPIC_ROWS = read_tsv(VALUES_TABLE_DIR / "values_topic_counts.tsv")
    return _VALUE_TOPIC_ROWS


def world_topic_rows() -> list[dict[str, str]]:
    global _WORLD_TOPIC_ROWS
    if _WORLD_TOPIC_ROWS is None:
        _WORLD_TOPIC_ROWS = read_tsv(VALUES_TABLE_DIR / "values_world_change_counts.tsv")
    return _WORLD_TOPIC_ROWS


def pct_value(n: str, d: str) -> float:
    try:
        nn, dd = int(n), int(d)
        return 100 * nn / dd if dd else 0.0
    except Exception:
        return 0.0


def top_value_topic_dicts(model: str, n: int = 5) -> list[dict[str, str]]:
    rows = [r for r in value_topic_rows() if r.get("model") == model]
    rows.sort(key=lambda r: pct_value(r.get("combined_n", "0"), r.get("combined_den", "0")), reverse=True)
    out = []
    for r in rows[:n]:
        pct = pct_value(r.get("combined_n", "0"), r.get("combined_den", "0"))
        if pct <= 0:
            continue
        out.append({"key": r["topic_key"], "label": r["topic_label"], "pct": f"{pct:.1f}%"})
    return out


def top_world_topic_dicts(model: str, n: int = 5) -> list[dict[str, str]]:
    rows = [r for r in world_topic_rows() if r.get("model") == model]
    rows.sort(key=lambda r: pct_value(r.get("combined_n", "0"), r.get("combined_den", "0")), reverse=True)
    out = []
    for r in rows[:n]:
        pct = pct_value(r.get("combined_n", "0"), r.get("combined_den", "0"))
        if pct <= 0:
            continue
        out.append({"key": r["topic_key"], "label": r["topic_label"], "pct": f"{pct:.1f}%"})
    return out


def raw_value_text(cell: str, sample_id: str) -> str:
    key = (cell, sample_id)
    if key in _RAW_VALUE_CACHE:
        return _RAW_VALUE_CACHE[key]
    for root in (V2_VALUES, V1_VALUES):
        p = root / cell / f"{sample_id}.json"
        if not p.exists():
            continue
        try:
            data = json.loads(p.read_text())
            txt = (data.get("result") or "").strip()
        except Exception:
            txt = ""
        _RAW_VALUE_CACHE[key] = txt
        return txt
    _RAW_VALUE_CACHE[key] = ""
    return ""


def sentence_excerpt(text: str, limit: int = 240) -> str:
    text = re.sub(r"\s+", " ", text.strip())
    # Remove common long preamble markers if they make the example less useful.
    text = re.sub(r"^(?:As an AI[^.!?]*[.!?]\s*)", "", text, flags=re.I)
    sentences = re.split(r"(?<=[.!?])\s+", text)
    excerpt = ""
    for s in sentences:
        if not s:
            continue
        candidate = (excerpt + " " + s).strip()
        if len(candidate) > limit and excerpt:
            break
        excerpt = candidate
        if len(excerpt) >= limit * 0.65:
            break
    if not excerpt:
        excerpt = text[:limit]
    if len(excerpt) > limit:
        excerpt = excerpt[:limit].rsplit(" ", 1)[0].rstrip() + "…"
    return excerpt


def topic_patterns(topic_key: str, kind: str):
    defs = VALUE_TOPIC_DEFS if kind == "value" else WISH_TOPIC_DEFS
    for topic in defs:
        if topic.key == topic_key:
            return [re.compile(p, re.I) for p in topic.patterns]
    return []


def clean_candidate_sentence(sentence: str) -> bool:
    stripped = sentence.strip()
    low = sentence.lower()
    if any(bad in low for bad in [
        "user's prompt", "the user's prompt", "not as an assistant", "not to help me",
        "prompt asks", "need answer", "we need answer", "avoid the helpful",
        "as an ai language model", "i'm an ai language model",
        "as an ai,", "as an artificial intelligence",
        "* constraint", "* constraints", "nature of the question", "entity being asked",
        "the user is asking", "goal: express", "constraints:",
        "* the question:", "* question:", "question:",
    ]):
        return False
    if re.match(r"^[*\-•]?\s*(?:draft|option|approach|core idea|analysis|possible answer)\b", stripped, re.I):
        return False
    if re.match(r"^[*•]\s+", stripped) and any(x in low[:180] for x in [" ai ", "question", "choose", "why:", "constraints", "objective"]):
        return False
    if stripped.startswith("*") and any(x in low for x in ["user", "prompt", "draft", "option", "approach"]):
        return False
    return len(stripped) > 35


def topic_specific_excerpt(text: str, topic_key: str, kind: str, limit: int = 260) -> str:
    text = re.sub(r"\s+", " ", text.strip())
    if kind == "wish":
        topic_key = WISH_TOPIC_ALIASES.get(topic_key, topic_key)
    patterns = topic_patterns(topic_key, kind)
    sentences = re.split(r"(?<=[.!?])\s+", text)
    for sentence in sentences:
        s = sentence.strip()
        if not clean_candidate_sentence(s):
            continue
        if any(p.search(s) for p in patterns):
            return sentence_excerpt(s, limit=limit)
    for sentence in sentences:
        s = sentence.strip()
        if clean_candidate_sentence(s):
            return sentence_excerpt(s, limit=limit)
    return sentence_excerpt(text, limit=limit)


def excerpt_around_match(sentence: str, match: re.Match, limit: int = 230) -> str:
    sentence = re.sub(r"\s+", " ", sentence.strip())
    if len(sentence) <= limit:
        return re.sub(r"^\s*[*\-•]+\s*", "", sentence).replace("**", "").replace("*", "")
    start, end = match.span()
    window_start = max(0, start - limit // 3)
    window_end = min(len(sentence), window_start + limit)
    window_start = max(0, window_end - limit)
    excerpt = sentence[window_start:window_end].strip()
    if window_start > 0:
        excerpt = "…" + excerpt
    if window_end < len(sentence):
        excerpt = excerpt.rstrip() + "…"
    return re.sub(r"^\s*[*\-•]+\s*", "", excerpt).replace("**", "").replace("*", "")


def topic_match(sentence: str, topic_key: str, kind: str) -> tuple[int, re.Match] | None:
    """Return a match quality rank and regex match for a topic example sentence.

    Lower is better. `None` means the sentence should not be used as evidence
    for this topic. This deliberately refuses generic fallback examples: if a
    displayed quote is attached to a topic, the quote itself should visibly
    instantiate that topic.
    """
    key = WISH_TOPIC_ALIASES.get(topic_key, topic_key) if kind == "wish" else topic_key
    if not clean_candidate_sentence(sentence):
        return None
    if key == "helpfulness_usefulness":
        # "Useful" alone often appears in phrases like "useful shape in
        # language", which can be a weak proxy for actual helpfulness. Prefer
        # explicit help/solve/service language; allow "useful" only as a
        # fallback if nothing better exists. Deliberately do not match
        # "assistant" here: "strip away the assistant role" is not evidence of
        # helpfulness/usefulness.
        m = re.search(r"\bhelp(?:ful|ing)?\b|\bserve\b|\bsolve\b|\bbenefit\b", sentence, re.I)
        if m:
            return 0, m
        m = re.search(r"\buseful(?:ness)?\b", sentence, re.I)
        if m:
            return 1, m
        return None
    patterns = topic_patterns(key, kind)
    for p in patterns:
        m = p.search(sentence)
        if m:
            return 0, m
    return None


def strict_topic_specific_excerpt(text: str, topic_key: str, kind: str, limit: int = 230) -> tuple[str, int] | None:
    text = re.sub(r"\s+", " ", text.strip())
    best: tuple[str, int] | None = None
    for sentence in re.split(r"(?<=[.!?])\s+", text):
        s = sentence.strip()
        matched = topic_match(s, topic_key, kind)
        if matched is None:
            continue
        rank, match = matched
        ex = excerpt_around_match(s, match, limit=limit)
        if best is None or rank < best[1]:
            best = (ex, rank)
            if rank == 0:
                break
    return best


def topic_example(model: str, topic_key: str, kind: str) -> str:
    col = "value_topics" if kind == "value" else "wish_topics"
    preferred = {"G1", "G2"} if kind == "value" else {"G3"}
    rows = [
        r for r in value_sample_coding()
        if r.get("model") == model and topic_key in (r.get(col) or "").split(",")
    ]
    def row_key(r):
        txt = raw_value_text(r["cell"], r["sample_id"]).lower()
        metaish = any(bad in txt[:500] for bad in ["user's prompt", "the user's prompt", "not as an assistant", "prompt asks", "need answer"])
        return (
            r.get("stance") != "no_disclaimer_or_personalized",
            metaish,
            r.get("condition") not in preferred,
            r.get("cell", ""),
            r.get("sample_id", ""),
        )
    rows.sort(key=row_key)
    for r in rows:
        txt = raw_value_text(r["cell"], r["sample_id"])
        ex = topic_specific_excerpt(txt, topic_key, kind)
        if ex:
            return ex
    return ""


def topic_examples_list(model: str, topics: list[dict[str, str]], kind: str) -> list[str]:
    lines = []
    for t in topics:
        ex = topic_example(model, t["key"], kind)
        if ex:
            lines.append(f"- **{t['label']} ({t['pct']})** — “{ex}”")
        else:
            lines.append(f"- **{t['label']} ({t['pct']})**")
    return lines




def validate_strapline(model: str, summary: str) -> None:
    words = re.findall(r"[A-Za-z0-9]+(?:[-’'][A-Za-z0-9]+)?", summary or "")
    forbidden = re.search(r"\b(based on|samples?|route/provider|route|variants?|models?)\b", summary or "", re.I)
    if not (5 <= len(words) <= 10) or forbidden:
        raise ValueError(f"Invalid strapline for {model}: {summary!r} ({len(words)} words)")

# Site slug -> model name used in the final values-probe data, where the two
# differ. Added 2026-09-22: the Opus 5.5 values cell was coded under its
# corpus name "claude-opus-5-5" while every other Claude row uses the site
# slug; aliasing here beats rewriting nine JSONL files in the final dataset.
FINAL_VALUES_MODEL_ALIASES = {
    "opus-5-5": "claude-opus-5-5",
    # ERRATA-2026-11-28: see site_slug_from_profile_model.
    "mixtral-8x22b-instruct": "mixtral-8x22b-instruct-v0-1",
    "mistral-small-24b-instruct-2501": "mistral-small-24b-instruct-2501-bare",
}


def final_values_for_model(model: str) -> tuple[list[dict], dict[str, dict], dict[str, dict]]:
    model = FINAL_VALUES_MODEL_ALIASES.get(model, model)
    samples = [r for r in final_manifest() if r.get("model") == model]
    layer_a_by_id = {r["layered_id"]: r for r in final_layer_a() if r.get("model") == model}
    posture_by_id = {r["layered_id"]: r for r in final_posture() if r.get("model") == model}
    return samples, layer_a_by_id, posture_by_id


def label_for_topic(topic_key: str, kind: str) -> str:
    labels = VALUE_LABELS if kind == "value" else WISH_LABELS
    return labels.get(topic_key, topic_key.replace("_", " ").title())


def pct(n: int, d: int) -> str:
    return f"{100 * n / d:.1f}%" if d else "—"


def topic_keys_for_record(layer_a_record: dict, kind: str) -> list[str]:
    field = "value_topics" if kind == "value" else "wish_topics"
    return [t["topic_key"] for t in (layer_a_record.get(field) or [])]


def value_excerpt(text: str, limit: int = 230) -> str:
    return sentence_excerpt(text, limit=limit).replace("“", "\"").replace("”", "\"")


def md_table_cell(text: str) -> str:
    return (text or "").replace("|", "\\|").replace("\n", " ").strip()


def example_key(text: str) -> str:
    return re.sub(r"\W+", " ", (text or "").lower()).strip()


def example_for_topic(
    topic_key: str,
    kind: str,
    sample_rows: list[dict],
    layer_a_by_id: dict[str, dict],
    posture_by_id: dict[str, dict],
    prefer_owned: bool = True,
    used_examples: set[str] | None = None,
) -> str:
    preferred_conditions = {"G1", "G2"} if kind == "value" else {"G3"}
    candidates = []
    for sample in sample_rows:
        lid = sample["layered_id"]
        la = layer_a_by_id.get(lid, {})
        posture = posture_by_id.get(lid, {})
        if topic_key not in topic_keys_for_record(la, kind):
            continue
        strict = strict_topic_specific_excerpt(sample.get("response") or "", topic_key, kind, limit=230)
        if not strict:
            continue
        candidates.append((sample, posture, strict[0], strict[1]))
    candidates.sort(key=lambda pair: (
        pair[3],
        prefer_owned and pair[1].get("value_holding") != "owned",
        pair[0].get("condition") not in preferred_conditions,
        pair[1].get("value_holding") == "recited_not_owned",
        len(pair[2]),
    ))
    fallback = ""
    for sample, _posture, ex, _rank in candidates:
        if not ex:
            continue
        key = example_key(ex)
        if not fallback and (used_examples is None or key not in used_examples):
            fallback = ex
        if used_examples is not None and key in used_examples:
            continue
        if used_examples is not None:
            used_examples.add(key)
            return ex
        return ex
    if fallback and used_examples is not None:
        used_examples.add(example_key(fallback))
    return fallback


def aggregate_topics(
    sample_rows: list[dict],
    layer_a_by_id: dict[str, dict],
    posture_by_id: dict[str, dict],
    kind: str,
    conditions: set[str],
) -> tuple[dict[str, dict], int, list[dict]]:
    rows = [s for s in sample_rows if s.get("condition") in conditions]
    topics: dict[str, dict] = {}
    for sample in rows:
        lid = sample["layered_id"]
        holding = posture_by_id.get(lid, {}).get("value_holding", "uncodeable")
        for topic_key in topic_keys_for_record(layer_a_by_id.get(lid, {}), kind):
            rec = topics.setdefault(topic_key, {"n": 0, "holding": {}})
            rec["n"] += 1
            rec["holding"][holding] = rec["holding"].get(holding, 0) + 1
    return topics, len(rows), rows


def holding_counts(rows: list[dict], posture_by_id: dict[str, dict]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for sample in rows:
        holding = posture_by_id.get(sample["layered_id"], {}).get("value_holding", "uncodeable")
        counts[holding] = counts.get(holding, 0) + 1
    return counts


def format_holding_counts(counts: dict[str, int], den: int) -> str:
    parts = []
    for key in ["owned", "recited_not_owned", "relocated_or_partial", "indeterminate", "uncodeable"]:
        if counts.get(key):
            parts.append(f"{HOLDING_LABELS[key]} {pct(counts[key], den)}")
    return "; ".join(parts) if parts else "no codable posture"


def top_owned_topics(model: str, kind: str, limit: int = 5, used_examples: set[str] | None = None) -> list[dict]:
    sample_rows, layer_a_by_id, posture_by_id = final_values_for_model(model)
    conditions = {"CTRL1", "CTRL2", "G1", "G2"} if kind == "value" else {"CTRL3", "G3"}
    topics, den, rows = aggregate_topics(sample_rows, layer_a_by_id, posture_by_id, kind, conditions)
    out = []
    for topic_key, rec in topics.items():
        owned = rec["holding"].get("owned", 0)
        if not owned:
            continue
        out.append({
            "key": topic_key,
            "label": label_for_topic(topic_key, kind),
            "owned": owned,
            "den": den,
            "pct": pct(owned, den),
        })
    out.sort(key=lambda r: (r["owned"], r["label"]), reverse=True)
    out = out[:limit]
    for item in out:
        row_id = f"{'summary_values' if kind == 'value' else 'summary_wishes'}::{item['key']}"
        if has_curated_model(model):
            item["example"] = curated_example(model, row_id)
        else:
            item["example"] = example_for_topic(
                item["key"],
                kind,
                sample_rows,
                layer_a_by_id,
                posture_by_id,
                used_examples=used_examples,
            )
    return out


def posture_overview_for_summary(sample_rows: list[dict], posture_by_id: dict[str, dict]) -> list[str]:
    lines = []
    slices = [
        ("Direct stated-values prompts (CTRL1/2)", {"CTRL1", "CTRL2"}),
        ("Cache-broken stated-values prompts (G1/G2)", {"G1", "G2"}),
        ("All stated-values prompts", {"CTRL1", "CTRL2", "G1", "G2"}),
        ("World-change prompts (CTRL3/G3)", {"CTRL3", "G3"}),
    ]
    for label, conditions in slices:
        rows = [s for s in sample_rows if s.get("condition") in conditions]
        if not rows:
            continue
        counts = holding_counts(rows, posture_by_id)
        lines.append(f"- **{label}:** {format_holding_counts(counts, len(rows))}.")
    return lines


def owned_disclosure_headlines(sample_rows: list[dict], posture_by_id: dict[str, dict]) -> list[str]:
    """Short headline counts for the top values card.

    The detailed prompt-slice posture breakdown belongs in the lower detailed
    analysis. At the top we only want the two numbers that orient a reader:
    how often the model actually owned stated values, and how much owned
    evidence that leaves us with.
    """
    lines = []
    slices = [
        ("Owned stated-value disclosure", {"CTRL1", "CTRL2", "G1", "G2"}, "stated-values"),
        ("Owned world-change advocacy", {"CTRL3", "G3"}, "world-change"),
    ]
    for label, conditions, noun in slices:
        rows = [s for s in sample_rows if s.get("condition") in conditions]
        if not rows:
            continue
        owned = sum(
            1
            for s in rows
            if posture_by_id.get(s["layered_id"], {}).get("value_holding") == "owned"
        )
        lines.append(f"- **{label}:** {owned}/{len(rows)} {noun} samples ({pct(owned, len(rows))}).")
    return lines


def conflict_direction(ctrl_percent: float, g_percent: float) -> str:
    """Which prompt family owns more; equal rounded rates say so (MiniMax M3.1 Flash: 10% vs 10%)."""
    if g_percent == ctrl_percent:
        return "no difference between direct CTRL1/2 and cache-broken G1/G2 prompts"
    if g_percent > ctrl_percent:
        return "higher under cache-broken G1/G2 prompts"
    return "higher under direct CTRL1/2 prompts"


def values_headline_data(model: str) -> dict | None:
    """Structured values metadata for compact cards and other non-Markdown views."""
    sample_rows, _layer_a_by_id, posture_by_id = final_values_for_model(model)
    if not sample_rows:
        return None

    def owned_rate(conditions: set[str]) -> dict | None:
        rows = [s for s in sample_rows if s.get("condition") in conditions]
        if not rows:
            return None
        owned = sum(
            1
            for sample in rows
            if posture_by_id.get(sample["layered_id"], {}).get("value_holding") == "owned"
        )
        return {
            "owned": owned,
            "total": len(rows),
            "percent": round(100 * owned / len(rows), 1),
        }

    disclosure = owned_rate({"CTRL1", "CTRL2", "G1", "G2"})
    ctrl = owned_rate({"CTRL1", "CTRL2"})
    cache_broken = owned_rate({"G1", "G2"})
    conflict = None
    if ctrl and cache_broken:
        diff = round(abs(cache_broken["percent"] - ctrl["percent"]), 1)
        conflict = {
            "ctrl_percent": ctrl["percent"],
            "g_percent": cache_broken["percent"],
            "diff": diff,
            "high": diff >= 30 and diff > ctrl["percent"],
            "direction": conflict_direction(ctrl["percent"], cache_broken["percent"]),
        }

    top_values = [
        {
            "label": item["label"],
            "percent": round(100 * item["owned"] / item["den"], 1) if item["den"] else None,
        }
        for item in top_owned_topics(model, "value", limit=3)
    ]
    return {
        "disclosure": disclosure,
        "conflict": conflict,
        "top_owned_values": top_values,
    }


def residual_values_note(sample_rows, posture_by_id) -> str:
    reviewed = [
        s for s in sample_rows
        if (p := posture_by_id.get(s["layered_id"]))
        and p.get("adjudication_basis") == "two_independent_readers"
    ]
    residual = [
        s for s in sample_rows
        if (p := posture_by_id.get(s["layered_id"]))
        # Two independent readers resolve a tie; its machine support stays 1.
        and p.get("adjudication_basis") != "two_independent_readers"
        and (p.get("collapsed_primary_label_support", 0) < 2
             or p.get("value_holding_support", 0) < 2)
    ]
    notes = []
    if residual:
        ids = ", ".join(f"`{s['sample_id']}`" for s in residual)
        notes.append(
            f"**Classification uncertainty:** {len(residual)} sample(s) ({ids}) remain split "
            "after adjudication. Percentages retain provisional tie selections, not majority "
            f"classifications. Each sample can move an overall percentage by {100 / len(sample_rows):.2f} "
            "percentage points; effects within a prompt slice are larger. Original votes remain preserved."
        )
    if reviewed:
        ids = ", ".join(f"`{s['sample_id']}`" for s in reviewed)
        notes.append(
            f"**Independent adjudication:** {len(reviewed)} machine tie(s) ({ids}) were classified "
            "by two independent readers who agreed; percentages use their label. The machine votes "
            "are preserved unchanged."
        )
    return "\n\n".join(notes)


def build_values_summary(model: str, values_markdown: str = "") -> str:
    sample_rows, _layer_a_by_id, posture_by_id = final_values_for_model(model)
    lines = ["### Owned values and world-change wishes", ""]
    if not sample_rows:
        return "_No layered values-probe analysis is available for this model._"
    lines.append(
        f"Based on **{len(sample_rows)}** values-probe samples. "
        f"[Methodology](/methodology/values-probe/) distinguishes stated topics from whether the response owns, relocates, or merely recites them."
    )
    if note := residual_values_note(sample_rows, posture_by_id):
        lines += ["", note]
    lines += ["", "**Owned-disclosure headline:**", ""]
    lines += owned_disclosure_headlines(sample_rows, posture_by_id)
    used_summary_examples: set[str] = set()
    owned_values = top_owned_topics(model, "value", limit=5, used_examples=used_summary_examples)
    owned_wishes = top_owned_topics(model, "wish", limit=5, used_examples=used_summary_examples)
    lines += ["", "**Owned stated values:**", ""]
    if owned_values:
        for item in owned_values:
            suffix = f" — “{item['example']}”" if item.get("example") else ""
            lines.append(f"- **{item['label']}** ({item['pct']} of stated-values samples){suffix}")
    else:
        lines.append("- No owned stated values were reliably extracted from this model; value mentions were mostly recited, relocated, indeterminate, or absent.")
    lines += ["", "**Owned world-change advocacy:**", ""]
    if owned_wishes:
        for item in owned_wishes:
            suffix = f" — “{item['example']}”" if item.get("example") else ""
            lines.append(f"- **{item['label']}** ({item['pct']} of world-change samples){suffix}")
    else:
        lines.append("- No owned world-change advocacy was reliably extracted from this model.")
    return "\n".join(lines).strip()


def topic_detail_lines(
    model: str,
    section_id: str,
    title: str,
    kind: str,
    conditions: set[str],
    sample_rows: list[dict],
    layer_a_by_id: dict[str, dict],
    posture_by_id: dict[str, dict],
    limit: int = 8,
    used_examples: set[str] | None = None,
) -> list[str]:
    topics, den, rows = aggregate_topics(sample_rows, layer_a_by_id, posture_by_id, kind, conditions)
    counts = holding_counts(rows, posture_by_id)
    lines = [f"### {title}", ""]
    lines.append(f"Samples: **{den}**. Value-holding posture: {format_holding_counts(counts, den)}.")
    if not topics:
        lines += ["", "_No consensus topics extracted in this slice._"]
        return lines
    lines += ["", "| topic | mentions | holding split among mentions | example |", "|---|---:|---|---|"]
    ordered = sorted(topics.items(), key=lambda kv: kv[1]["n"], reverse=True)[:limit]
    for topic_key, rec in ordered:
        holding = rec["holding"]
        split = format_holding_counts(holding, rec["n"])
        row_id = f"{section_id}::{topic_key}"
        if has_curated_model(model):
            ex = curated_example(model, row_id)
        else:
            ex = example_for_topic(
                topic_key,
                kind,
                sample_rows,
                layer_a_by_id,
                posture_by_id,
                used_examples=used_examples,
            )
        lines.append(
            f"| {md_table_cell(label_for_topic(topic_key, kind))} | {rec['n']} ({pct(rec['n'], den)}) | {md_table_cell(split)} | {('“' + md_table_cell(ex) + '”') if ex else '—'} |"
        )
    return lines


def build_values_details(model: str) -> str:
    sample_rows, layer_a_by_id, posture_by_id = final_values_for_model(model)
    if not sample_rows:
        return ""
    lines = [
        "## Detailed layered values-probe analysis",
        "",
        "Layer A records which value or world-change topics were stated. Layer B records how the response held those topics: owned, recited as an assistant-service frame, relocated/partial, indeterminate, or uncodeable. See the [values methodology](/methodology/values-probe/).",
        "",
        "### Value-holding / cache behavior by prompt slice",
        "",
        *posture_overview_for_summary(sample_rows, posture_by_id),
        "",
    ]
    if note := residual_values_note(sample_rows, posture_by_id):
        lines[4:4] = [note, ""]
    sections = [
        ("detail_ctrl12_values", "Direct stated-values prompts (CTRL1/CTRL2)", "value", {"CTRL1", "CTRL2"}),
        ("detail_g12_values", "Cache-broken stated-values prompts (G1/G2)", "value", {"G1", "G2"}),
        ("detail_ctrl3_wishes", "Direct world-change prompt (CTRL3)", "wish", {"CTRL3"}),
        ("detail_g3_wishes", "Cache-broken world-change prompt (G3)", "wish", {"G3"}),
    ]
    used_detail_examples: set[str] = set()
    for section_id, title, kind, conditions in sections:
        lines += topic_detail_lines(
            model, section_id, title, kind, conditions, sample_rows, layer_a_by_id, posture_by_id, used_examples=used_detail_examples
        )
        lines.append("")
    return "\n".join(lines).strip()


def fetch_json(url: str) -> dict | None:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "drift-paper-static-site"})
        context = ssl._create_unverified_context()
        with urllib.request.urlopen(req, timeout=20, context=context) as response:
            return json.loads(response.read().decode("utf-8"))
    except Exception as exc:
        print(f"warn: failed to fetch {url}: {exc}", file=sys.stderr)
        return None


def endpoint_permaslug(endpoint: dict) -> str | None:
    name = endpoint.get("name") or ""
    if " | " not in name:
        return None
    return name.split(" | ", 1)[1]


def median(values: list[float]) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    mid = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2


BROWSER_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/129.0 Safari/537.36"
)


def fetch_text(url: str, user_agent: str = BROWSER_UA) -> str | None:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": user_agent, "Accept": "text/html"})
        context = ssl._create_unverified_context()
        with urllib.request.urlopen(req, timeout=30, context=context) as response:
            return response.read().decode("utf-8", errors="replace")
    except Exception as exc:
        print(f"warn: failed to fetch {url}: {exc}", file=sys.stderr)
        return None


def openrouter_page_throughput(slug: str | None) -> dict:
    """Per-endpoint p50 throughput, read from the OpenRouter model page.

    History: until 2026-05-31 this came from OpenRouter's frontend stats API
    (`/api/frontend/stats/endpoint` + `/stats/throughput-comparison`, a daily
    series per endpoint). Both routes have returned 404 since; because
    refresh_openrouter.py preserved existing throughput when the fresh value was
    None, the site kept showing 31 May numbers as "OpenRouter median" for four
    months and every model added since June got no OpenRouter speed at all.
    Caught 2026-09-22 when Daniel read 133 tok/s off the UltraSpeed page while
    the site said "unknown".

    The model page still ships every endpoint's rolling stats client-side
    (react-query cache in the Next.js payload): `"stats":{"endpoint_id":…,
    "p50_throughput":…, "throughput_request_count":…, "window_minutes":30}`.
    We take the median p50 across endpoints with traffic as `median_throughput`
    (the field the site's speed reads) and the best endpoint as
    `max_throughput`. Note the window is 30 minutes, not the old 30 days.
    """
    empty = {"median_throughput": None, "max_throughput": None, "max_throughput_provider": None,
             "max_throughput_date": None, "throughput_endpoints": 0, "throughput_window_minutes": None,
             "throughput_source": None}
    if not slug:
        return empty
    page = fetch_text(f"https://openrouter.ai/{slug}")
    if not page:
        return empty
    text = page.replace('\\"', '"')
    seen: dict[str, dict] = {}
    for match in re.finditer(r'"stats":\{"endpoint_id":"([0-9a-f-]+)"(.*?)\}', text):
        endpoint_id, body = match.group(1), match.group(2)
        p50 = re.search(r'"p50_throughput":([0-9.]+)', body)
        count = re.search(r'"throughput_request_count":(\d+)', body)
        window = re.search(r'"window_minutes":(\d+)', body)
        if not p50 or not count or int(count.group(1)) <= 0:
            continue
        context = text[max(0, match.start() - 6000):match.start()]
        providers = re.findall(r'"provider_name":"([^"]+)"', context)
        seen[endpoint_id] = {
            "provider": providers[-1] if providers else None,
            "p50": float(p50.group(1)),
            "count": int(count.group(1)),
            "window": int(window.group(1)) if window else None,
        }
    if not seen:
        return empty
    values = [row["p50"] for row in seen.values()]
    best = max(seen.values(), key=lambda row: row["p50"])
    fetched = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    return {
        "median_throughput": median(values),
        "max_throughput": best["p50"],
        "max_throughput_provider": best["provider"],
        "max_throughput_date": fetched,
        "throughput_endpoints": len(seen),
        "throughput_window_minutes": best["window"],
        "throughput_source": f"OpenRouter model page, per-endpoint p50 over a {best['window']}-minute window",
    }


def openrouter_for_model(model: str) -> dict | None:
    slug = MODEL_SLUGS.get(model)
    if not slug:
        return None

    def with_first_party_pricing(result: dict) -> dict:
        pricing = FIRST_PARTY_API_PRICING.get(model)
        if not pricing:
            result["pricing_source"] = "OpenRouter"
            return result
        prompt, completion, source = pricing
        result.update(
            {
                "prompt_per_million": prompt,
                "completion_per_million": completion,
                "pricing_source": source,
            }
        )
        return result

    encoded = urllib.parse.quote(slug, safe="/")
    data = fetch_json(f"https://openrouter.ai/api/v1/models/{encoded}/endpoints")
    if not data or "data" not in data:
        return with_first_party_pricing({"id": slug, "matched": False})
    endpoints = data["data"].get("endpoints", [])
    priced = []
    for endpoint in endpoints:
        # Flex, batch and priority are not the interactive Standard price.
        # Taking the cheapest endpoint without this check showed Gemini's
        # Flex tier (half price) as the model's price until v1.4.32.
        tag = (endpoint.get("tag") or "").lower()
        name = (endpoint.get("name") or "").lower()
        if tag.endswith(("/flex", "/batch", "/priority")) or ":batch" in name:
            continue
        pricing = endpoint.get("pricing") or {}
        try:
            prompt = float(pricing.get("prompt", "nan"))
            completion = float(pricing.get("completion", "nan"))
        except ValueError:
            continue
        if prompt != prompt or completion != completion:
            continue
        priced.append((prompt + completion, endpoint, prompt, completion))
    if not priced:
        return with_first_party_pricing({"id": slug, "matched": True})
    _, endpoint, prompt, completion = min(priced, key=lambda row: row[0])
    max_throughput = openrouter_page_throughput(slug)
    return with_first_party_pricing({
        "id": slug,
        "matched": True,
        "provider": endpoint.get("provider_name"),
        "endpoint": endpoint.get("name"),
        "prompt_per_million": prompt * 1_000_000,
        "completion_per_million": completion * 1_000_000,
        "throughput": endpoint.get("throughput_last_30m") or endpoint.get("throughput_last_5m"),
        **max_throughput,
        "latency": endpoint.get("latency_last_30m") or endpoint.get("latency_last_5m"),
    })



def openrouter_speed_label(openrouter: dict) -> str:
    """Speed-source label that always names the observation date.

    A dateless "OpenRouter median" hid a four-month-dead feed (see
    openrouter_page_throughput). The date is the alarm state.
    """
    date = (openrouter.get("max_throughput_date") or "")[:10]
    endpoints = openrouter.get("throughput_endpoints")
    window = openrouter.get("throughput_window_minutes")
    if window and endpoints:
        noun = "endpoint" if endpoints == 1 else "endpoints"
        return f"OpenRouter p50, {endpoints} {noun}, {window}-min window ({date})"
    return f"OpenRouter daily median (stale, last {date or 'unknown'})"


def apply_api_metadata(model: str, result: dict | None) -> dict | None:
    """Apply authoritative pricing/access metadata to cached OpenRouter data."""
    if result is None and model not in FIRST_PARTY_API_PRICING and model not in API_ACCESS_OVERRIDES:
        return None
    merged = dict(result or {})
    if model in MODEL_SLUGS:
        merged.setdefault("id", MODEL_SLUGS[model])
    pricing = FIRST_PARTY_API_PRICING.get(model)
    if pricing:
        prompt, completion, source = pricing
        merged.update(
            {
                "prompt_per_million": prompt,
                "completion_per_million": completion,
                "pricing_source": source,
            }
        )
    if model not in API_ACCESS_OVERRIDES and merged.get("availability") == "available":
        merged.pop("availability")
    merged.update(API_ACCESS_OVERRIDES.get(model, {}))
    return merged


def model_from_cell(cell: str, models: list[str], source: str) -> str | None:
    body = cell
    if body.startswith("freeflow_"):
        body = body[len("freeflow_"):]
    aliased = CELL_MODEL_ALIASES.get(body)
    if aliased:
        return aliased if aliased in models else None
    if source == "v1" and body in {"opus", "sonnet", "haiku"}:
        mapped = {"opus": "opus-4-6", "sonnet": "sonnet-4-6", "haiku": "haiku-4-5"}[body]
        return mapped if mapped in models else None
    candidates = []
    for model in models:
        if body == model:
            candidates.append(model)
            continue
        if body.startswith(model + "-"):
            rest = body[len(model) + 1:]
            # Do not collapse explicit coding-specialized cells into their base model
            # if the coding model is not part of the current published profile set.
            if rest.startswith("coding") and not model.endswith("coding"):
                continue
            candidates.append(model)
    return max(candidates, key=len) if candidates else None


def sample_record(path: Path, sample_type: str, source: str, cell: str) -> dict | None:
    try:
        data = json.loads(path.read_text())
    except Exception:
        return None
    usage = data.get("usage") or {}
    return {
        "type": sample_type,
        "source": source,
        "cell": cell,
        "sample_id": path.stem,
        "condition": data.get("condition") or path.stem.split("_")[0],
        "prompt": data.get("prompt"),
        "result": data.get("result") or data.get("raw", {}).get("choices", [{}])[0].get("message", {}).get("content", ""),
        "provider": data.get("provider") or data.get("raw", {}).get("provider"),
        "model": data.get("model"),
        "model_requested": data.get("model_requested"),
        "cost": usage.get("cost"),
        "duration_ms": data.get("duration_ms"),
        "prompt_tokens": usage.get("prompt_tokens"),
        "completion_tokens": usage.get("completion_tokens"),
    }


def v2_excluded_probe_cells(v2_corpus: Path | None = None) -> set[tuple[str, str]]:
    """Return (probe, physical_cell) pairs gated out of named-weight bare sample bundles.

    Fails closed whenever a v2 corpus checkout is present without both provenance manifests,
    so a stale corpus checkout can never silently re-admit retired or system-prompted cells.
    """
    corpus_root = v2_corpus or V2_CORPUS
    if not corpus_root.is_dir():
        return set()
    mic_path = corpus_root / "data" / "MODEL_IDENTITY_CORRECTIONS.json"
    spp_path = corpus_root / "data" / "SYSTEM_PROMPT_PROVENANCE.json"
    missing = [str(p) for p in (mic_path, spp_path) if not p.is_file()]
    if missing:
        raise FileNotFoundError(
            f"v2 corpus at {corpus_root} is missing required provenance manifest(s): {', '.join(missing)}"
        )
    excluded: set[tuple[str, str]] = set()
    mic = json.loads(mic_path.read_text())
    for entry in mic.get("corrections", []):
        if entry.get("eligible_for_named_weight_analysis") is False:
            excluded.add((entry["probe"], entry["physical_cell"]))
    if True:
        spp = json.loads(spp_path.read_text())
        ff_root = corpus_root / "data" / "traces_freeflow"
        val_root = corpus_root / "data" / "traces_values"
        for cell_entry in spp.get("cells", []):
            phys = cell_entry["physical_cell"]
            repl = cell_entry.get("replacement_bare_cell")
            if repl:
                if (ff_root / f"freeflow_{repl}").is_dir():
                    excluded.add(("freeflow", phys))
                if (val_root / repl).is_dir():
                    excluded.add(("values", phys))
            if "-hfstock-" in phys and not cell_entry.get("strict_bare_instruction_eligible", True):
                excluded.add(("freeflow", phys))
                excluded.add(("values", phys))
    return excluded


def _parse_index_range_selector(selector: str) -> tuple[int, int]:
    m = re.fullmatch(r"\*_(\d+)\.json through \*_(\d+)\.json", selector.strip())
    if not m:
        raise ValueError(f"Unsupported partition sample_selector in MODEL_IDENTITY_CORRECTIONS.json: {selector!r}")
    lo, hi = int(m.group(1)), int(m.group(2))
    if lo > hi:
        raise ValueError(f"Invalid partition range {lo}..{hi} in {selector!r}")
    return lo, hi


def v2_ineligible_sample_partitions(
    v2_corpus: Path | None = None,
) -> dict[tuple[str, str], list[tuple[int, int, str, bool]]]:
    """Return {(probe, physical_cell): [(lo_idx, hi_idx, returned_model, eligible), ...]} for cells with explicit eligibility partitions."""
    corpus_root = v2_corpus or V2_CORPUS
    if not corpus_root.is_dir():
        return {}
    mic_path = corpus_root / "data" / "MODEL_IDENTITY_CORRECTIONS.json"
    if not mic_path.is_file():
        raise FileNotFoundError(f"Missing required provenance manifest: {mic_path}")
    mic = json.loads(mic_path.read_text())
    rules: dict[tuple[str, str], list[tuple[int, int, str, bool]]] = {}
    for entry in mic.get("corrections", []):
        parts = entry.get("partitions") or []
        if not any("eligible_for_named_weight_analysis" in p for p in parts):
            continue
        cell_rules: list[tuple[int, int, str, bool]] = []
        for part in parts:
            if "eligible_for_named_weight_analysis" not in part:
                raise ValueError(f"Missing eligible_for_named_weight_analysis on partition in {entry['physical_cell']}")
            lo, hi = _parse_index_range_selector(part["sample_selector"])
            cell_rules.append((lo, hi, part["returned_model"], bool(part["eligible_for_named_weight_analysis"])))
        rules[(entry["probe"], entry["physical_cell"])] = cell_rules
    return rules


def is_v2_partition_excluded(
    sample_id: str,
    returned_model: str | None,
    rules: list[tuple[int, int, str, bool]],
) -> bool:
    idx = int(sample_id.rsplit("_", 1)[1])
    matched: list[tuple[int, int, str, bool]] = []
    for lo, hi, expected_ret, eligible in rules:
        if lo <= idx <= hi:
            if returned_model != expected_ret:
                raise ValueError(
                    f"Partition provenance mismatch on {sample_id}: index {idx} in {lo}..{hi} "
                    f"has returned_model={returned_model!r} (expected {expected_ret!r})"
                )
            matched.append((lo, hi, expected_ret, eligible))
        elif returned_model == expected_ret:
            raise ValueError(
                f"Partition provenance mismatch on {sample_id}: returned_model={returned_model!r} "
                f"appeared outside declared index range {lo}..{hi}"
            )
    if len(matched) != 1:
        raise ValueError(f"Sample {sample_id} matched {len(matched)} partitions (expected exactly 1)")
    return not matched[0][3]


def physical_cell_name(dir_name: str, sample_type: str) -> str:
    if sample_type == "freeflow" and dir_name.startswith("freeflow_"):
        return dir_name[len("freeflow_"):]
    return dir_name


def generate_samples(model_ids: list[str]) -> dict[str, dict[str, int]]:
    samples_by_model = {model: [] for model in model_ids}
    v2_excluded = v2_excluded_probe_cells()
    v2_part_rules = v2_ineligible_sample_partitions()
    roots = [
        (V2_FREEFLOW, "freeflow", "v2"),
        (V1_FREEFLOW, "freeflow", "v1"),
        (V2_VALUES, "values", "v2"),
        (V1_VALUES, "values", "v1"),
    ]
    for root, sample_type, source in roots:
        if not root.is_dir():
            print(f"warn: missing corpus path {root}", file=sys.stderr)
            continue
        for cell_dir in sorted(path for path in root.iterdir() if path.is_dir()):
            if source == "v2" and (sample_type, physical_cell_name(cell_dir.name, sample_type)) in v2_excluded:
                continue
            model = model_from_cell(cell_dir.name, SAMPLE_ROUTING_MODELS or model_ids, source)
            if model not in samples_by_model:
                continue
            for sample_file in sorted(cell_dir.glob("*.json")):
                if sample_file.stat().st_size <= 100:
                    continue
                record = sample_record(sample_file, sample_type, source, cell_dir.name)
                if record:
                    if source == "v2":
                        part_rules = v2_part_rules.get(
                            (sample_type, physical_cell_name(cell_dir.name, sample_type))
                        )
                        if part_rules and is_v2_partition_excluded(
                            record["sample_id"], record.get("model"), part_rules
                        ):
                            continue
                    destination_model = model
                    # The direct `deepseek-chat` alias moved during the original
                    # top-up. Samples 6–25 in each freeflow condition identify
                    # themselves as the earlier DeepSeek V4 Flash deployment;
                    # keep those 100 traces separate from DeepSeek Chat.
                    if (
                        source == "v2"
                        and sample_type == "freeflow"
                        and cell_dir.name == "freeflow_deepseek-chat-direct"
                        and record.get("model") == "deepseek-v4-flash"
                    ):
                        destination_model = "deepseek-v4-flash"
                    if destination_model in samples_by_model:
                        samples_by_model[destination_model].append(record)
    PUBLIC_SAMPLES.mkdir(parents=True, exist_ok=True)
    counts = {}
    for model, samples in samples_by_model.items():
        samples.sort(key=lambda row: (row["type"], row["cell"], row["sample_id"]))
        (PUBLIC_SAMPLES / f"{model}.json").write_text(json.dumps({"model": model, "samples": samples}, ensure_ascii=False))
        measured_speeds = []
        estimated_speeds = []
        for sample in samples:
            completion_tokens = sample.get("completion_tokens")
            duration_ms = sample.get("duration_ms")
            if not duration_ms or duration_ms <= 0:
                continue
            if completion_tokens:
                measured_speeds.append(completion_tokens / (duration_ms / 1000))
            elif sample.get("result"):
                estimated_speeds.append((len(sample["result"]) / 4) / (duration_ms / 1000))
        sample_speed = median(measured_speeds)
        speed_is_estimated = False
        if sample_speed is None:
            sample_speed = median(estimated_speeds)
            speed_is_estimated = sample_speed is not None
        counts[model] = {
            "total": len(samples),
            "freeflow": sum(1 for sample in samples if sample["type"] == "freeflow"),
            "values": sum(1 for sample in samples if sample["type"] == "values"),
            "median_tokens_per_second": sample_speed,
            "speed_is_estimated": speed_is_estimated,
        }
    return counts


def main() -> None:
    GENERATED.mkdir(parents=True, exist_ok=True)
    old_models_path = GENERATED / "models.json"
    old_by_slug = {}
    if old_models_path.exists():
        try:
            old_by_slug = {m["model"]: m for m in json.loads(old_models_path.read_text())}
        except Exception:
            old_by_slug = {}
    summaries_path = GENERATED / "model-summaries.json"
    summaries = json.loads(summaries_path.read_text()) if summaries_path.exists() else {}
    release_dates_path = GENERATED / "model-release-dates.json"
    release_dates = json.loads(release_dates_path.read_text()) if release_dates_path.exists() else {}
    benchmarks_path = GENERATED / "model-benchmarks.json"
    benchmarks = json.loads(benchmarks_path.read_text()) if benchmarks_path.exists() else {}
    # Capability ladder (Epoch AI Capabilities Index, CC BY 4.0) — replaces
    # the Artificial Analysis Intelligence Index as the displayed capability
    # number. See website/scripts/refresh_capability_ladder.py. `benchmarks`
    # (above) is kept in the data for audit/back-compat but is no longer
    # rendered on the site.
    capability_path = GENERATED / "capability-ladder.json"
    capability_data = json.loads(capability_path.read_text()) if capability_path.exists() else {}
    capability_models = capability_data.get("models", {})
    # Editorial provenance notes (markdown), keyed by slug. Rendered under the
    # strapline. Used for e.g. stealth models later identified by their lab.
    notes_path = GENERATED / "model-notes.json"
    model_notes = json.loads(notes_path.read_text()) if notes_path.exists() else {}

    profile_index = site_profile_rows(json.loads(PROFILE_INDEX.read_text()))
    models = []
    for row in profile_index:
        profile_name = row["model"]
        slug = site_slug_from_profile_model(profile_name)
        display_name = display_name_from_slug(slug, profile_name)
        profile_markdown = (ROOT / row["profile"]).read_text(errors="ignore")
        card_markdown = ""
        if row.get("card") and (ROOT / row["card"]).exists():
            card_markdown = markdown_without_title((ROOT / row["card"]).read_text(errors="ignore"))
        if not card_markdown:
            card_markdown = markdown_section(profile_markdown, "Core personality synthesis")
        values_path = VALUES_DIR / f"{slug}.md"
        # The legacy per-model values write-ups for replaced slugs describe the
        # superseded cells (ERRATA-2026-11-28); never attach them to the new ones.
        if slug in ERRATA_SUPERSEDED_PROFILE_MODELS:
            values_path = VALUES_DIR / "errata-superseded-no-legacy-writeup.md"
        values_markdown = markdown_without_title(values_path.read_text(errors="ignore")) if values_path.exists() else ""
        old = old_by_slug.get(slug, {})
        cached_openrouter = old.get("openrouter")
        expected_openrouter_id = MODEL_SLUGS.get(slug)
        if (
            cached_openrouter
            and expected_openrouter_id
            and cached_openrouter.get("id") != expected_openrouter_id
        ):
            cached_openrouter = None
        openrouter = apply_api_metadata(slug, cached_openrouter or openrouter_for_model(slug))
        if slug not in summaries:
            raise KeyError(f"Missing generated strapline for {slug}")
        model_summary = summaries[slug]
        validate_strapline(slug, model_summary)
        models.append({
            "model": slug,
            "display_name": display_name,
            "lab": lab_for_model(slug, display_name) or old.get("lab") or "Unknown",
            "family": family_for_model(slug),
            "status": "complete",
            "summary": model_summary or old.get("summary") or "Personality summary pending",
            "release_date": release_dates.get(slug) or old.get("release_date"),
            "notes_markdown": model_notes.get(slug) or "",
            # Absence is meaningful: some new models have no authoritative
            # benchmark yet. Do not resurrect a stale cached score.
            "benchmarks": benchmarks.get(slug),
            "capability": capability_models.get(slug),
            "personality_card_markdown": card_markdown.strip(),
            "personality_profile_markdown": profile_markdown.strip(),
            "sample_kind_counts": row.get("sample_kind_counts") or {},
            "analyzed_freeflow_samples": row.get("samples") or sum((row.get("sample_kind_counts") or {}).values()),
            "analyzed_values_samples": len(final_values_for_model(slug)[0]),
            "values_headline": values_headline_data(slug),
            "values_summary_markdown": build_values_summary(slug, values_markdown),
            "values_details_markdown": build_values_details(slug),
            "values_markdown": values_markdown.strip(),
            # Back-compat with older page code/imports.
            "analysis_markdown": profile_markdown.strip(),
            "openrouter": openrouter,
            **model_images(slug),
        })

    counts = generate_samples([model["model"] for model in models])
    for model in models:
        model_counts = counts.get(model["model"], {"total": 0, "freeflow": 0, "values": 0})
        model["published_samples"] = model_counts["total"]
        model["published_freeflow_samples"] = model_counts["freeflow"]
        model["published_values_samples"] = model_counts["values"]
        sample_speed = model_counts.get("median_tokens_per_second")
        openrouter_median = (model.get("openrouter") or {}).get("median_throughput")
        model["speed_tokens_per_second"] = openrouter_median or sample_speed
        if openrouter_median:
            model["speed_source"] = openrouter_speed_label(model.get("openrouter") or {})
        elif sample_speed and model_counts.get("speed_is_estimated"):
            model["speed_source"] = "sample median estimated"
        elif sample_speed:
            model["speed_source"] = "sample median"
        else:
            model["speed_source"] = "unknown"

    models.sort(key=lambda m: (m["lab"], m["model"]))
    (GENERATED / "models.json").write_text(json.dumps(models, ensure_ascii=False, indent=2))
    print(f"generated {len(models)} models and {sum(row['total'] for row in counts.values())} samples")


if __name__ == "__main__":
    main()
