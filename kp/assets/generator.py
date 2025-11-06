"""
Procedural asset generation (no external image files).

Uses Pillow to generate icons, gradients, and noise textures fully in Python.
Outputs are returned as ImageTk.PhotoImage for easy Tkinter use. Nothing is
written to disk; assets are generated on demand and should be retained in
memory to prevent garbage collection.
"""
from __future__ import annotations

import math
import random
from typing import Iterable, Tuple

from PIL import Image, ImageDraw, ImageFilter, ImageTk, ImageFont

Color = Tuple[int, int, int]


def _hex_to_rgb(h: str) -> Color:
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def gradient(size: Tuple[int, int], colors: Iterable[str], *, vertical: bool = True) -> Image.Image:
    w, h = size
    stops = [ _hex_to_rgb(c) for c in colors ]
    base = Image.new("RGB", size)
    pix = base.load()
    for y in range(h):
        t = y / max(1, h-1) if vertical else 0
        # simple 2-stop lerp (extend if more)
        if len(stops) == 1:
            r, g, b = stops[0]
        else:
            s0, s1 = stops[0], stops[-1]
            r = int(s0[0] + (s1[0]-s0[0]) * t)
            g = int(s0[1] + (s1[1]-s0[1]) * t)
            b = int(s0[2] + (s1[2]-s0[2]) * t)
        for x in range(w):
            pix[x, y] = (r, g, b)
    return base


def noise_texture(size: Tuple[int, int], *, scale: int = 8, seed: int | None = None) -> Image.Image:
    """Simple value-noise texture by blurring random pixels.

    - scale controls blur strength and feature size.
    """
    if seed is not None:
        random.seed(seed)
    w, h = size
    img = Image.new("L", size)
    px = img.load()
    for y in range(h):
        for x in range(w):
            px[x, y] = random.randint(0, 255)
    # Multi-pass blur to get large soft patterns
    for _ in range(max(1, scale // 4)):
        img = img.filter(ImageFilter.GaussianBlur(radius=scale / 2))
    return img.convert("RGB")


def overlay_tint(img: Image.Image, color: str, alpha: float) -> Image.Image:
    r, g, b = _hex_to_rgb(color)
    tint = Image.new("RGB", img.size, (r, g, b))
    return Image.blend(img, tint, alpha)


def rounded_rect(draw: ImageDraw.ImageDraw, xy, radius: int, fill: Color) -> None:
    x0, y0, x1, y1 = xy
    draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=fill)


def make_app_icon(size: int = 64) -> ImageTk.PhotoImage:
    bg = gradient((size, size), ["#1a2333", "#243247"])  # blue-ish
    dr = ImageDraw.Draw(bg)
    rounded_rect(dr, (4, 4, size-4, size-4), radius=size//6, fill=(34, 52, 77))
    # Accent corner
    dr.polygon([(size-18, 4), (size-4, 4), (size-4, 18)], fill=(122, 162, 255))
    # Glyph letter
    try:
        font = ImageFont.load_default()
    except Exception:
        font = None
    dr.text((size//3, size//3), "A", fill=(200, 220, 255), font=font)
    return ImageTk.PhotoImage(bg)


def make_doc_icon(size: int = 64) -> ImageTk.PhotoImage:
    bg = gradient((size, size), ["#1b1f24", "#242a31"])  # gray-ish
    dr = ImageDraw.Draw(bg)
    rounded_rect(dr, (4, 4, size-4, size-4), radius=size//8, fill=(30, 36, 44))
    # Folded corner effect
    dr.polygon([(size-18, 4), (size-4, 4), (size-4, 18)], fill=(90, 100, 115))
    for i in range(3):
        y = 12 + i*12
        dr.rectangle((12, y, size-12, y+3), fill=(140, 155, 170))
    return ImageTk.PhotoImage(bg)


def make_noise_bg(size: Tuple[int, int], *, tint: str = "#0b0b0f", strength: float = 0.2, scale: int = 10) -> ImageTk.PhotoImage:
    base = noise_texture(size, scale=scale)
    out = overlay_tint(base, tint, strength)
    return ImageTk.PhotoImage(out)
