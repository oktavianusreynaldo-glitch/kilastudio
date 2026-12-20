"""Publisher Bridge: Uploads assets & drop records to Google Apps Script (Drive + Sheets + Daily Email)."""

from __future__ import annotations

import base64
import mimetypes
import os
from pathlib import Path
from typing import Any

import requests


def _post_gas(payload: dict[str, Any], timeout: int = 120) -> dict[str, Any]:
    gas_url = os.environ.get("GAS_WEBAPP_URL", "").strip()
    secret = os.environ.get("STUDIO_SECRET", "").strip()
    if not gas_url:
        raise RuntimeError("GAS_WEBAPP_URL is not configured.")

    body = dict(payload)
    body["secret"] = secret

    resp = requests.post(
        gas_url,
        json=body,
        headers={"Content-Type": "application/json"},
        timeout=timeout,
        allow_redirects=True,
    )
    resp.raise_for_status()
    data = resp.json()
    if not data.get("ok"):
        raise RuntimeError(f"GAS error ({payload.get('action')}): {data.get('error', data)}")
    return data


def fetch_live_settings(timeout: int = 30) -> dict[str, str]:
    """Fetch live user-configured research & design settings from the Google Sheet Settings tab."""
    gas_url = os.environ.get("GAS_WEBAPP_URL", "").strip()
    if not gas_url:
        return {}
    try:
        resp = requests.get(
            gas_url,
            params={"action": "get_settings"},
            timeout=timeout,
            allow_redirects=True,
        )
        resp.raise_for_status()
        data = resp.json()
        if data.get("ok") and isinstance(data.get("settings"), dict):
            return {str(k): str(v) for k, v in data["settings"].items()}
    except Exception as exc:
        print(f"[Publisher] Warning: could not fetch live settings from GAS ({exc}); using default config.")
    return {}


def upload_asset_to_drive(
    file_path: Path,
    date_str: str,
    slot: int,
    slug: str,
) -> dict[str, str]:
    """Upload a single PNG or MP4 file via GAS Web App into Google Drive."""
    mime_type, _ = mimetypes.guess_type(str(file_path))
    mime_type = mime_type or "application/octet-stream"
    b64_data = base64.b64encode(file_path.read_bytes()).decode("ascii")

    res = _post_gas(
        {
            "action": "upload_asset",
            "date": date_str,
            "slot": slot,
            "slug": slug,
            "filename": file_path.name,
            "mime_type": mime_type,
            "base64_data": b64_data,
        },
        timeout=180,
    )
    return {
        "file_id": res.get("file_id", ""),
        "view_url": res.get("view_url", ""),
        "thumb_url": res.get("thumb_url", ""),
        "download_url": res.get("download_url", ""),
        "folder_url": res.get("folder_url", ""),
    }


def save_drop_record(record: dict[str, Any]) -> dict[str, Any]:
    return _post_gas({"action": "save_drop", "drop": record})


def save_trend_log(date_str: str, summary: str, raw_trends: list[dict[str, str]]) -> dict[str, Any]:
    return _post_gas(
        {
            "action": "save_trend_log",
            "date": date_str,
            "summary": summary,
            "trends_count": len(raw_trends),
            "top_titles": [t.get("title", "") for t in raw_trends[:20]],
        }
    )


def trigger_daily_email(
    date_str: str,
    summary: str,
    drops: list[dict[str, Any]],
    recipient_email: str,
    dashboard_url: str = "",
) -> dict[str, Any]:
    return _post_gas(
        {
            "action": "send_daily_email",
            "date": date_str,
            "summary": summary,
            "drops": drops,
            "recipient_email": recipient_email,
            "dashboard_url": dashboard_url,
        }
    )
