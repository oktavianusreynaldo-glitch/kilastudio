"""Agent 2 — Copywriter: Generates marketplace SEO, social captions, video script, and Veo/Grok AI prompts."""

from __future__ import annotations

import os
from typing import Any

from agents.llm_client import generate_json, has_any_llm_configured

COPYWRITER_SYSTEM_PROMPT = """Kamu adalah Senior E-Commerce & Viral Content Copywriter untuk brand kaos streetwear Indonesia (Kila Lifewear: Cotton Combed 24s & 30s, Oversize & Regular fit, Sablon DTF premium tahan cuci, jualan di Shopee, TikTok Shop, Instagram, & Threads).

Untuk setiap desain kaos yang diberikan, buat paket copywriting lengkap yang siap langsung copy-paste untuk launching!
Aturan penting:
1. Bahasa Indonesia yang natural, gaul tapi tetap rapi & profesional (tidak alay berlebihan).
2. Sediakan DUA versi judul SEO marketplace (maksimal 100 karakter):
   - `seo_title_main`: Judul optimal menangkap keyword tren hari ini.
   - `seo_title_safe`: Judul 100% aman HAKI (tanpa menyebut merek/karakter berhak cipta langsung — cocok untuk Shopee/TikTok Shop bila `ip_risk_level` bukan "AMAN").
3. Video script berdurasi 15 detik dibagi menjadi 4 beat yang tepat (`0-3s Hook`, `3-7s Visual Reveal`, `7-11s Detail Bahan & Sablon`, `11-15s CTA`).
4. Buat `hook_overlay_text` (maks 6 kata, punchy) & `cta_overlay_text` (maks 6 kata) yang akan otomatis dicetak di video 9:16 oleh Agent Video Editor.
5. Buat `veo_grok_video_prompt` dalam BAHASA INGGRIS yang siap user copy-paste ke Gemini Pro Web (Veo) atau Grok Imagine kalau mau render video model manusia sinematik.

Kembalikan HANYA JSON valid:
{
  "seo_title_main": "...",
  "seo_title_safe": "...",
  "marketplace_description": "Deskripsi produk terstruktur dengan bullet spesifikasi Combed 24s/30s, DTF, size chart ringkas, & call to action",
  "captions": {
    "instagram": "...",
    "tiktok": "...",
    "threads": "..."
  },
  "hashtags": "#KilaLifewear #KaosOversize ...",
  "hook_overlay_text": "LAGI VIRAL HARI INI!",
  "cta_overlay_text": "CHECKOUT SEBELUM SOLD OUT",
  "video_script_15s": [
    {"time": "0-3s", "scene": "Hook", "visual": "...", "voiceover": "..."},
    {"time": "3-7s", "scene": "Reveal", "visual": "...", "voiceover": "..."},
    {"time": "7-11s", "scene": "Detail", "visual": "...", "voiceover": "..."},
    {"time": "11-15s", "scene": "CTA", "visual": "...", "voiceover": "..."}
  ],
  "veo_grok_video_prompt": "Cinematic 9:16 vertical fashion reel of a stylish Indonesian young adult wearing this exact oversized graphic t-shirt..."
}
"""


def generate_copywriting(
    design: dict[str, Any],
    config: dict[str, Any],
    dry_run: bool = False,
) -> dict[str, Any]:
    """Generate complete launch copywriting package for a single design."""
    title = design.get("design_title", "KILA DROP")
    trend = design.get("trend_topic", "Streetwear Trend")
    style = design.get("design_style", "Vintage Streetwear")
    color_id = "Hitam" if design.get("shirt_color", "black") == "black" else "Putih"
    ip_risk = design.get("ip_risk_level", "AMAN")

    if dry_run or not has_any_llm_configured():
        return {
            "seo_title_main": f"Kaos Oversize {title} {trend[:25]} Vintage Graphic Cotton Combed 24s DTF Unisex",
            "seo_title_safe": f"Kaos Oversize {title} {style[:25]} Streetwear Cotton Combed 24s DTF Unisex",
            "marketplace_description": (
                f"🔥 LIMITED TREND DROP — {title}\n"
                f"Terinspirasi dari hype {trend} dengan sentuhan {style}.\n\n"
                "SPESIFIKASI PREMIUM:\n"
                "• Bahan: 100% Cotton Combed 24s Heavyweight (adem, tebal tidak menerawang) & opsi 30s\n"
                "• Sablon: High-Density DTF warna solid, tajam, lentur & tahan cuci berkali-kali\n"
                f"• Warna: {color_id} | Potongan: Oversize Unisex Streetwear\n"
                "• Ukuran: M / L / XL / XXL\n\n"
                "⚡ Stok batch pertama terbatas! Klik Keranjang Kuning / Checkout sekarang sebelum kehabisan."
            ),
            "captions": {
                "instagram": f"Yang lagi rame banget hari ini langsung kita jadiin wearable art ⚡ Meet {title} — {style} di atas Cotton Combed 24s adem & sablon DTF super tajam. Drop terbatas, klik link di bio sebelum sold out!",
                "tiktok": f"POV: baru rame {trend}, eh udah ada kaos {style}-nya yang se-clean ini 🔥 Bahan Combed 24s tebal adem, sablon gak pecah. Cek keranjang kuning sekarang!",
                "threads": f"Jujurly vibes {trend} hari ini cocok banget dijadiin kaos {style.lower()}. Drop kecil dulu buat yang cepet — komen 'MAU' kalau mau link-nya 👇",
            },
            "hashtags": "#KilaLifewear #KaosOversize #KaosStreetwear #VintageTee #CottonCombed24s #DTFPrint #OOTDIndonesia",
            "hook_overlay_text": f"TREND DROP: {title[:18]}",
            "cta_overlay_text": "LIMITED BATCH • CEK BIO",
            "video_script_15s": [
                {"time": "0-3s", "scene": "Hook", "visual": "Zoom cepat ke grafis kaos + teks hook besar", "voiceover": f"Lagi rame banget soal {trend}, langsung kita bikin versi streetwear-nya!"},
                {"time": "3-7s", "scene": "Reveal", "visual": "Full shot kaos flat-lay studio pencahayaan dramatis", "voiceover": f"Kenalin {title}, desain {style} yang clean dan gampang di-styling."},
                {"time": "7-11s", "scene": "Detail", "visual": "Close-up detail tekstur sablon DTF & bahan Combed 24s", "voiceover": "Pakai Cotton Combed 24s tebal tapi adem, plus sablon DTF tajam anti pecah."},
                {"time": "11-15s", "scene": "CTA", "visual": "Katalog card + badge limited batch", "voiceover": "Batch pertama terbatas banget, langsung checkout sekarang sebelum kehabisan!"},
            ],
            "veo_grok_video_prompt": (
                f"Vertical 9:16 fashion commercial video, slow-motion tracking shot of a stylish Indonesian young adult walking "
                f"through a moody golden-hour Jakarta urban street wearing this exact {design.get('shirt_color', 'black')} oversized "
                f"streetwear t-shirt featuring the centered '{title}' graphic print unchanged on the chest, crisp fabric movement, "
                f"shallow depth of field, 35mm cinematic film grain, natural lighting."
            ),
        }

    prompt = (
        f"Brand: {config.get('brand_name', 'Kila Lifewear')}\n"
        f"Produk: {config.get('product_focus')}\n"
        f"Nama Koleksi: {title}\n"
        f"Kategori Tren: {design.get('category')}\n"
        f"Topik Tren Hari Ini: {trend}\n"
        f"Alasan Potensial Laku: {design.get('why_it_sells')}\n"
        f"Gaya Desain: {style}\n"
        f"Warna Kaos: {color_id}\n"
        f"Level Risiko HAKI: {ip_risk} ({design.get('ip_risk_note', '')})\n\n"
        "Buat paket copywriting lengkap siap launching dalam format JSON sesuai instruksi."
    )
    raw = generate_json(prompt, COPYWRITER_SYSTEM_PROMPT, temperature=0.75)
    if not isinstance(raw, dict):
        raw = {}

    # Normalize keys so SEO / captions / scripts are NEVER blank even if an LLM varies casing or nesting
    lower_map = {str(k).lower(): v for k, v in raw.items()}
    nested_seo = lower_map.get("seo_titles") if isinstance(lower_map.get("seo_titles"), dict) else {}

    seo_main = (
        lower_map.get("seo_title_main")
        or lower_map.get("seo_utama")
        or nested_seo.get("main")
        or f"Kaos Oversize {title} {trend[:26]} Vintage Graphic Cotton Combed 24s DTF Unisex"
    )
    seo_safe = (
        lower_map.get("seo_title_safe")
        or lower_map.get("seo_aman_haki")
        or nested_seo.get("safe")
        or f"Kaos Oversize {title} {style[:26]} Streetwear Cotton Combed 24s DTF Unisex"
    )
    desc = (
        lower_map.get("marketplace_description")
        or lower_map.get("description")
        or f"Kaos Oversize {title} ({style}) — 100% Cotton Combed 24s tebal & adem, sablon DTF high-density tajam tahan cuci."
    )
    captions = lower_map.get("captions") if isinstance(lower_map.get("captions"), dict) else {}
    script = lower_map.get("video_script_15s") if isinstance(lower_map.get("video_script_15s"), list) else []

    return {
        "seo_title_main": str(seo_main).strip()[:100],
        "seo_title_safe": str(seo_safe).strip()[:100],
        "marketplace_description": str(desc).strip(),
        "captions": {
            "instagram": str(captions.get("instagram") or f"New Drop: {title} — {style} di atas Combed 24s & DTF tajam!"),
            "tiktok": str(captions.get("tiktok") or f"Lagi rame {trend}! Cek kaos {title} di keranjang kuning 🔥"),
            "threads": str(captions.get("threads") or f"Vibes {trend} hari ini cocok banget buat kaos {title}. Drop terbatas!"),
        },
        "hashtags": str(lower_map.get("hashtags") or "#KilaLifewear #KaosOversize #KaosStreetwear #Combed24s #DTFPrint"),
        "hook_overlay_text": str(lower_map.get("hook_overlay_text") or f"TREND DROP: {title[:18]}"),
        "cta_overlay_text": str(lower_map.get("cta_overlay_text") or "LIMITED BATCH • CEK BIO"),
        "video_script_15s": script or [
            {"time": "0-3s", "scene": "Hook", "visual": "Zoom grafis utama", "voiceover": f"Lagi rame soal {trend}, langsung kita bikin versi streetwear-nya!"},
            {"time": "3-7s", "scene": "Reveal", "visual": "Full mockup studio kaos", "voiceover": f"Kenalin {title}, desain {style} yang super clean."},
            {"time": "7-11s", "scene": "Detail", "visual": "Close-up sablon DTF", "voiceover": "Cotton Combed 24s adem tebal + sablon DTF tajam anti pecah."},
            {"time": "11-15s", "scene": "CTA", "visual": "Catalog card + CTA", "voiceover": "Stok batch pertama terbatas, checkout sekarang sebelum sold out!"},
        ],
        "veo_grok_video_prompt": str(
            lower_map.get("veo_grok_video_prompt")
            or f"Vertical 9:16 fashion reel of a stylish Indonesian young adult walking through Jakarta wearing this exact {design.get('shirt_color', 'black')} oversized graphic t-shirt with the centered '{title}' print unchanged, 35mm cinematic lighting."
        ),
    }
