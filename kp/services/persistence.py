"""
Persistence layer for AppState and general flags.

This module intentionally stores JSON under the configured save directory.
Data model evolution should be tolerant to missing keys.
"""
from __future__ import annotations

import dataclasses as dc
import json
import pathlib
from typing import Any, Dict

from ..config import Config
from ..core.state import AppState, Pet


class Persistence:
    def __init__(self, cfg: Config) -> None:
        self.cfg = cfg
        self.save_dir = pathlib.Path(cfg.persistence.save_dir)
        self.save_dir.mkdir(parents=True, exist_ok=True)
        self.state_path = self.save_dir / cfg.persistence.state_file

    def save_state(self, state: AppState) -> None:
        payload = dc.asdict(state)
        # Avoid future coupling on transient fields if added
        self.state_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def load_state(self) -> AppState:
        if not self.state_path.exists():
            return AppState()
        try:
            raw: Dict[str, Any] = json.loads(self.state_path.read_text(encoding="utf-8"))
            pet_raw = raw.get("pet", {})
            pet = Pet(
                name=pet_raw.get("name", "Kinito"),
                mood=pet_raw.get("mood", "neutral"),
                affection=int(pet_raw.get("affection", 0)),
            )
            flags = raw.get("flags", {}) or {}
            last_update = float(raw.get("last_update", 0.0))
            return AppState(pet=pet, flags=flags, last_update=last_update)
        except Exception:
            # Corrupt file? Start fresh.
            return AppState()
