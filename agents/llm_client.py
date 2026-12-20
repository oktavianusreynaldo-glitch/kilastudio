"""Unified 5-Provider Free-Tier LLM Client with Automatic Failover (Anti-429).

Provider priority (automatically skips any provider without credentials and fails over on error/429):
  1. Groq Free Tier         (GROQ_API_KEY)               -> llama-3.3-70b-versatile
  2. Cloudflare Workers AI  (CF_ACCOUNT_ID+CF_API_TOKEN) -> @cf/meta/llama-3.3-70b-instruct-fp8-fast
  3. GitHub Models Built-in (GITHUB_TOKEN, models:read)  -> gpt-4o-mini / Llama-3.3-70B-Instruct
  4. OpenRouter Free        (OPENROUTER_API_KEY)         -> meta-llama/llama-3.3-70b-instruct:free
  5. Gemini AI Studio Free  (GEMINI_API_KEY)             -> gemini-2.5-flash / gemini-2.0-flash
"""

from __future__ import annotations

import json
import os
import re
from typing import Any

import requests

GEMINI_MODELS_DEFAULT = [
    "gemini-2.5-flash",
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite",
]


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


def _call_groq(prompt: str, system_instruction: str, api_key: str, temperature: float = 0.7) -> str:
    url = "https://api.groq.com/openai/v1/chat/completions"
    model = os.environ.get("GROQ_MODEL", "llama-3.3-70b-versatile").strip()
    payload = {
        "model": model,
        "temperature": temperature,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": system_instruction},
            {"role": "user", "content": prompt},
        ],
    }
    resp = requests.post(
        url,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json=payload,
        timeout=60,
    )
    resp.raise_for_status()
    print(f"[LLM] Success via Groq ({model})")
    return resp.json()["choices"][0]["message"]["content"]


def _call_cloudflare_llm(prompt: str, system_instruction: str, account_id: str, api_token: str, temperature: float = 0.7) -> str:
    model = os.environ.get("CF_TEXT_MODEL", "@cf/meta/llama-3.3-70b-instruct-fp8-fast").strip()
    url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/v1/chat/completions"
    payload = {
        "model": model,
        "temperature": temperature,
        "max_tokens": 3000,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": system_instruction},
            {"role": "user", "content": prompt},
        ],
    }
    resp = requests.post(
        url,
        headers={"Authorization": f"Bearer {api_token}", "Content-Type": "application/json"},
        json=payload,
        timeout=90,
    )
    resp.raise_for_status()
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
            "max_tokens": 3000,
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
            {"role": "system", "content": system_instruction},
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
                print(f"[LLM] {last_err} -> next model...")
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


def generate_json(prompt: str, system_instruction: str, temperature: float = 0.7) -> Any:
    """Call configured free LLM providers with automatic failover and return parsed JSON."""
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
            return _extract_json(raw)
        except Exception as exc:
            print(f"[LLM] {name} failed ({exc}), failing over to next provider...")
            errors.append(f"{name}: {exc}")

    raise RuntimeError("All LLM providers failed. Details: " + " | ".join(errors))
