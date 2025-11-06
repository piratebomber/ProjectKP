"""
Wallpaper retrieval and scaling utilities.

- On Windows, uses SystemParametersInfoW(SPI_GETDESKWALLPAPER) to read the path.
- Falls back to None if unavailable.
- Provides helper to load and scale wallpaper to a target size with aspect fill.

Requires Pillow for robust image format support.
"""
from __future__ import annotations

import ctypes
import os
import pathlib
from typing import Optional, Tuple

from PIL import Image, ImageTk

SPI_GETDESKWALLPAPER = 0x0073
MAX_PATH = 260


def get_system_wallpaper_path() -> Optional[pathlib.Path]:
    """Return the OS wallpaper path if retrievable, else None.

    Currently implemented for Windows; returns None on failure or other OS.
    """
    try:
        buf = ctypes.create_unicode_buffer(MAX_PATH)
        if ctypes.windll.user32.SystemParametersInfoW(SPI_GETDESKWALLPAPER, MAX_PATH, buf, 0):
            p = pathlib.Path(buf.value)
            if p.exists():
                return p
    except Exception:
        return None
    return None


def load_scaled_wallpaper(path: pathlib.Path, target: Tuple[int, int]) -> Optional[ImageTk.PhotoImage]:
    """Load and scale the wallpaper with aspect fill to the target size.

    Returns an ImageTk.PhotoImage or None on error.
    """
    try:
        img = Image.open(path).convert("RGB")
        tw, th = max(1, target[0]), max(1, target[1])
        iw, ih = img.size
        # Aspect fill: scale to cover the area, then center-crop
        scale = max(tw / iw, th / ih)
        nw, nh = int(iw * scale), int(ih * scale)
        img = img.resize((nw, nh), Image.LANCZOS)
        left = max(0, (nw - tw) // 2)
        top = max(0, (nh - th) // 2)
        img = img.crop((left, top, left + tw, top + th))
        return ImageTk.PhotoImage(img)
    except Exception:
        return None
