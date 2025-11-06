"""
Desktop integration service.

Abstracts file creation so the app can create harmless artifacts either in a
sandbox "fake desktop" or, if explicitly enabled, on the real Desktop.

Safety PRINCIPLES:
- Never delete or overwrite existing files.
- Real desktop writes are opt-in via config.real_desktop_integration.
- Filenames are sanitized to avoid path traversal or reserved names.
"""
from __future__ import annotations

import datetime as dt
import os
import pathlib
import re
from typing import Optional

from ..config import Config

RESERVED = {"CON", "PRN", "AUX", "NUL"} | {f"COM{i}" for i in range(1, 10)} | {f"LPT{i}" for i in range(1, 10)}
SANITIZE_RE = re.compile(r"[^\w\-\. ]+")


class DesktopIntegration:
    def __init__(self, cfg: Config) -> None:
        self.cfg = cfg

    def _desktop_path(self) -> pathlib.Path:
        if self.cfg.safe_mode or not self.cfg.real_desktop_integration:
            return self.cfg.sandbox_desktop_path
        # Real Desktop path (Windows/macOS/Linux roughly)
        home = pathlib.Path.home()
        desktop = home / "Desktop"
        return desktop

    def _safe_name(self, name: str) -> str:
        name = SANITIZE_RE.sub("_", name).strip(" .") or "note"
        root, dot, ext = name.partition(".")
        if root.upper() in RESERVED:
            root = f"_{root}"
        return root + (dot + ext if ext else "")

    def create_note(self, title: str, content: str) -> pathlib.Path:
        """Create a timestamped text file on the selected desktop path.

        - Ensures unique filename by adding a numeric suffix if needed.
        - Returns the path of the created file.
        """
        base_dir = self._desktop_path()
        base_dir.mkdir(parents=True, exist_ok=True)

        ts = dt.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        safe_title = self._safe_name(title) or "note"
        stem = f"{ts} - {safe_title}"
        candidate = base_dir / f"{stem}.txt"
        i = 1
        while candidate.exists():
            candidate = base_dir / f"{stem} ({i}).txt"
            i += 1

        # Write file atomically
        content = (
            f"KinitoPy Artifact\n\n"
            f"Title: {title}\n"
            f"Time: {dt.datetime.now().isoformat()}\n"
            f"Mode: {'SAFE' if self.cfg.safe_mode or not self.cfg.real_desktop_integration else 'REAL_DESKTOP'}\n"
            f"---\n{content}\n"
        )
        candidate.write_text(content, encoding="utf-8")
        return candidate
