"""Trend Scout: Harvests real-time trends from free RSS feeds (Google Trends & Google News)."""

from __future__ import annotations

import html
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from typing import Any

import requests

WIB = timezone(timedelta(hours=7))

USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)


def _clean_text(text: str | None) -> str:
    if not text:
        return ""
    cleaned = html.unescape(text)
    cleaned = re.sub(r"<[^>]+>", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def _parse_rss_items(xml_bytes: bytes, source_name: str, region: str, max_items: int = 12) -> list[dict[str, str]]:
    items: list[dict[str, str]] = []
    try:
        root = ET.fromstring(xml_bytes)
    except ET.ParseError:
        return items

    for item in root.findall(".//item")[:max_items]:
        title = _clean_text(item.findtext("title"))
        if not title:
            continue
        desc = _clean_text(item.findtext("description"))
        # Google Trends RSS includes <ht:approx_traffic> and <ht:news_item_title>
        traffic = ""
        news_snippets: list[str] = []
        for child in item:
            tag = child.tag.split("}")[-1]
            if tag == "approx_traffic" and child.text:
                traffic = _clean_text(child.text)
            elif tag == "news_item":
                for sub in child:
                    if sub.tag.split("}")[-1] == "news_item_title" and sub.text:
                        news_snippets.append(_clean_text(sub.text))

        context_parts = [p for p in [traffic, desc, " | ".join(news_snippets[:2])] if p]
        items.append(
            {
                "title": title,
                "context": " — ".join(context_parts)[:240],
                "source": source_name,
                "region": region,
            }
        )
    return items


def fetch_daily_trends(feeds: list[dict[str, str]], timeout: int = 15) -> list[dict[str, str]]:
    """Fetch and deduplicate live trend signals across configured RSS feeds."""
    collected: list[dict[str, str]] = []
    seen_keys: set[str] = set()

    for feed in feeds:
        name = feed.get("name", "RSS Feed")
        url = feed.get("url", "")
        region = feed.get("region", "ID")
        if not url:
            continue
        try:
            resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=timeout)
            resp.raise_for_status()
            parsed = _parse_rss_items(resp.content, source_name=name, region=region)
            for entry in parsed:
                key = re.sub(r"[^a-z0-9]", "", entry["title"].lower())[:40]
                if key and key not in seen_keys:
                    seen_keys.add(key)
                    collected.append(entry)
        except Exception as exc:
            print(f"[TrendScout] Warning: failed to fetch '{name}': {exc}")

    if not collected:
        today_str = datetime.now(WIB).strftime("%Y-%m-%d")
        print("[TrendScout] All live feeds unavailable; using evergreen Indonesian streetwear fallback seeds.")
        collected = [
            {
                "title": "Retro Pocket Monster 90s Pixel Arcade Revival",
                "context": f"Fallback Pop Culture Trend ({today_str}) — nostalgia game monster pixel 90-an & koleksi kartu",
                "source": "Fallback Curated",
                "region": "ID",
            },
            {
                "title": "Jakarta Live Rock Concert Vintage Tour Aesthetic",
                "context": f"Fallback Music Trend ({today_str}) — tren kaos konser vintage bootleg 90-an di Indonesia",
                "source": "Fallback Curated",
                "region": "ID",
            },
            {
                "title": "Jakarta Midnight Coffee & Warkop Culture Streetwear",
                "context": f"Fallback Lifestyle Trend ({today_str}) — kultur ngopi malam & streetwear kasual anak muda",
                "source": "Fallback Curated",
                "region": "ID",
            },
        ]

    return collected


def format_trends_for_prompt(trends: list[dict[str, str]], limit: int = 45) -> str:
    lines: list[str] = []
    for idx, t in enumerate(trends[:limit], start=1):
        ctx = f" | Konteks: {t['context']}" if t.get("context") else ""
        lines.append(f"{idx}. [{t['region']} - {t['source']}] {t['title']}{ctx}")
    return "\n".join(lines)
