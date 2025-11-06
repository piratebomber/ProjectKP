"""
System app opener with strict allowlist and opt-in permission.
"""
from __future__ import annotations

import os
import shutil
import subprocess
from typing import Optional

from ..config import Config


class SystemAppOpener:
    def __init__(self, cfg: Config) -> None:
        self.cfg = cfg

    def open_allowed(self, app: str) -> bool:
        """Open a whitelisted system app if permissions allow.

        Returns True if launched, False otherwise.
        """
        if not (self.cfg.permissions.allow_open_system_apps and app in self.cfg.permissions.allowed_apps):
            return False
        # Try locating the app on PATH or via startfile on Windows
        try:
            if os.name == "nt":
                # On Windows, os.startfile can open well-known executables by name
                os.startfile(app)  # type: ignore[attr-defined]
                return True
            else:
                exe = shutil.which(app)
                if not exe:
                    return False
                subprocess.Popen([exe])
                return True
        except Exception:
            return False
