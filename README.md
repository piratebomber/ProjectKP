# KinitoPy (Project KP)

KinitoPy is an advanced, safe-by-default homage to "desktop pet horror" experiences. It ships with:
- A fake desktop sandbox emulator (no real files touched by default)
- Toggleable real desktop integration (opt-in)
- Two horror-flavored minigames (Maze, Terminal Puzzle)
- A simple "Kinito World" canvas scene with glitch effects
- An event bus, centralized state, persistence, and configurable behavior

This project is intentionally designed with strong boundaries so it is entertaining while respecting your system.

## Quick start

1) Create and activate a virtual environment

   - PowerShell (Windows):
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```

2) Install dependencies

   ```powershell
   pip install -r requirements.txt
   ```

   Note: Tkinter is part of the standard library on most Python installations on Windows/macOS. If missing, install a Python distribution that includes Tkinter.

3) Run the app

   ```powershell
   python -m kp
   ```

## Configuration

All runtime configuration lives in `kinito_config.yaml` at the project root. Important keys:

- `safe_mode`: true by default; restricts any operations to sandbox paths.
- `real_desktop_integration`: false by default; if set true, allows creating benign text files on your actual Desktop when triggered via the UI.
- `sandbox_root`: where KinitoPy stores fake desktop files and app data when in safe mode.

Changing config at runtime requires restarting the app.

## Architecture overview

- `kp/config.py`: Typed configuration loader with sensible defaults
- `kp/logging_setup.py`: Logging factory with rotating file handler under app data directory
- `kp/core/event_bus.py`: Local pub/sub event bus for decoupled modules
- `kp/core/state.py`: Central state container (pet stats, flags, progression)
- `kp/services/desktop.py`: Abstracts real vs sandbox desktop file operations with guardrails
- `kp/services/persistence.py`: JSON persistence for state, first-run flags, etc.
- `kp/ui/app.py`: Tk root window, menu, scene orchestration, and service wiring
- `kp/ui/fake_desktop.py`: Fake desktop emulator (icons, double-click open)
- `kp/world/kinito_world.py`: Canvas scene with glitch/jumpscare-like effects
- `kp/minigames/maze.py`: Maze minigame (Canvas maze generation and escape)
- `kp/minigames/terminal_puzzle.py`: Terminal-style typing puzzle

## Safety model

- By default, the application will NEVER write outside of the sandbox directory under `sandbox/`.
- When `real_desktop_integration` is enabled, the app can create innocuous `.txt` artifacts on your Desktop. This is opt-in and can be used for immersion. The app will never delete or modify existing files.

## Uninstall / Clean up

- Delete the project folder.
- Remove the `.venv` directory if you created one.
- Remove the sandbox directory `sandbox/` if present.

## Notes

This is a learning/entertainment project and is not affiliated with any original properties. Use responsibly and respect your system.
