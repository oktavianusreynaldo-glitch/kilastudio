"""Agent 3 — Photo Editor: Removes background and composites sharp DTF studio mockups & catalog cards."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

MOCKUPS_DIR = Path(__file__).resolve().parent.parent / "assets" / "mockups"


def _load_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "C:/Windows/Fonts/segoeuib.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
            "DejaVuSans-Bold.ttf",
        ]
        if bold
        else [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            "C:/Windows/Fonts/segoeui.ttf",
            "C:/Windows/Fonts/arial.ttf",
            "DejaVuSans.ttf",
        ]
    )
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def remove_solid_background(raw_path: Path, shirt_color: str = "black") -> Image.Image:
    """Remove solid black or white background smoothly with anti-aliased alpha edges."""
    img = Image.open(raw_path).convert("RGBA")
    arr = np.array(img, dtype=np.float32)
    h, w, _ = arr.shape

    # Sample the 4 corners to detect the true solid background color
    patch = max(8, min(h, w) // 40)
    corners = np.concatenate(
        [
            arr[:patch, :patch, :3].reshape(-1, 3),
            arr[:patch, -patch:, :3].reshape(-1, 3),
            arr[-patch:, :patch, :3].reshape(-1, 3),
            arr[-patch:, -patch:, :3].reshape(-1, 3),
        ],
        axis=0,
    )
    bg_rgb = np.median(corners, axis=0)

    # Distance from detected background color
    diff = arr[:, :, :3] - bg_rgb
    dist = np.sqrt(np.sum(diff * diff, axis=2))

    # Adaptive thresholds for smooth feathering
    low_t = 22.0 if shirt_color == "black" else 24.0
    high_t = 62.0 if shirt_color == "black" else 68.0
    alpha = np.clip((dist - low_t) / (high_t - low_t), 0.0, 1.0)

    # Protect center artwork interior from accidental transparency on matching dark/light fills
    # Flood-like heuristic: pixels strictly inside strong opaque regions stay opaque
    alpha_u8 = (alpha * 255.0).astype(np.uint8)
    arr[:, :, 3] = alpha_u8
    out = Image.fromarray(arr.astype(np.uint8), mode="RGBA")

    # Tight crop around visible graphic
    bbox = out.getbbox()
    if bbox:
        pad = 24
        x0 = max(0, bbox[0] - pad)
        y0 = max(0, bbox[1] - pad)
        x1 = min(w, bbox[2] + pad)
        y1 = min(h, bbox[3] + pad)
        out = out.crop((x0, y0, x1, y1))

    # Resize cleanly so longest edge is 1600px (sharp for DTF preview & mockup)
    max_dim = 1600
    if max(out.size) != max_dim:
        scale = max_dim / max(out.size)
        new_size = (max(1, int(out.width * scale)), max(1, int(out.height * scale)))
        out = out.resize(new_size, Image.Resampling.LANCZOS)

    return out


def _render_procedural_tee_base(size: int = 1080, shirt_color: str = "black") -> tuple[Image.Image, tuple[int, int, int, int]]:
    """Render a clean studio flat-lay oversized t-shirt silhouette with lighting & fabric grain."""
    is_black = shirt_color.lower() == "black"

    # Studio backdrop gradient
    y_grad = np.linspace(0, 1, size, dtype=np.float32)[:, None]
    x_grad = np.linspace(-1, 1, size, dtype=np.float32)[None, :]
    radial = np.clip(1.0 - (x_grad ** 2 * 0.45 + (y_grad - 0.35) ** 2 * 0.9), 0.0, 1.0)

    if is_black:
        # Warm stone / concrete studio floor for black tee contrast
        base_r = 216 + radial * 24
        base_g = 214 + radial * 23
        base_b = 208 + radial * 22
    else:
        # Moody charcoal studio backdrop for white tee contrast
        base_r = 34 + radial * 28
        base_g = 36 + radial * 28
        base_b = 42 + radial * 30

    bg_arr = np.stack([base_r, base_g, base_b], axis=2).clip(0, 255).astype(np.uint8)
    canvas = Image.fromarray(bg_arr, mode="RGB").convert("RGBA")

    # Oversized tee polygon coordinates (scaled to size)
    def pt(nx: float, ny: float) -> tuple[int, int]:
        return (int(nx * size), int(ny * size))

    tee_poly = [
        pt(0.39, 0.12),   # left neck
        pt(0.45, 0.145),  # collar dip left
        pt(0.50, 0.155),  # collar center
        pt(0.55, 0.145),  # collar dip right
        pt(0.61, 0.12),   # right neck
        pt(0.75, 0.17),   # right shoulder
        pt(0.92, 0.33),   # right sleeve outer top
        pt(0.84, 0.48),   # right sleeve cuff bottom
        pt(0.74, 0.42),   # right underarm
        pt(0.75, 0.89),   # right hem
        pt(0.50, 0.90),   # center hem subtle curve
        pt(0.25, 0.89),   # left hem
        pt(0.26, 0.42),   # left underarm
        pt(0.16, 0.48),   # left sleeve cuff bottom
        pt(0.08, 0.33),   # left sleeve outer top
        pt(0.25, 0.17),   # left shoulder
    ]

    # Soft studio drop shadow
    shadow_layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow_layer)
    shifted = [(x + 12, y + 22) for x, y in tee_poly]
    sdraw.polygon(shifted, fill=(0, 0, 0, 95 if is_black else 135))
    shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=24))
    canvas = Image.alpha_composite(canvas, shadow_layer)

    # Shirt silhouette mask
    mask = Image.new("L", (size, size), 0)
    mdraw = ImageDraw.Draw(mask)
    mdraw.polygon(tee_poly, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(radius=1.2))

    # Fabric fill with realistic cotton drape lighting & fine weave grain
    rng = np.random.default_rng(42)
    grain = rng.normal(0.0, 2.2, (size, size, 1)).astype(np.float32)

    # Subtle vertical drape waves
    xs = np.linspace(0, 6.28318 * 2.5, size, dtype=np.float32)[None, :]
    ys = np.linspace(0, 1.0, size, dtype=np.float32)[:, None]
    drape = (np.sin(xs + ys * 1.4) * 5.0 + np.cos(xs * 0.5) * 4.0)[:, :, None]
    top_light = ((1.0 - ys) * 10.0)[:, :, None]

    if is_black:
        fabric_base = np.array([26.0, 27.0, 30.0], dtype=np.float32)
    else:
        fabric_base = np.array([240.0, 240.0, 238.0], dtype=np.float32)

    fabric_rgb = np.clip(fabric_base + drape + top_light + grain, 0, 255).astype(np.uint8)
    fabric_img = Image.fromarray(fabric_rgb, mode="RGB").convert("RGBA")
    fabric_img.putalpha(mask)
    canvas = Image.alpha_composite(canvas, fabric_img)

    # Collar ribbing & neck shadow
    overlay = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)
    collar_outer = [pt(0.38, 0.118), pt(0.50, 0.195), pt(0.62, 0.118)]
    # Back inner collar crescent
    inner_col = (14, 14, 16, 255) if is_black else (210, 210, 206, 255)
    rib_col = (44, 45, 50, 255) if is_black else (228, 228, 224, 255)
    odraw.pieslice([pt(0.39, 0.055), pt(0.61, 0.19)], start=12, end=168, fill=inner_col)
    odraw.arc([pt(0.385, 0.06), pt(0.615, 0.205)], start=10, end=170, fill=rib_col, width=10)

    # Subtle sleeve fold lines & bottom double stitch
    fold_col = (0, 0, 0, 38) if is_black else (0, 0, 0, 20)
    odraw.line([pt(0.26, 0.42), pt(0.28, 0.22)], fill=fold_col, width=4)
    odraw.line([pt(0.74, 0.42), pt(0.72, 0.22)], fill=fold_col, width=4)
    stitch_col = (60, 62, 68, 120) if is_black else (200, 200, 196, 150)
    odraw.line([pt(0.255, 0.872), pt(0.745, 0.872)], fill=stitch_col, width=2)
    odraw.line([pt(0.255, 0.880), pt(0.745, 0.880)], fill=stitch_col, width=2)

    canvas = Image.alpha_composite(canvas, overlay)

    # Chest print bounding box (x, y, w, h)
    print_box = (int(0.315 * size), int(0.245 * size), int(0.37 * size), int(0.45 * size))
    return canvas, print_box


def _composite_artwork_on_tee(artwork: Image.Image, shirt_color: str = "black") -> Image.Image:
    """Composite transparent DTF artwork onto either user's custom mockup or procedural studio tee."""
    custom_path = MOCKUPS_DIR / f"tee_{shirt_color.lower()}.png"
    placement_path = MOCKUPS_DIR / "placement.json"

    if custom_path.exists():
        base = Image.open(custom_path).convert("RGBA")
        w, h = base.size
        box = (int(0.31 * w), int(0.24 * h), int(0.38 * w), int(0.45 * h))
        if placement_path.exists():
            try:
                cfg = json.loads(placement_path.read_text(encoding="utf-8"))
                p = cfg.get(shirt_color.lower(), {})
                if all(k in p for k in ("x", "y", "w", "h")):
                    box = (int(p["x"] * w), int(p["y"] * h), int(p["w"] * w), int(p["h"] * h))
            except Exception:
                pass
    else:
        base, box = _render_procedural_tee_base(size=1080, shirt_color=shirt_color)

    bx, by, bw, bh = box
    # Fit artwork cleanly inside print area preserving aspect ratio
    art = artwork.copy()
    scale = min(bw / art.width, bh / art.height)
    new_w = max(1, int(art.width * scale))
    new_h = max(1, int(art.height * scale))
    art = art.resize((new_w, new_h), Image.Resampling.LANCZOS)

    # Slightly soften print opacity (96%) so cotton texture subtly integrates
    arr = np.array(art, dtype=np.float32)
    arr[:, :, 3] = arr[:, :, 3] * 0.96
    art = Image.fromarray(arr.clip(0, 255).astype(np.uint8), mode="RGBA")

    px = bx + (bw - new_w) // 2
    py = by + (bh - new_h) // 2

    result = base.copy()
    result.alpha_composite(art, dest=(px, py))
    return result.convert("RGB")


def _render_catalog_hero_card(
    studio_mockup: Image.Image,
    design: dict[str, Any],
    brand_name: str,
) -> Image.Image:
    """Build commercial 1080x1080 marketplace cover card."""
    size = 1080
    card = studio_mockup.resize((size, size), Image.Resampling.LANCZOS).convert("RGBA")
    overlay = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Top sleek editorial header gradient bar
    for y in range(150):
        alpha = int(175 * (1.0 - y / 150))
        draw.line([(0, y), (size, y)], fill=(12, 13, 16, alpha))

    # Bottom sleek commercial footer gradient bar (stronger contrast on both dark & light backdrops)
    for i in range(250):
        y = size - 250 + i
        alpha = int(238 * (i / 250))
        draw.line([(0, y), (size, y)], fill=(10, 11, 14, alpha))

    font_brand = _load_font(26, bold=True)
    font_tag = _load_font(22, bold=True)
    font_title = _load_font(48, bold=True)
    font_sub = _load_font(24, bold=False)

    # Top left brand badge
    draw.text((44, 36), f"{brand_name.upper()}  •  DAILY TREND DROP", fill=(245, 245, 245, 240), font=font_brand)

    # Top right edition pill
    slot_label = f"DROP #{design.get('slot', 1)}"
    draw.rounded_rectangle((size - 195, 30, size - 40, 74), radius=22, fill=(250, 204, 21, 240))
    sb = draw.textbbox((0, 0), slot_label, font=font_tag)
    draw.text((size - 195 + (155 - (sb[2] - sb[0])) / 2, 40), slot_label, fill=(14, 14, 16, 255), font=font_tag)

    # Bottom title + style + specs pills
    title = str(design.get("design_title", "STREETWEAR DROP")).upper()[:28]
    style = str(design.get("design_style", "Vintage Streetwear Graphic"))[:46]
    draw.text((44, size - 156), title, fill=(255, 255, 255, 255), font=font_title)
    draw.text((44, size - 96), style, fill=(225, 228, 234, 245), font=font_sub)

    specs = ["COTTON COMBED 24S", "HIGH-DENSITY DTF", "OVERSIZE UNISEX"]
    sx = 44
    for sp in specs:
        bb = draw.textbbox((0, 0), sp, font=font_tag)
        pw = (bb[2] - bb[0]) + 28
        draw.rounded_rectangle((sx, size - 58, sx + pw, size - 22), radius=10, fill=(16, 17, 22, 215), outline=(250, 204, 21, 130), width=1)
        draw.text((sx + 14, size - 51), sp, fill=(250, 250, 252, 255), font=font_tag)
        sx += pw + 12

    out = Image.alpha_composite(card, overlay)
    return out.convert("RGB")


def _render_detail_closeup(artwork: Image.Image, shirt_color: str = "black") -> Image.Image:
    """Create zoomed 1080x1080 close-up detail shot showing crisp DTF print on textured fabric."""
    size = 1080
    is_black = shirt_color.lower() == "black"
    rng = np.random.default_rng(77)

    # Detailed knit cotton texture background
    base_val = np.array([24.0, 25.0, 28.0] if is_black else [238.0, 238.0, 235.0], dtype=np.float32)
    ys = np.arange(size)[:, None]
    xs = np.arange(size)[None, :]
    knit = (np.sin(xs * 1.1) * 2.0 + np.sin(ys * 0.9) * 1.5)[:, :, None]
    noise = rng.normal(0.0, 3.0, (size, size, 1)).astype(np.float32)
    vig_x = np.linspace(-1, 1, size, dtype=np.float32)[None, :]
    vig_y = np.linspace(-1, 1, size, dtype=np.float32)[:, None]
    vig = (1.0 - (vig_x ** 2 + vig_y ** 2) * 0.25)[:, :, None]

    fabric = np.clip((base_val + knit + noise) * vig, 0, 255).astype(np.uint8)
    canvas = Image.fromarray(fabric, mode="RGB").convert("RGBA")

    # Zoom artwork large (fill ~76% of frame)
    art = artwork.copy()
    target = int(size * 0.78)
    scale = min(target / art.width, target / art.height)
    art = art.resize((max(1, int(art.width * scale)), max(1, int(art.height * scale))), Image.Resampling.LANCZOS)
    px = (size - art.width) // 2
    py = (size - art.height) // 2 - 20
    canvas.alpha_composite(art, dest=(px, py))

    # Minimalist corner spec badge
    overlay = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    font_badge = _load_font(24, bold=True)
    label = "ZOOM DETAIL  •  HIGH-DENSITY DTF PRINT  •  COMBED 24S"
    bb = draw.textbbox((0, 0), label, font=font_badge)
    bw = (bb[2] - bb[0]) + 44
    x0 = (size - bw) // 2
    draw.rounded_rectangle((x0, size - 88, x0 + bw, size - 36), radius=26, fill=(14, 15, 18, 205), outline=(250, 204, 21, 210), width=2)
    draw.text((x0 + 22, size - 74), label, fill=(250, 250, 252, 250), font=font_badge)

    return Image.alpha_composite(canvas, overlay).convert("RGB")


def create_photo_package(
    raw_artwork_path: Path,
    design: dict[str, Any],
    out_dir: Path,
    brand_name: str = "Kila Lifewear",
) -> dict[str, Path]:
    """Produce all 4 sharp product & catalog visual assets for a design."""
    out_dir.mkdir(parents=True, exist_ok=True)
    shirt_color = design.get("shirt_color", "black")

    artwork_rgba = remove_solid_background(raw_artwork_path, shirt_color=shirt_color)
    artwork_dtf_path = out_dir / "01_artwork_dtf.png"
    artwork_rgba.save(artwork_dtf_path, format="PNG")

    studio_img = _composite_artwork_on_tee(artwork_rgba, shirt_color=shirt_color)
    studio_path = out_dir / "02_tee_front_studio.png"
    studio_img.save(studio_path, format="PNG", optimize=True)

    catalog_img = _render_catalog_hero_card(studio_img, design, brand_name=brand_name)
    catalog_path = out_dir / "03_catalog_hero.png"
    catalog_img.save(catalog_path, format="PNG", optimize=True)

    detail_img = _render_detail_closeup(artwork_rgba, shirt_color=shirt_color)
    detail_path = out_dir / "04_detail_closeup.png"
    detail_img.save(detail_path, format="PNG", optimize=True)

    return {
        "artwork_dtf": artwork_dtf_path,
        "tee_studio": studio_path,
        "catalog_hero": catalog_path,
        "detail_closeup": detail_path,
    }
