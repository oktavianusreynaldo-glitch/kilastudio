"""Agent 4 — Video Editor: Renders automated 15s vertical 9:16 MP4 Reels/Shopee Videos via FFmpeg."""

from __future__ import annotations

import math
import shutil
import subprocess
import wave
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from agents.photo_editor import _load_font

W, H = 1080, 1920


def _wrap_text(draw: ImageDraw.ImageDraw, text: str, font: Any, max_width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        bb = draw.textbbox((0, 0), candidate, font=font)
        if bb[2] - bb[0] <= max_width or not current:
            current = candidate
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def _build_vertical_scene(
    square_img_path: Path,
    top_pill: str,
    headline: str,
    subline: str,
    accent_rgb: tuple[int, int, int],
    out_path: Path,
) -> Path:
    """Compose a sleek 1080x1920 editorial vertical frame from a 1080x1080 product asset."""
    src = Image.open(square_img_path).convert("RGB")

    # Blurred moody ambient background
    bg = src.resize((W, H), Image.Resampling.BILINEAR).filter(ImageFilter.GaussianBlur(radius=42))
    bg_arr = (np.array(bg, dtype=np.float32) * 0.32).clip(0, 255).astype(np.uint8)
    canvas = Image.fromarray(bg_arr, mode="RGB").convert("RGBA")

    # Centered framed product showcase (960x960 with rounded corners)
    card_size = 960
    fg = src.resize((card_size, card_size), Image.Resampling.LANCZOS).convert("RGBA")
    radius_mask = Image.new("L", (card_size, card_size), 0)
    ImageDraw.Draw(radius_mask).rounded_rectangle((0, 0, card_size, card_size), radius=42, fill=255)
    fg.putalpha(radius_mask)

    cx = (W - card_size) // 2
    cy = 440
    # Drop shadow behind card
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((cx + 12, cy + 20, cx + card_size + 12, cy + card_size + 20), radius=42, fill=(0, 0, 0, 150))
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=28))
    canvas = Image.alpha_composite(canvas, shadow)
    canvas.alpha_composite(fg, dest=(cx, cy))

    # Crisp typography overlay (top hook + bottom caption)
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    font_pill = _load_font(30, bold=True)
    font_head = _load_font(66, bold=True)
    font_sub = _load_font(34, bold=False)

    # Top pill
    p_text = top_pill.upper()
    pb = draw.textbbox((0, 0), p_text, font=font_pill)
    pw = (pb[2] - pb[0]) + 56
    px0 = (W - pw) // 2
    draw.rounded_rectangle((px0, 130, px0 + pw, 198), radius=34, fill=(*accent_rgb, 245))
    draw.text((px0 + 28, 146), p_text, fill=(14, 14, 18, 255), font=font_pill)

    # Main headline above card
    h_lines = _wrap_text(draw, headline.upper(), font_head, max_width=940)[:2]
    hy = 236
    for line in h_lines:
        lb = draw.textbbox((0, 0), line, font=font_head)
        lw = lb[2] - lb[0]
        draw.text(((W - lw) // 2, hy), line, fill=(255, 255, 255, 255), font=font_head)
        hy += 82

    # Bottom caption box
    s_lines = _wrap_text(draw, subline, font_sub, max_width=900)[:2]
    sy = 1480
    for line in s_lines:
        lb = draw.textbbox((0, 0), line, font=font_sub)
        lw = lb[2] - lb[0]
        draw.text(((W - lw) // 2, sy), line, fill=(235, 238, 245, 240), font=font_sub)
        sy += 52

    # Progress bar accent at very bottom
    draw.rounded_rectangle((140, 1740, W - 140, 1748), radius=4, fill=(255, 255, 255, 50))
    draw.rounded_rectangle((140, 1740, 560, 1748), radius=4, fill=(*accent_rgb, 230))

    final = Image.alpha_composite(canvas, overlay).convert("RGB")
    final.save(out_path, format="PNG")
    return out_path


def _generate_copyright_free_beat(wav_path: Path, duration_sec: float = 15.0, sr: int = 44100) -> Path:
    """Synthesize a clean, punchy copyright-free lo-fi streetwear beat (100% procedural)."""
    n_samples = int(duration_sec * sr)
    t = np.linspace(0.0, duration_sec, n_samples, endpoint=False, dtype=np.float32)

    # Warm chill minor chord progression (110 BPM)
    bpm = 110.0
    beat_len = 60.0 / bpm
    beat_phase = (t % beat_len) / beat_len

    # Soft kick drum on each beat
    kick_freq = 120.0 * np.exp(-beat_phase * 18.0) + 42.0
    kick_env = np.exp(-beat_phase * 14.0)
    kick = np.sin(2.0 * math.pi * kick_freq * beat_phase * beat_len) * kick_env * 0.34

    # Subtle hi-hat on 8th notes
    hat_phase = (t % (beat_len / 2.0)) / (beat_len / 2.0)
    rng = np.random.default_rng(123)
    hat = rng.uniform(-1.0, 1.0, n_samples).astype(np.float32) * np.exp(-hat_phase * 40.0) * 0.05

    # Warm pad chords shifting every 4 beats
    chords = [
        (220.0, 261.63, 329.63),  # Am
        (174.61, 220.0, 261.63),  # F
        (196.0, 246.94, 293.66),  # G
        (164.81, 196.0, 246.94),  # Em
    ]
    pad = np.zeros(n_samples, dtype=np.float32)
    bar_len = beat_len * 4.0
    for idx, freqs in enumerate(chords):
        start = idx * bar_len
        end = (idx + 1) * bar_len
        mask = ((t >= start) & (t < end)) | ((t >= start + 4 * bar_len) & (t < end + 4 * bar_len))
        if np.any(mask):
            seg_t = t[mask]
            wave_sum = sum(np.sin(2.0 * math.pi * f * seg_t) for f in freqs) / len(freqs)
            pad[mask] = wave_sum * 0.16

    mix = kick + hat + pad

    # Smooth fade in (0.6s) and fade out (1.2s)
    fade_in = np.minimum(t / 0.6, 1.0)
    fade_out = np.minimum(np.maximum((duration_sec - t) / 1.2, 0.0), 1.0)
    mix = np.clip(mix * fade_in * fade_out, -0.95, 0.95)

    pcm = (mix * 32767.0).astype(np.int16)
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    return wav_path


def render_vertical_reel(
    photos: dict[str, Path],
    design: dict[str, Any],
    copy: dict[str, Any],
    out_dir: Path,
    brand_name: str = "Kila Lifewear",
) -> Path | None:
    """Render 15-second 1080x1920 vertical promo video via FFmpeg."""
    ffmpeg_bin = shutil.which("ffmpeg")
    out_mp4 = out_dir / "05_reel_9x16.mp4"

    accent_map = {
        1: (250, 204, 21),   # Volt Yellow
        2: (192, 132, 252),  # Acid Purple
        3: (52, 211, 153),   # Emerald
    }
    accent = accent_map.get(int(design.get("slot", 1)), (250, 204, 21))

    title = str(design.get("design_title", "STREETWEAR DROP"))
    trend = str(design.get("trend_topic", "Trending Today"))
    style = str(design.get("design_style", "Vintage Streetwear Graphic"))
    hook = str(copy.get("hook_overlay_text") or f"LAGI VIRAL: {title}")
    cta = str(copy.get("cta_overlay_text") or "LIMITED BATCH • CEK BIO")

    scenes_dir = out_dir / "_video_scenes"
    scenes_dir.mkdir(parents=True, exist_ok=True)

    s1 = _build_vertical_scene(
        photos["catalog_hero"],
        top_pill=f"{brand_name} • TREND RADAR",
        headline=hook,
        subline=f"Terinspirasi hype: {trend}",
        accent_rgb=accent,
        out_path=scenes_dir / "scene_1.png",
    )
    s2 = _build_vertical_scene(
        photos["tee_studio"],
        top_pill=f"DROP #{design.get('slot', 1)} • {style[:22]}",
        headline=title,
        subline="Cutting Oversize Unisex • Nyaman Dipakai Harian",
        accent_rgb=accent,
        out_path=scenes_dir / "scene_2.png",
    )
    s3 = _build_vertical_scene(
        photos["detail_closeup"],
        top_pill="HIGH-DENSITY DTF PRINT",
        headline="TAJAM & ANTI PECAH",
        subline="100% Cotton Combed 24s Heavyweight • Adem & Tebal",
        accent_rgb=accent,
        out_path=scenes_dir / "scene_3.png",
    )
    s4 = _build_vertical_scene(
        photos["catalog_hero"],
        top_pill="READY STOCK LIMITED",
        headline=cta,
        subline=f"{brand_name} • Shopee & TikTok Shop",
        accent_rgb=accent,
        out_path=scenes_dir / "scene_4.png",
    )

    if not ffmpeg_bin:
        print("[VideoEditor] FFmpeg not installed locally; storyboard scenes generated, skipping MP4 encode.")
        return None

    wav_path = _generate_copyright_free_beat(scenes_dir / "beat.wav", duration_sec=15.0)

    # 4 still scenes -> zoompan generates exact 122 frames (4.067s @ 30fps) per scene
    # With 3 xfade overlaps of 0.4s => ~15.0s total smooth vertical reel
    filter_complex = (
        "[0:v]scale=1296:2304,zoompan=z='min(zoom+0.0010,1.12)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=122:s=1080x1920:fps=30,format=yuv420p,setpts=PTS-STARTPTS[v0];"
        "[1:v]scale=1296:2304,zoompan=z='min(zoom+0.0009,1.10)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=122:s=1080x1920:fps=30,format=yuv420p,setpts=PTS-STARTPTS[v1];"
        "[2:v]scale=1296:2304,zoompan=z='min(zoom+0.0011,1.14)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=122:s=1080x1920:fps=30,format=yuv420p,setpts=PTS-STARTPTS[v2];"
        "[3:v]scale=1296:2304,zoompan=z='min(zoom+0.0009,1.10)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=122:s=1080x1920:fps=30,format=yuv420p,setpts=PTS-STARTPTS[v3];"
        "[v0][v1]xfade=transition=fade:duration=0.4:offset=3.65[x01];"
        "[x01][v2]xfade=transition=slideleft:duration=0.4:offset=7.30[x02];"
        "[x02][v3]xfade=transition=fade:duration=0.4:offset=10.95[vout]"
    )

    cmd = [
        ffmpeg_bin,
        "-y",
        "-i", str(s1),
        "-i", str(s2),
        "-i", str(s3),
        "-i", str(s4),
        "-i", str(wav_path),
        "-filter_complex", filter_complex,
        "-map", "[vout]",
        "-map", "4:a",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "24",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "128k",
        "-shortest",
        "-movflags", "+faststart",
        str(out_mp4),
    ]

    print(f"[VideoEditor] Rendering 9:16 MP4 reel for Slot {design.get('slot')}...")
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        print(f"[VideoEditor] FFmpeg error: {proc.stderr[-500:]}")
        return None

    # Clean temp scene files to keep runner disk tidy
    shutil.rmtree(scenes_dir, ignore_errors=True)
    print(f"[VideoEditor] Reel ready: {out_mp4} ({out_mp4.stat().st_size / 1024:.1f} KB)")
    return out_mp4
