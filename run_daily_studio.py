"""Kila Auto Studio — Daily 4-Agent Orchestrator.

Runs all 4 autonomous agents in sequence:
  1. Desainer     (Trend Radar + Gemini Flash curation + Cloudflare FLUX/Pollinations artwork)
  2. Copywriter   (Marketplace SEO Main/Safe + IG/TikTok/Threads Captions + 15s Script + Veo/Grok Prompt)
  3. Photo Editor (DTF transparent PNG + Studio Tee Mockup + Catalog Hero + Zoom Detail)
  4. Video Editor (FFmpeg 9:16 15s vertical MP4 reel with motion + kinetic text + beat)
  5. Publisher    (Upload to Google Drive + Log to Google Sheets + Send 07:00 WIB HTML Email via GAS)
"""

from __future__ import annotations

import argparse
import json
import os
import re
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any

from agents.copywriter import generate_copywriting
from agents.designer import curate_three_designs, generate_artwork_image
from agents.photo_editor import create_photo_package
from agents.publisher import (
    fetch_live_settings,
    save_drop_record,
    save_trend_log,
    trigger_daily_email,
    upload_asset_to_drive,
)
from agents.trend_scout import fetch_daily_trends
from agents.video_editor import render_vertical_reel

ROOT_DIR = Path(__file__).resolve().parent
CONFIG_PATH = ROOT_DIR / "config" / "studio_config.json"
WIB = timezone(timedelta(hours=7))


def _slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:36] or "design"


def _build_dynamic_feeds(config: dict[str, Any], live_settings: dict[str, str], custom_topic: str) -> list[dict[str, str]]:
    """Build live RSS feed list based on user's Google Sheet Settings + optional custom topic."""
    import urllib.parse

    feeds: list[dict[str, str]] = []

    # 1. If user specified a CUSTOM_TOPIC, prioritize live Google News for that exact topic first!
    if custom_topic:
        q = urllib.parse.quote_plus(custom_topic)
        feeds.append({
            "name": f"Google News ID - Fokus: {custom_topic}",
            "url": f"https://news.google.com/rss/search?q={q}&hl=id&gl=ID&ceid=ID:id",
            "region": "ID",
        })
        feeds.append({
            "name": f"Google News Global - Fokus: {custom_topic}",
            "url": f"https://news.google.com/rss/search?q={q}&hl=en-US&gl=US&ceid=US:en",
            "region": "US",
        })

    # 2. Regions from Settings (default ID,US,JP)
    raw_regions = live_settings.get("TREND_REGIONS", "").strip()
    regions = [r.strip().upper() for r in raw_regions.split(",") if r.strip()] if raw_regions else ["ID", "US", "JP"]
    region_labels = {"ID": "Indonesia", "US": "Global (US)", "JP": "Japan (Anime/Game)", "KR": "Korea (K-Pop/Fashion)"}
    for reg in regions:
        feeds.append({
            "name": f"Google Trends {region_labels.get(reg, reg)}",
            "url": f"https://trends.google.com/trending/rss?geo={reg}",
            "region": reg,
        })

    # 3. Custom News Keywords from Settings
    raw_kw = live_settings.get("CUSTOM_NEWS_KEYWORDS", "").strip()
    if raw_kw:
        keywords = [k.strip() for k in raw_kw.split(",") if k.strip()]
        # Group into chunks of 3 keywords per RSS query so Google News returns rich results
        for i in range(0, len(keywords), 3):
            chunk = keywords[i : i + 3]
            q = urllib.parse.quote_plus(" OR ".join(chunk))
            feeds.append({
                "name": f"Google News ID - {' / '.join(chunk)}",
                "url": f"https://news.google.com/rss/search?q={q}&hl=id&gl=ID&ceid=ID:id",
                "region": "ID",
            })
    else:
        # Fall back to default news feeds in studio_config.json
        for f in config.get("trend_feeds", []):
            if "news.google.com" in f.get("url", ""):
                feeds.append(f)

    return feeds


def run_pipeline(dry_run: bool = False, skip_publish: bool = False, max_designs: int = 3) -> list[dict[str, Any]]:
    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    now_wib = datetime.now(WIB)
    date_str = now_wib.strftime("%Y-%m-%d")
    timestamp_wib = now_wib.strftime("%Y-%m-%d %H:%M WIB")

    # Fetch live user-configured Settings from Google Sheets (if connected)
    live_settings = {} if dry_run else fetch_live_settings()
    if live_settings:
        print(f"[Config] Loaded {len(live_settings)} live settings from Google Sheets.")

    brand_name = live_settings.get("BRAND_NAME", "").strip() or config.get("brand_name", "Kila Lifewear")
    recipient_email = (
        live_settings.get("RECIPIENT_EMAIL", "").strip()
        or os.environ.get("RECIPIENT_EMAIL", "").strip()
        or config.get("recipient_email", "oktavianusreynaldo@gmail.com")
    )
    dashboard_url = (
        os.environ.get("DASHBOARD_URL", "").strip()
        or live_settings.get("DASHBOARD_URL", "").strip()
    )

    # Custom topic override from Run Anytime button takes highest priority over Sheet CUSTOM_TOPIC
    custom_topic = (
        os.environ.get("CUSTOM_TOPIC_OVERRIDE", "").strip()
        or live_settings.get("CUSTOM_TOPIC", "").strip()
    )

    # Merge live slot/style/color preferences into runtime config
    config["brand_name"] = brand_name
    config["custom_topic"] = custom_topic
    config["slot_categories"] = [
        live_settings.get("SLOT_1_CATEGORY", "").strip() or "Pop Culture / Gaming / Anime / Film",
        live_settings.get("SLOT_2_CATEGORY", "").strip() or "Musik / Konser / Band / Event Hiburan",
        live_settings.get("SLOT_3_CATEGORY", "").strip() or "Streetwear / Lifestyle / Olahraga / Meme Viral",
    ]
    config["design_style_pref"] = (
        live_settings.get("DESIGN_STYLE_PREF", "").strip()
        or "Vintage 90s Bootleg, Retro Japanese Poster, Grunge Tour Tee"
    )
    config["shirt_color_pref"] = (live_settings.get("SHIRT_COLOR_PREF", "").strip() or "AUTO").upper()

    run_dir = ROOT_DIR / "output" / date_str
    run_dir.mkdir(parents=True, exist_ok=True)

    print(f"=== {brand_name} Auto Studio — {timestamp_wib} ===")
    print(f"Mode: dry_run={dry_run}, skip_publish={skip_publish}, custom_topic='{custom_topic or 'AUTO'}'")

    # 1. Trend Scout
    dynamic_feeds = _build_dynamic_feeds(config, live_settings, custom_topic)
    print(f"\n[1/5] Trend Scout: Fetching live trends from {len(dynamic_feeds)} configured feeds...")
    raw_trends = [] if dry_run else fetch_daily_trends(dynamic_feeds)
    print(f"[1/5] Collected {len(raw_trends)} unique trend signals.")

    # 2. Agent 1 — Desainer (Curation)
    print("\n[2/5] Agent Desainer: Curating 3 merch-worthy trends & DTF prompts...")
    curation = curate_three_designs(raw_trends, config, dry_run=dry_run)
    trend_summary = curation.get("daily_trend_summary", "")
    designs = (curation.get("designs") or [])[:max_designs]
    print(f"[2/5] Trend Summary: {trend_summary}")

    can_publish = (not skip_publish) and (not dry_run) and bool(os.environ.get("GAS_WEBAPP_URL", "").strip())
    if can_publish:
        try:
            save_trend_log(date_str, trend_summary, raw_trends)
        except Exception as exc:
            print(f"[Publisher] Warning saving trend log: {exc}")

    completed_drops: list[dict[str, Any]] = []

    for idx, design in enumerate(designs, start=1):
        slot = int(design.get("slot") or idx)
        design["slot"] = slot
        title = design.get("design_title", f"DROP-{slot}")
        slug = _slugify(title)
        drop_id = f"{date_str.replace('-', '')}-D{slot}-{slug[:12]}"
        item_dir = run_dir / f"Design_{slot}_{slug}"
        item_dir.mkdir(parents=True, exist_ok=True)

        print(f"\n--- Processing Slot #{slot}: {title} ({design.get('trend_topic')}) ---")

        # 2b. Agent 1 — Generate Artwork
        raw_path = item_dir / "00_raw_artwork.png"
        _, image_engine = generate_artwork_image(design, raw_path, dry_run=dry_run)
        print(f"  • Artwork generated via: {image_engine}")

        # 3. Agent 2 — Copywriter
        print("  • Agent Copywriter: Writing SEO, captions, 15s script & Veo/Grok prompt...")
        copy_pkg = generate_copywriting(design, config, dry_run=dry_run)

        # 4. Agent 3 — Photo Editor
        print("  • Agent Photo Editor: Rendering DTF PNG, Studio Mockup, Catalog Hero & Zoom Detail...")
        photos = create_photo_package(raw_path, design, item_dir, brand_name=brand_name)

        # 5. Agent 4 — Video Editor
        print("  • Agent Video Editor: Rendering 15s 9:16 vertical MP4 reel...")
        video_path = render_vertical_reel(photos, design, copy_pkg, item_dir, brand_name=brand_name)

        # 6. Upload assets to Drive via GAS Bridge
        asset_urls = {
            "artwork_url": "",
            "artwork_thumb": "",
            "studio_url": "",
            "studio_thumb": "",
            "catalog_url": "",
            "catalog_thumb": "",
            "detail_url": "",
            "detail_thumb": "",
            "video_url": "",
            "folder_url": "",
        }

        if can_publish:
            print("  • Publisher: Uploading assets to Google Drive via GAS...")
            upload_map = [
                ("artwork", photos["artwork_dtf"]),
                ("studio", photos["tee_studio"]),
                ("catalog", photos["catalog_hero"]),
                ("detail", photos["detail_closeup"]),
            ]
            for key, fpath in upload_map:
                try:
                    up = upload_asset_to_drive(fpath, date_str, slot, slug)
                    asset_urls[f"{key}_url"] = up["view_url"]
                    asset_urls[f"{key}_thumb"] = up["thumb_url"]
                    if up.get("folder_url"):
                        asset_urls["folder_url"] = up["folder_url"]
                except Exception as exc:
                    print(f"  ! Upload failed for {fpath.name}: {exc}")

            if video_path and video_path.exists():
                try:
                    up_vid = upload_asset_to_drive(video_path, date_str, slot, slug)
                    asset_urls["video_url"] = up_vid["view_url"]
                    if up_vid.get("folder_url"):
                        asset_urls["folder_url"] = up_vid["folder_url"]
                except Exception as exc:
                    print(f"  ! Video upload failed: {exc}")

        drop_record: dict[str, Any] = {
            "date": date_str,
            "created_wib": timestamp_wib,
            "drop_id": drop_id,
            "slot": slot,
            "category": design.get("category", ""),
            "trend_topic": design.get("trend_topic", ""),
            "trend_source": design.get("trend_source", ""),
            "why_it_sells": design.get("why_it_sells", ""),
            "design_title": title,
            "design_style": design.get("design_style", ""),
            "shirt_color": design.get("shirt_color", "black"),
            "color_palette": design.get("color_palette", []),
            "ip_risk_level": design.get("ip_risk_level", "AMAN"),
            "ip_risk_note": design.get("ip_risk_note", ""),
            "image_engine": image_engine,
            "image_prompt": design.get("image_prompt", ""),
            "status": "NEW",
            "copy": copy_pkg,
            "assets": asset_urls,
            "local_dir": str(item_dir),
        }

        # Save local manifest per drop
        (item_dir / "manifest.json").write_text(
            json.dumps(drop_record, ensure_ascii=False, indent=2), encoding="utf-8"
        )

        if can_publish:
            try:
                save_drop_record(drop_record)
                print(f"  • Logged drop {drop_id} to Google Sheets.")
            except Exception as exc:
                print(f"  ! Failed to save drop record to Sheets: {exc}")

        completed_drops.append(drop_record)

    # Save daily summary manifest locally
    summary_manifest = {
        "date": date_str,
        "generated_at": timestamp_wib,
        "trend_summary": trend_summary,
        "drops": completed_drops,
    }
    (run_dir / "daily_summary.json").write_text(
        json.dumps(summary_manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # Trigger Daily Email
    if can_publish and completed_drops:
        print(f"\n[5/5] Publisher: Sending daily email to {recipient_email}...")
        try:
            trigger_daily_email(
                date_str=date_str,
                summary=trend_summary,
                drops=completed_drops,
                recipient_email=recipient_email,
                dashboard_url=dashboard_url,
            )
            print("[5/5] Daily email sent successfully!")
        except Exception as exc:
            print(f"[5/5] Failed to trigger daily email: {exc}")
    else:
        print("\n[5/5] Publish/Email skipped (dry-run or GAS_WEBAPP_URL not set). Local outputs saved in:", run_dir)

    return completed_drops


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Kila Auto Studio 4-Agent Pipeline")
    parser.add_argument("--dry-run", action="store_true", help="Run offline with demo trends & procedural graphics")
    parser.add_argument("--skip-publish", action="store_true", help="Generate all assets locally without posting to GAS")
    parser.add_argument("--max-designs", type=int, default=3, help="Number of designs to generate (default: 3)")
    args = parser.parse_args()

    run_pipeline(dry_run=args.dry_run, skip_publish=args.skip_publish, max_designs=args.max_designs)


if __name__ == "__main__":
    main()
