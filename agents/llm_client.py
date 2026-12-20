"""Unified 5-Provider Free-Tier LLM Client with Automatic Failover & Validation (Anti-429).

Provider priority (automatically skips any provider without credentials and fails over on error/429/invalid output):
  1. Groq Free Tier         (GROQ_API_KEY)               -> auto-selects active 2026 model (Llama 4 / GPT-OSS / Qwen)
  2. Cloudflare Workers AI  (CF_ACCOUNT_ID+CF_API_TOKEN) -> @cf/meta/llama-3.3-70b-instruct-fp8-fast
  3. GitHub Models Built-in (GITHUB_TOKEN, models:read)  -> gpt-4o-mini / Meta-Llama-3.1-70B-Instruct
  4. OpenRouter Free        (OPENROUTER_API_KEY)         -> meta-llama/llama-3.3-70b-instruct:free
  5. Gemini AI Studio Free  (GEMINI_API_KEY)             -> gemini-2.5-flash / gemini-2.0-flash
"""

from __future__ import annotations

import json
import os
import re
from typing import Any, Callable

import requests

GEMINI_MODELS_DEFAULT = [
    "gemini-2.5-flash",
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite",
]

GROQ_MODELS_PREFERRED = [
    "meta-llama/llama-4-maverick-17b-128e-instruct",
    "openai/gpt-oss-120b",
    "qwen/qwen3.8-27b",
    "openai/gpt-oss-20b",
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
]

_GROQ_DISCOVERED_MODELS: list[str] | None = None


def has_any_llm_configured() -> bool:
    """Return True if at least one free cloud LLM provider is configured."""
    return bool(
        os.environ.get("GROQ_API_KEY", "").strip()
        or (os.environ.get("CF_ACCOUNT_ID", "").strip() and os.environ.get("CF_API_TOKEN", "").strip())
        or os.environ.get("GITHUB_TOKEN", "").strip()
        or os.environ.get("OPENROUTER_API_KEY", "").strip()
        or os.environ.get("GEMINI_API_KEY", "").strip()
    )


def _extract_json(raw_text: str) -> Any:
    text = raw_text.strip()
    # Strip thinking tags if reasoning model emits <think>...</think>
    text = re.sub(r"<think>[\s\S]*?</think>", "", text, flags=re.IGNORECASE).strip()
    fenced = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if fenced:
        text = fenced.group(1).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start_obj = text.find("{")
        start_arr = text.find("[")
        starts = [idx for idx in (start_obj, start_arr) if idx != -1]
        if not starts:
            raise
        start = min(starts)
        end = max(text.rfind("}"), text.rfind("]"))
        return json.loads(text[start : end + 1])


def _get_groq_models(api_key: str) -> list[str]:
    global _GROQ_DISCOVERED_MODELS
    preferred_env = os.environ.get("GROQ_MODEL", "").strip()
    if _GROQ_DISCOVERED_MODELS is not None:
        return ([preferred_env] if preferred_env else []) + _GROQ_DISCOVERED_MODELS

    discovered: list[str] = []
    try:
        resp = requests.get(
            "https://api.groq.com/openai/v1/models",
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=15,
        )
        if resp.status_code == 200:
            all_ids = [m.get("id", "") for m in (resp.json().get("data") or []) if m.get("id")]
            # Filter out audio/whisper/guard/tts models
            chat_ids = [
                mid for mid in all_ids
                if not any(bad in mid.lower() for bad in ("whisper", "guard", "tts", "audio", "playai", "embed"))
            ]
            # Put preferred models first if live on account, then remaining chat models
            for p in GROQ_MODELS_PREFERRED:
                if p in chat_ids:
                    discovered.append(p)
            for mid in chat_ids:
                if mid not in discovered:
                    discovered.append(mid)
    except Exception as exc:
        print(f"[LLM] Groq model discovery warning: {exc}")

    _GROQ_DISCOVERED_MODELS = discovered or list(GROQ_MODELS_PREFERRED)
    return ([preferred_env] if preferred_env else []) + _GROQ_DISCOVERED_MODELS


def _call_groq(prompt: str, system_instruction: str, api_key: str, temperature: float = 0.7) -> str:
    url = "https://api.groq.com/openai/v1/chat/completions"
    models = list(dict.fromkeys(_get_groq_models(api_key)))[:5]
    last_err: Exception | None = None

    for model in models:
        payload = {
            "model": model,
            "temperature": temperature,
            "max_tokens": 3500,
            "messages": [
                {"role": "system", "content": system_instruction + "\n\nRespond ONLY with valid JSON. No markdown prose outside JSON."},
                {"role": "user", "content": prompt},
            ],
        }
        try:
            resp = requests.post(
                url,
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json=payload,
                timeout=60,
            )
            if resp.status_code in (400, 404, 429, 503):
                last_err = RuntimeError(f"Groq {model} HTTP {resp.status_code}: {resp.text[:180]}")
                print(f"[LLM] {last_err} -> trying next Groq model...")
                continue
            resp.raise_for_status()
            content = resp.json()["choices"][0]["message"]["content"]
            print(f"[LLM] Success via Groq ({model})")
            return content
        except Exception as exc:
            last_err = exc
    raise RuntimeError(f"Groq models failed: {last_err}")


def _call_cloudflare_llm(prompt: str, system_instruction: str, account_id: str, api_token: str, temperature: float = 0.7) -> str:
    model = os.environ.get("CF_TEXT_MODEL", "@cf/meta/llama-3.3-70b-instruct-fp8-fast").strip()
    url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/v1/chat/completions"
    # Note: Do NOT pass response_format=json_object without json_schema on Cloudflare Llama 3.3,
    # as its constrained grammar truncates nested arrays into []. Prompting for raw JSON works reliably.
    payload = {
        "model": model,
        "temperature": temperature,
        "max_tokens": 3500,
        "messages": [
            {"role": "system", "content": system_instruction + "\n\nOutput ONLY raw valid JSON starting with { and ending with }."},
            {"role": "user", "content": prompt},
        ],
    }
    resp = requests.post(
        url,
        headers={"Authorization": f"Bearer {api_token}", "Content-Type": "application/json"},
        json=payload,
        timeout=90,
    )
    if resp.status_code >= 400:
        raise RuntimeError(f"Cloudflare LLM HTTP {resp.status_code}: {resp.text[:200]}")
    data = resp.json()
    content = data["choices"][0]["message"]["content"]
    print(f"[LLM] Success via Cloudflare Workers AI ({model})")
    return content if isinstance(content, str) else json.dumps(content)


def _call_github_models(prompt: str, system_instruction: str, token: str, temperature: float = 0.7) -> str:
    url = "https://models.inference.ai.azure.com/chat/completions"
    models = [
        os.environ.get("GITHUB_MODEL", "").strip() or "gpt-4o-mini",
        "Meta-Llama-3.1-70B-Instruct",
    ]
    last_err: Exception | None = None
    for model in dict.fromkeys(models):
        payload = {
            "model": model,
            "temperature": temperature,
            "max_tokens": 3500,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": prompt},
            ],
        }
        try:
            resp = requests.post(
                url,
                headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
                json=payload,
                timeout=60,
            )
            if resp.status_code in (401, 403, 404, 429):
                last_err = RuntimeError(f"GitHub Models {model} HTTP {resp.status_code}: {resp.text[:180]}")
                continue
            resp.raise_for_status()
            print(f"[LLM] Success via GitHub Models ({model})")
            return resp.json()["choices"][0]["message"]["content"]
        except Exception as exc:
            last_err = exc
    raise RuntimeError(f"GitHub Models failed: {last_err}")


def _call_openrouter(prompt: str, system_instruction: str, api_key: str, temperature: float = 0.7) -> str:
    url = "https://openrouter.ai/api/v1/chat/completions"
    model = os.environ.get("OPENROUTER_MODEL", "meta-llama/llama-3.3-70b-instruct:free").strip()
    payload = {
        "model": model,
        "temperature": temperature,
        "messages": [
            {"role": "system", "content": system_instruction + "\n\nRespond ONLY with valid JSON."},
            {"role": "user", "content": prompt},
        ],
    }
    resp = requests.post(
        url,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://kila-auto-studio.pages.dev",
            "X-Title": "Kila Auto Studio",
        },
        json=payload,
        timeout=75,
    )
    resp.raise_for_status()
    print(f"[LLM] Success via OpenRouter Free ({model})")
    return resp.json()["choices"][0]["message"]["content"]


def _call_gemini(prompt: str, system_instruction: str, api_key: str, temperature: float = 0.7) -> str:
    preferred = os.environ.get("GEMINI_MODEL", "").strip()
    models = [preferred] + [m for m in GEMINI_MODELS_DEFAULT if m != preferred] if preferred else GEMINI_MODELS_DEFAULT

    last_err: Exception | None = None
    for model in models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        payload = {
            "systemInstruction": {"parts": [{"text": system_instruction}]},
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": temperature,
                "responseMimeType": "application/json",
            },
        }
        try:
            resp = requests.post(url, json=payload, timeout=60)
            if resp.status_code in (404, 429, 503):
                last_err = RuntimeError(f"Gemini {model} HTTP {resp.status_code}: {resp.text[:180]}")
                continue
            resp.raise_for_status()
            data = resp.json()
            candidates = data.get("candidates") or []
            if not candidates:
                raise RuntimeError(f"Gemini {model} empty candidates")
            parts = candidates[0].get("content", {}).get("parts", [])
            text = "".join(p.get("text", "") for p in parts)
            if text.strip():
                print(f"[LLM] Success via Gemini ({model})")
                return text
        except Exception as exc:
            last_err = exc
    raise RuntimeError(f"Gemini failed: {last_err}")


def generate_json(
    prompt: str,
    system_instruction: str,
    temperature: float = 0.7,
    validator: Callable[[Any], bool] | None = None,
) -> Any:
    """Call configured free LLM providers with automatic failover and optional structural validation."""
    errors: list[str] = []

    groq_key = os.environ.get("GROQ_API_KEY", "").strip()
    cf_acc = os.environ.get("CF_ACCOUNT_ID", "").strip()
    cf_tok = os.environ.get("CF_API_TOKEN", "").strip()
    gh_tok = os.environ.get("GITHUB_TOKEN", "").strip()
    or_key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    gem_key = os.environ.get("GEMINI_API_KEY", "").strip()

    attempts: list[tuple[str, Any]] = []
    if groq_key:
        attempts.append(("Groq", lambda: _call_groq(prompt, system_instruction, groq_key, temperature)))
    if cf_acc and cf_tok:
        attempts.append(("CloudflareAI", lambda: _call_cloudflare_llm(prompt, system_instruction, cf_acc, cf_tok, temperature)))
    if gh_tok:
        attempts.append(("GitHubModels", lambda: _call_github_models(prompt, system_instruction, gh_tok, temperature)))
    if or_key:
        attempts.append(("OpenRouter", lambda: _call_openrouter(prompt, system_instruction, or_key, temperature)))
    if gem_key:
        attempts.append(("Gemini", lambda: _call_gemini(prompt, system_instruction, gem_key, temperature)))

    for name, fn in attempts:
        try:
            raw = fn()
            parsed = _extract_json(raw)
            if validator and not validator(parsed):
                raise ValueError(f"Output failed validation (e.g. empty array): {str(parsed)[:180]}")
            return parsed
        except Exception as exc:
            print(f"[LLM] {name} failed ({exc}), failing over to next provider...")
            errors.append(f"{name}: {exc}")

    raise RuntimeError("All LLM providers failed. Details: " + " | ".join(errors))
