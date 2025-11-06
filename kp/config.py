"""
Configuration loader for KinitoPy (Project KP).

This module defines a typed configuration object with sensible defaults and
loads overrides from kinito_config.yaml. It is intentionally strict about
unexpected keys to catch configuration mistakes early.
"""
from __future__ import annotations

import dataclasses as dc
import json
import os
import pathlib
import typing as t

try:
    import yaml  # type: ignore
except Exception:
    # Minimal YAML parser fallback: accept JSON superset subset via json.loads
    yaml = None


@dc.dataclass(frozen=True)
class UIConfig:
    window_title: str = "KinitoPy - Project KP"
    width: int = 1000
    height: int = 700
    background: str = "#0b0b0f"
    wallpaper_mode: str = "system"  # system|none
    wallpaper_parallax: float = 0.03  # fraction of canvas movement
    transition_glitch: bool = True
    transition_fade: bool = False


@dc.dataclass(frozen=True)
class MazeConfig:
    rows: int = 15
    cols: int = 21
    cell_size: int = 24


@dc.dataclass(frozen=True)
class TerminalPuzzleConfig:
    prompt: str = "unlock CORE: enter phrase ->"
    target_phrase: str = "THE DOOR OPENS"


@dc.dataclass(frozen=True)
class MinigamesConfig:
    maze: MazeConfig = MazeConfig()
    terminal_puzzle: TerminalPuzzleConfig = TerminalPuzzleConfig()


@dc.dataclass(frozen=True)
class PersistenceConfig:
    save_dir: str = "sandbox/app_data"
    state_file: str = "state.json"


@dc.dataclass(frozen=True)
class PermissionsConfig:
    ask_personal_questions: bool = True
    allow_open_system_apps: bool = False  # opt-in only
    allowed_apps: tuple[str, ...] = ("notepad.exe", "calc.exe")


@dc.dataclass(frozen=True)
class HorrorConfig:
    escalation_speed: float = 1.0  # 1.0 = normal, >1 faster
    imagery_intensity: int = 2  # 0..3
    enable_overlays: bool = True


@dc.dataclass(frozen=True)
class Config:
    safe_mode: bool = True
    real_desktop_integration: bool = False
    sandbox_root: str = "sandbox"
    sandbox_desktop_name: str = "Desktop"
    ui: UIConfig = UIConfig()
    minigames: MinigamesConfig = MinigamesConfig()
    persistence: PersistenceConfig = PersistenceConfig()
    permissions: PermissionsConfig = PermissionsConfig()
    horror: HorrorConfig = HorrorConfig()

    @property
    def sandbox_desktop_path(self) -> pathlib.Path:
        return pathlib.Path(self.sandbox_root) / self.sandbox_desktop_name

    @property
    def save_dir_path(self) -> pathlib.Path:
        return pathlib.Path(self.persistence.save_dir)


def _deep_update(base: dict, overrides: dict) -> dict:
    """Recursively update nested dictionaries.

    - Only keys already present in base are allowed; this guards against typos.
    - Values that are mappings are merged recursively; scalars are replaced.
    """
    for k, v in overrides.items():
        if k not in base:
            raise KeyError(f"Unknown config key: {k}")
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            base[k] = _deep_update(dict(base[k]), v)
        else:
            base[k] = v
    return base


def _asdict(cfg: Config) -> dict:
    return dc.asdict(cfg)


def load_config(root: t.Optional[t.Union[str, os.PathLike]] = None) -> Config:
    """Load Config from kinito_config.yaml at project root.

    Behavior:
    - Builds defaults, then overlays values from YAML if present.
    - If PyYAML is unavailable, attempts to parse as JSON.
    - Validates keys strictly; unknown keys raise KeyError.
    - Ensures sandbox and persistence directories exist.
    """
    defaults = _asdict(Config())
    root_path = pathlib.Path(root or pathlib.Path.cwd())
    cfg_path = root_path / "kinito_config.yaml"

    if cfg_path.exists():
        text = cfg_path.read_text(encoding="utf-8")
        if yaml is not None:
            raw = t.cast(dict, yaml.safe_load(text) or {})
        else:
            # Allow JSON when yaml not present (subset of YAML)
            raw = json.loads(text or "{}")
        merged = _deep_update(defaults, raw)
    else:
        merged = defaults

    # Construct typed config
    ui = UIConfig(**merged.get("ui", {}))
    mg_raw = merged.get("minigames", {})
    maze = MazeConfig(**mg_raw.get("maze", {}))
    term = TerminalPuzzleConfig(**mg_raw.get("terminal_puzzle", {}))
    mg = MinigamesConfig(maze=maze, terminal_puzzle=term)
    persistence = PersistenceConfig(**merged.get("persistence", {}))
    permissions = PermissionsConfig(**merged.get("permissions", {}))
    horror = HorrorConfig(**merged.get("horror", {}))

    cfg = Config(
        safe_mode=merged.get("safe_mode", True),
        real_desktop_integration=merged.get("real_desktop_integration", False),
        sandbox_root=merged.get("sandbox_root", "sandbox"),
        sandbox_desktop_name=merged.get("sandbox_desktop_name", "Desktop"),
        ui=ui,
        minigames=mg,
        persistence=persistence,
        permissions=permissions,
        horror=horror,
    )

    # Ensure directories exist (safe and idempotent)
    cfg.save_dir_path.mkdir(parents=True, exist_ok=True)
    cfg.sandbox_desktop_path.mkdir(parents=True, exist_ok=True)

    return cfg
