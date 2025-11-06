"""
Fake desktop emulator.

This frame simulates a desktop surface backed by a sandbox directory.
- Icons correspond to files in the sandbox Desktop folder.
- Double-click an icon to open a simple viewer or trigger a minigame.
- Right-click context menu to create a new note (stored in sandbox via DesktopIntegration).

The implementation intentionally keeps icons simplistic and uses only stdlib.
"""
from __future__ import annotations

import os
import pathlib
import random
import tkinter as tk
from tkinter import messagebox
from typing import List

from ..config import Config
from ..core.event_bus import EventBus
from ..core.state import StateController
from ..services.desktop import DesktopIntegration
from ..services.wallpaper import get_system_wallpaper_path, load_scaled_wallpaper
from PIL import ImageTk  # ensure Pillow imported for type refs
from ..assets.generator import make_app_icon, make_doc_icon


class FakeDesktop(tk.Frame):
    def __init__(self, master: tk.Misc, bus: EventBus, state: StateController, desktop: DesktopIntegration, cfg: Config) -> None:
        super().__init__(master, bg="#0d0f12")
        self.bus = bus
        self.state = state
        self.desktop = desktop
        self.cfg = cfg

        self.canvas = tk.Canvas(self, bg="#0d0f12", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Configure>", lambda e: self._render())
        self.canvas.bind("<Button-3>", self._context_menu)
        self.canvas.bind("<Motion>", self._on_motion)

        # Wallpaper state
        self._wallpaper_path = None
        self._wallpaper_img: ImageTk.PhotoImage | None = None
        self._wallpaper_item = None
        if self.cfg.ui.wallpaper_mode == "system":
            self._wallpaper_path = get_system_wallpaper_path()

        # Seed default fake apps if missing
        self._seed_fake_apps()

        # Procedural icons
        self._icon_app = make_app_icon(64)
        self._icon_doc = make_doc_icon(64)
        self._img_refs: list[ImageTk.PhotoImage] = [self._icon_app, self._icon_doc]

        self.icons: List[pathlib.Path] = []
        self._load_icons()
        self._render()

    def _desktop_dir(self) -> pathlib.Path:
        return self.cfg.sandbox_desktop_path

    def _load_icons(self) -> None:
        d = self._desktop_dir()
        d.mkdir(parents=True, exist_ok=True)
        self.icons = sorted([p for p in d.iterdir() if p.is_file()])

    def _render(self) -> None:
        self.canvas.delete("all")
        w = self.canvas.winfo_width() or 800
        h = self.canvas.winfo_height() or 600

        # Draw wallpaper if available
        if self._wallpaper_path is not None:
            img = load_scaled_wallpaper(self._wallpaper_path, (w, h))
            if img is not None:
                self._wallpaper_img = img
                # Place centered, will be offset by parallax on motion
                self._wallpaper_item = self.canvas.create_image(w // 2, h // 2, image=self._wallpaper_img)
        else:
            self.canvas.configure(bg="#0d0f12")

        cols = max(1, w // 140)
        x_margin, y_margin = 24, 30
        cell_w, cell_h = 140, 90

        for idx, path in enumerate(self.icons):
            row, col = divmod(idx, cols)
            x = x_margin + col * cell_w
            y = y_margin + row * cell_h
            self._draw_icon(x, y, path)

    def _draw_icon(self, x: int, y: int, path: pathlib.Path) -> None:
        name = path.name
        img = self._icon_app if path.suffix.lower() == ".kapp" else self._icon_doc
        icon_id = self.canvas.create_image(x, y, anchor=tk.NW, image=img)
        text_id = self.canvas.create_text(x + 2, y + 66, anchor=tk.NW, text=name, fill="#c7d0da", font=("Segoe UI", 9))
        self.canvas.tag_bind(icon_id, "<Double-Button-1>", lambda e, p=path: self._open_item(p))
        self.canvas.tag_bind(text_id, "<Double-Button-1>", lambda e, p=path: self._open_item(p))

    def _open_item(self, path: pathlib.Path) -> None:
        # Fake app dispatch by extension
        if path.suffix.lower() == ".kapp":
            name = path.stem.lower()
            if name == "notes":
                from .fake_apps import NotesApp
                NotesApp(self)
            elif name == "clock":
                from .fake_apps import ClockApp
                ClockApp(self)
            elif name == "browser":
                from .fake_apps import BrowserApp
                BrowserApp(self)
            else:
                messagebox.showinfo("App", f"Unknown app: {path.stem}")
            self.state.set_mood("curious")
            return
        try:
            text = path.read_text(encoding="utf-8")
        except Exception as e:
            messagebox.showerror("Open", f"Failed to open: {path}\n{e}\n")
            return
        top = tk.Toplevel(self)
        top.title(path.name)
        txt = tk.Text(top, wrap="word", bg="#0d0f12", fg="#c7d0da")
        txt.insert("1.0", text)
        txt.config(state=tk.DISABLED)
        txt.pack(fill=tk.BOTH, expand=True)
        # Mood influence: reading artifacts calms or agitates randomly
        self.state.change_affection(random.choice([-1, +1]))

    def _context_menu(self, event) -> None:
        menu = tk.Menu(self, tearoff=0)
        menu.add_command(label="New Note", command=self._new_note)
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()

    def _new_note(self) -> None:
        # Create a simple random note in the sandbox for flavor
        title = "observation"
        content = random.choice([
            "it moves when you don't look",
            "do you like mazes?",
            "the world blinks when you blink",
            "press the buttons to hear the walls",
            "the clock hands point the wrong way",
        ])
        path = self.desktop.create_note(title, content)
        self._load_icons()
        self._render()
        self.state.set_mood("curious")

    def _on_motion(self, event) -> None:
        # Parallax wallpaper offset
        if self._wallpaper_item is None or self._wallpaper_img is None:
            return
        w = self.canvas.winfo_width() or 1
        h = self.canvas.winfo_height() or 1
        dx = (event.x - w / 2) * self.cfg.ui.wallpaper_parallax
        dy = (event.y - h / 2) * self.cfg.ui.wallpaper_parallax
        self.canvas.coords(self._wallpaper_item, w / 2 - dx, h / 2 - dy)

    def _seed_fake_apps(self) -> None:
        d = self._desktop_dir()
        d.mkdir(parents=True, exist_ok=True)
        for app in ("Notes.kapp", "Clock.kapp", "Browser.kapp"):
            p = d / app
            if not p.exists():
                p.write_text("KinitoPy fake app shortcut", encoding="utf-8")
