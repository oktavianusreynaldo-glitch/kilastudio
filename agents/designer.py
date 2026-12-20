"""Agent 1 — Desainer: Curates 3 merch-worthy daily trends and generates DTF-ready t-shirt artworks."""

from __future__ import annotations

import base64
import io
import os
import random
import urllib.parse
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any

import requests
from PIL import Image, ImageDraw, ImageFont

from agents.llm_client import generate_json, has_any_llm_configured
from agents.trend_scout import format_trends_for_prompt

WIB = timezone(timedelta(hours=7))

DESIGNER_SYSTEM_PROMPT = """Kamu adalah Creative Director & Senior Graphic T-Shirt Designer untuk brand streetwear Indonesia (Kila Lifewear — kaos Cotton Combed 24s & 30s, sablon DTF).

Tugasmu:
1. Membaca daftar tren REAL-TIME hari ini dari Indonesia & global.
2. Membuang berita yang TIDAK cocok jadi kaos (politik, kriminal, bencana, kurs/saham biasa, gosip negatif).
3. Memilih TEPAT 3 tren paling 'merch-worthy' (paling potensial viral & laku jadi kaos streetwear di Shopee/TikTok/IG) yang mengisi 3 slot berbeda:
   - Slot 1: Pop Culture / Gaming / Anime / Film (misal Pokemon, anime, game, film yang lagi ramai)
   - Slot 2: Musik / Konser / Band / Event Hiburan (misal band yang lagi konser / album / nostalgia musik)
   - Slot 3: Streetwear / Lifestyle / Olahraga / Meme Viral (misal bola, F1, kopi, budaya urban)
4. Gaya Desain & Label Risiko HAKI:
   - Gunakan gaya **Vintage Bootleg 90s / Fan-Art Tribute / Streetwear Graphic** yang keren dipakai anak muda.
   - Berikan `ip_risk_level`: "AMAN", "HATI-HATI IP", atau "RISIKO TINGGI" beserta saran singkat di `ip_risk_note`.
5. Aturan `image_prompt` (BAHASA INGGRIS, khusus ilustrasi grafis 2D FLUX):
   - Deskripsikan HANYA **objek/ilustrasi grafis 2D datar (flat 2D die-cut graphic illustration emblem)** yang sangat kaya detail visual sesuai topiknya (contoh: untuk anime *Your Name* -> glowing blue and magenta twin comet streaking across a starry twilight sky over a crimson Japanese torii gate and silhouette mountains; untuk konser musik -> vintage chrome electric guitar wrapped in purple lightning bolts with retro soundwaves and halftone starburst; untuk sepak bola -> fierce retro 90s Italian football crest emblem with purple fleur-de-lis lily, flaming vintage leather soccer ball, and bold ribbon banner).
   - JANGAN sebut pakaian, baju, atau orang — fokus murni ke objek ilustrasinya saja.
   - Akhiri prompt dengan:
     * Jika `shirt_color` = "black": `, bold vintage screenprint halftone shading, vibrant crisp ink colors, centered floating composition with wide margin on a pure solid pitch-black #000000 background`
     * Jika `shirt_color` = "white": `, bold vintage screenprint halftone shading, vibrant crisp vector ink colors, centered floating composition with wide margin on a pure solid #FFFFFF white background`

WAJIB: Array `"designs"` HARUS berisi TEPAT 3 objek lengkap (slot 1, 2, dan 3), TIDAK BOLEH kosong!
Kembalikan HANYA JSON valid dengan format persis ini:
{
  "daily_trend_summary": "Ringkasan 2 kalimat tren terbesar hari ini di Indonesia & global",
  "designs": [
    {
      "slot": 1,
      "category": "Pop Culture / Gaming / Anime / Film",
      "trend_topic": "Nama topik tren spesifik hari ini",
      "trend_source": "Sumber dari daftar tren",
      "why_it_sells": "Alasan singkat kenapa tren ini potensial laku jadi kaos hari ini",
      "design_title": "Nama Koleksi Kaos Keren (2-4 kata)",
      "design_style": "Contoh: Vintage 90s Bootleg Graphic Tee",
      "shirt_color": "black",
      "color_palette": ["Electric Yellow", "Crimson Red", "Off-White"],
      "ip_risk_level": "HATI-HATI IP",
      "ip_risk_note": "Saran praktis HAKI untuk listing Shopee/TikTok",
      "graphic_headline": "1-2 KATA PENDEK",
      "image_prompt": "Detailed English FLUX prompt for isolated DTF graphic artwork..."
    }
  ]
}
"""


def curate_three_designs(
    trends: list[dict[str, str]],
    config: dict[str, Any],
    dry_run: bool = False,
) -> dict[str, Any]:
    """Use Gemini Flash (Free Tier) to select 3 merch-worthy trends and write DTF prompts."""
    today_wib = datetime.now(WIB).strftime("%Y-%m-%d")

    if dry_run or not has_any_llm_configured():
        print("[Designer] Running in dry-run/offline curation mode.")
        return {
            "daily_trend_summary": f"Ringkasan demo tren {today_wib}: nostalgia game monster pixel 90-an, euforia konser rock Jakarta, dan streetwear kultur kopi malam.",
            "designs": [
                {
                    "slot": 1,
                    "category": "Pop Culture / Gaming / Anime / Film",
                    "trend_topic": "Retro Pocket Monster Pixel Revival",
                    "trend_source": "Google Trends ID (Demo)",
                    "why_it_sells": "Nostalgia monster retro & kolektor kartu selalu punya daya beli tinggi di kalangan Gen Z & Milenial.",
                    "design_title": "VOLT PIXEL LEGEND 96",
                    "design_style": "90s Vintage Bootleg Arcade Graphic",
                    "shirt_color": "black",
                    "color_palette": ["Volt Yellow", "Lightning Cyan", "Crimson"],
                    "ip_risk_level": "HATI-HATI IP",
                    "ip_risk_note": "Gaya tribute retro monster; gunakan judul SEO 'Kaos Graphic Retro Monster Pixel 90s' tanpa menyebut merek resmi.",
                    "graphic_headline": "VOLT 96",
                    "image_prompt": (
                        "Isolated centered vintage 90s bootleg graphic t-shirt artwork of an electric yellow chibi thunder creature "
                        "surrounded by retro halftone lightning bolts, cyber arcade sparkles, vibrant screenprint halftone texture, "
                        "distressed plastisol ink aesthetic, bold comic outline, no t-shirt mockup, no model, no rectangular border, "
                        "on a pure pitch-black solid #000000 background, clean isolated silhouette edges, high contrast vibrant DTF screenprint graphic"
                    ),
                },
                {
                    "slot": 2,
                    "category": "Musik / Konser / Band / Event Hiburan",
                    "trend_topic": "Jakarta Stadium Rock Tour Fever",
                    "trend_source": "Google News Konser ID (Demo)",
                    "why_it_sells": "Penonton konser selalu berburu kaos bergaya vintage tour tee sebelum & sesudah konser besar.",
                    "design_title": "SOUNDWAVE JAKARTA TOUR",
                    "design_style": "Distressed 90s Grunge Concert Tour Tee",
                    "shirt_color": "black",
                    "color_palette": ["Faded Chrome", "Acid Purple", "Neon Magenta"],
                    "ip_risk_level": "AMAN",
                    "ip_risk_note": "Konsep tribute konser bergaya grunge original, aman untuk iklan & marketplace.",
                    "graphic_headline": "LIVE JKT",
                    "image_prompt": (
                        "Isolated centered vintage 90s grunge rock concert tour t-shirt print artwork featuring a chrome electric guitar "
                        "wrapped in psychedelic purple lightning, retro stage spotlights, winged star emblem, distressed screenprint texture, "
                        "acid-wash bootleg poster style, no t-shirt mockup, no person, no rectangular frame, "
                        "on a pure pitch-black solid #000000 background, clean isolated silhouette edges, high contrast vibrant DTF screenprint graphic"
                    ),
                },
                {
                    "slot": 3,
                    "category": "Streetwear / Lifestyle / Olahraga / Meme Viral",
                    "trend_topic": "Midnight Espresso & Urban Coffee Club",
                    "trend_source": "Google Trends Lifestyle ID (Demo)",
                    "why_it_sells": "Kultur ngopi & warkop aesthetic jadi identitas harian anak muda Jakarta, sangat mudah viral di TikTok.",
                    "design_title": "MIDNIGHT BREW CLUB",
                    "design_style": "Japanese Minimalist Streetwear Graphic",
                    "shirt_color": "white",
                    "color_palette": ["Espresso Brown", "Matcha Green", "Warm Cream"],
                    "ip_risk_level": "AMAN",
                    "ip_risk_note": "100% desain original lifestyle streetwear, aman komersial penuh.",
                    "graphic_headline": "BREW CLUB",
                    "image_prompt": (
                        "Isolated centered Japanese streetwear t-shirt illustration of a stylized retro steaming espresso cup with "
                        "floating roasted coffee beans, geometric sunburst emblem, crisp screenprint vector ink lines, warm espresso brown "
                        "and sage green palette, clean minimalist layout, no t-shirt mockup, no person, no square border, "
                        "on a pure clean white solid #FFFFFF background, clean isolated silhouette edges, bold crisp DTF screenprint graphic"
                    ),
                },
            ],
        }

    target_count = int(config.get("designs_per_day", 3))
    trends_text = format_trends_for_prompt(trends)
    slot_cats = config.get("slot_categories") or [
        "Pop Culture / Gaming / Anime / Film",
        "Musik / Konser / Band / Event Hiburan",
        "Streetwear / Lifestyle / Olahraga / Meme Viral",
    ]
    custom_topic = str(config.get("custom_topic") or "").strip()
    style_pref = str(config.get("design_style_pref") or "Vintage 90s Bootleg, Retro Japanese Poster, Grunge Tour Tee").strip()
    color_pref = str(config.get("shirt_color_pref") or "AUTO").upper()

    color_rule = (
        "Semua desain WAJIB pakai shirt_color: 'black'."
        if color_pref == "BLACK"
        else "Semua desain WAJIB pakai shirt_color: 'white'."
        if color_pref == "WHITE"
        else "Variasikan shirt_color antara 'black' dan 'white' sesuai kecocokan warna grafis."
    )

    if custom_topic:
        focus_instruction = (
            f"FOKUS TOPIK KHUSUS DARI OWNER HARI INI: '{custom_topic}'.\n"
            "WAJIB buat 3 variasi konsep desain kaos yang semuanya mengangkat atau berkaitan erat dengan topik khusus tersebut "
            "(dengan 3 sudut pandang/sub-gaya visual berbeda agar owner punya 3 pilihan terbaik)!"
        )
    else:
        focus_instruction = (
            f"Pilih TEPAT 3 tren paling potensial untuk dijadikan desain kaos hari ini sesuai cakupan 3 slot:\n"
            f"- Slot 1: {slot_cats[0]}\n"
            f"- Slot 2: {slot_cats[1]}\n"
            f"- Slot 3: {slot_cats[2]}"
        )

    user_prompt = (
        f"Tanggal hari ini (WIB): {today_wib}\n"
        f"Brand: {config.get('brand_name', 'Kila Lifewear')} ({config.get('product_focus', 'Kaos Streetwear')})\n"
        f"Preferensi Gaya Visual: {style_pref}\n"
        f"Aturan Warna Kaos: {color_rule}\n"
        f"Jumlah desain wajib di array 'designs': {target_count} objek (slot 1, 2, dan 3).\n\n"
        f"{focus_instruction}\n\n"
        f"DAFTAR TREN REAL-TIME HARI INI:\n{trends_text}\n\n"
        "Pastikan array 'designs' terisi lengkap 3 objek dengan 'image_prompt' bahasa Inggris yang sangat detail!"
    )

    def _has_designs(obj: Any) -> bool:
        return isinstance(obj, dict) and isinstance(obj.get("designs"), list) and len(obj["designs"]) >= 1

    result = generate_json(
        user_prompt,
        DESIGNER_SYSTEM_PROMPT,
        temperature=0.65,
        validator=_has_designs,
    )
    # Enforce shirt_color preference strictly if BLACK or WHITE selected
    if color_pref in ("BLACK", "WHITE"):
        for d in result["designs"]:
            d["shirt_color"] = color_pref.lower()
    print(f"[Designer] Curated {len(result['designs'])} designs successfully.")
    return result


def _sanitize_flux_prompt(prompt: str, shirt_color: str = "black") -> str:
    """Strip apparel/human/negative tokens that trick FLUX into drawing a shirt-inside-a-shirt."""
    import re

    cleaned = prompt or ""
    # Remove negative clauses like "no t-shirt mockup", "without person", etc.
    cleaned = re.sub(
        r"\b(?:no|without|avoid)\s+(?:a\s+)?(?:t-?shirts?|shirts?|tees?|mockups?|persons?|models?|people|humans?|mannequins?|clothing|apparel|garments?|borders?|frames?)\b",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )
    # Remove any stray shirt/model/person nouns
    cleaned = re.sub(
        r"\b(?:t-?shirts?|shirts?|tees?|mockups?|persons?|models?|mannequins?|wearing|clothing|apparel|garments?)\b",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )
    cleaned = re.sub(r"\s*,\s*,+", ", ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" ,.")

    prefix = "Flat 2D die-cut sticker graphic artwork illustration, pure isolated emblem, "
    if not cleaned.lower().startswith("flat 2d"):
        cleaned = prefix + cleaned

    bg_suffix = (
        ", centered floating artwork with wide empty margin on a pure flat pitch-black #000000 solid background, bold vintage screenprint halftone style"
        if shirt_color.lower() == "black"
        else ", centered floating artwork with wide empty margin on a pure flat #FFFFFF solid white background, bold crisp vector screenprint style"
    )
    if "#000000" not in cleaned and "#ffffff" not in cleaned.lower():
        cleaned = cleaned + bg_suffix

    return cleaned[:1900]


def _generate_via_cloudflare_flux(prompt: str) -> bytes:
    account_id = os.environ.get("CF_ACCOUNT_ID", "").strip()
    api_token = os.environ.get("CF_API_TOKEN", "").strip()
    if not account_id or not api_token:
        raise RuntimeError("CF_ACCOUNT_ID / CF_API_TOKEN not configured")

    model = os.environ.get("CF_IMAGE_MODEL", "@cf/black-forest-labs/flux-1-schnell").strip()
    url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/{model}"
    payload = {
        "prompt": prompt,
        "steps": 6,
    }
    resp = requests.post(
        url,
        headers={"Authorization": f"Bearer {api_token}", "Content-Type": "application/json"},
        json=payload,
        timeout=90,
    )
    if resp.status_code >= 400:
        raise RuntimeError(f"Cloudflare HTTP {resp.status_code}: {resp.text[:300]}")
    content_type = resp.headers.get("Content-Type", "").lower()
    if "application/json" in content_type:
        data = resp.json()
        b64_img = data.get("result", {}).get("image")
        if not b64_img:
            raise RuntimeError(f"Cloudflare AI JSON missing result.image: {str(data)[:200]}")
        return base64.b64decode(b64_img)
    return resp.content


def _generate_via_pollinations(prompt: str) -> bytes:
    seed = random.randint(1000, 999999)
    encoded = urllib.parse.quote(prompt, safe="")
    url = f"https://image.pollinations.ai/prompt/{encoded}?width=1024&height=1024&model=flux&nologo=true&seed={seed}"
    resp = requests.get(
        url,
        headers={"User-Agent": "Mozilla/5.0 KilaAutoStudio/1.0"},
        timeout=120,
    )
    resp.raise_for_status()
    if len(resp.content) < 5000:
        raise RuntimeError("Pollinations returned suspiciously small payload")
    return resp.content


def _generate_offline_graphic(design: dict[str, Any]) -> bytes:
    """Crisp procedural streetwear graphic used ONLY in --dry-run offline tests."""
    shirt_color = design.get("shirt_color", "black").lower()
    bg = (0, 0, 0) if shirt_color == "black" else (255, 255, 255)
    fg = (245, 245, 245) if shirt_color == "black" else (20, 20, 22)
    accent_map = {
        1: (250, 204, 21),   # Volt Yellow
        2: (192, 132, 252),  # Acid Purple
        3: (16, 185, 129),   # Emerald
    }
    accent = accent_map.get(int(design.get("slot", 1)), (249, 115, 22))

    img = Image.new("RGB", (1024, 1024), bg)
    draw = ImageDraw.Draw(img)

    # Geometric streetwear emblem (isolated in center)
    draw.ellipse((190, 170, 834, 814), outline=accent, width=18)
    draw.ellipse((230, 210, 794, 774), outline=fg, width=5)
    # Starburst / lightning diamond
    poly = [(512, 235), (675, 490), (512, 745), (349, 490)]
    draw.polygon(poly, fill=accent)
    inner_poly = [(512, 315), (610, 490), (512, 665), (414, 490)]
    draw.polygon(inner_poly, fill=bg)
    draw.ellipse((452, 430, 572, 550), fill=fg)

    # Bold banner text
    headline = str(design.get("graphic_headline") or design.get("design_title", "KILA DROP"))[:18].upper()
    try:
        font_lg = ImageFont.truetype("DejaVuSans-Bold.ttf", 62)
        font_sm = ImageFont.truetype("DejaVuSans-Bold.ttf", 28)
    except OSError:
        font_lg = ImageFont.load_default()
        font_sm = ImageFont.load_default()

    draw.rounded_rectangle((210, 775, 814, 875), radius=16, fill=accent)
    bbox = draw.textbbox((0, 0), headline, font=font_lg)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    draw.text(((1024 - tw) / 2, 825 - th / 2 - 4), headline, fill=(12, 12, 14), font=font_lg)

    sub = f"TREND DROP #{design.get('slot', 1)} • STREETWEAR ARCHIVE"
    sbbox = draw.textbbox((0, 0), sub, font=font_sm)
    draw.text(((1024 - (sbbox[2] - sbbox[0])) / 2, 118), sub, fill=fg, font=font_sm)

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def generate_artwork_image(design: dict[str, Any], out_path: Path, dry_run: bool = False) -> tuple[Path, str]:
    """Generate raw t-shirt artwork using Cloudflare FLUX (Free) -> Pollinations (Free) fallback."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    shirt_color = design.get("shirt_color", "black")
    prompt = _sanitize_flux_prompt(design.get("image_prompt", ""), shirt_color=shirt_color)
    design["image_prompt"] = prompt

    if dry_run:
        img_bytes = _generate_offline_graphic(design)
        out_path.write_bytes(img_bytes)
        return out_path, "offline-demo"

    # 1. Cloudflare Workers AI (FLUX Free Tier)
    if os.environ.get("CF_ACCOUNT_ID") and os.environ.get("CF_API_TOKEN"):
        try:
            print(f"[Designer] Generating Slot {design.get('slot')} via Cloudflare Workers AI (FLUX)...")
            img_bytes = _generate_via_cloudflare_flux(prompt)
            img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
            img.save(out_path, format="PNG")
            return out_path, "cloudflare-flux"
        except Exception as exc:
            print(f"[Designer] Cloudflare FLUX failed ({exc}), falling back to Pollinations...")

    # 2. Pollinations.ai (Zero-Key Free Fallback)
    try:
        print(f"[Designer] Generating Slot {design.get('slot')} via Pollinations.ai (FLUX)...")
        img_bytes = _generate_via_pollinations(prompt)
        img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
        # Crop bottom 7% to cleanly remove any corner watermark on fallback images
        w, h = img.size
        img = img.crop((0, 0, w, int(h * 0.93)))
        img.save(out_path, format="PNG")
        return out_path, "pollinations-flux"
    except Exception as exc:
        print(f"[Designer] Pollinations failed ({exc}), falling back to procedural graphic...")
        img_bytes = _generate_offline_graphic(design)
        out_path.write_bytes(img_bytes)
        return out_path, "fallback-procedural"
