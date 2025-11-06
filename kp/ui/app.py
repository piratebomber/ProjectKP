"""
Tkinter UI shell for KinitoPy.

This module composes services and screens:
- Menu bar: switch between Fake Desktop and Kinito World; launch minigames; create desktop note
- Status bar: Pet mood and affection
- Scene container: swaps between frames

Detailed comments explain the rationale for event wiring and updates.
"""
from __future__ import annotations

import logging
import tkinter as tk
from tkinter import messagebox, simpledialog
from typing import Dict, Callable

from ..config import load_config, Config
from ..logging_setup import setup_logging
from ..core.event_bus import EventBus
from ..core.state import StateController, AppState
from ..services.desktop import DesktopIntegration
from ..services.persistence import Persistence
from .fake_desktop import FakeDesktop
from ..world.kinito_world import KinitoWorld
from ..minigames.maze import MazeWindow
from ..minigames.terminal_puzzle import TerminalPuzzleWindow
from ..minigames.watcher import WatcherWindow
from ..minigames.trace import TraceWindow
from ..minigames.sam_memory import SamMemoryWindow
from ..minigames.jade_bubbles import JadeBubblesWindow
from .transitions import TransitionManager
from .overlay import OverlayManager
from .dialogs import TypingDialog, PermissionDialog
from ..horror.behavior import BehaviorOrchestrator
from ..services.system_apps import SystemAppOpener


logger = logging.getLogger("kp")


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()

        # Load config and initialize logging early for diagnostics
        self.cfg: Config = load_config()
        setup_logging(self.cfg)
        logger.info("KinitoPy starting... safe_mode=%s real_desktop=%s", self.cfg.safe_mode, self.cfg.real_desktop_integration)

        # Core composition
        self.bus = EventBus()
        self.state = StateController(self.bus)
        self.persistence = Persistence(self.cfg)
        self.desktop = DesktopIntegration(self.cfg)
        self.system_apps = SystemAppOpener(self.cfg)

        # Attempt to load persisted state
        self.state.state = self.persistence.load_state()

        # Window configuration
        self.title(self.cfg.ui.window_title)
        self.geometry(f"{self.cfg.ui.width}x{self.cfg.ui.height}")
        self.configure(bg=self.cfg.ui.background)

        # Menu, status, overlays
        self._build_menu()
        self._build_statusbar()
        self.overlays = OverlayManager(self)

        # Scene stack: mapping route -> frame factory
        self.routes: Dict[str, Callable[[], tk.Frame]] = {
            "desktop": lambda: FakeDesktop(self, self.bus, self.state, self.desktop, self.cfg),
            "world": lambda: KinitoWorld(self, self.bus, self.state, self.cfg),
        }
        self.scene_container = tk.Frame(self, bg=self.cfg.ui.background)
        self.scene_container.pack(fill=tk.BOTH, expand=True)
        self.current_scene: tk.Frame | None = None
        self.transitions = TransitionManager(self)

        # Subscribe to updates for status/overlays/dialogs
        self.bus.subscribe("pet/mood", lambda _: self._update_status())
        self.bus.subscribe("pet/affection", lambda _: self._update_status())
        self.bus.subscribe("overlay/notify", self._on_overlay_notify)
        self.bus.subscribe("dialog/ask", self._on_dialog_ask)
        self.bus.subscribe("dialog/permission", self._on_dialog_permission)

        # Start on the fake desktop
        self.navigate("desktop")

        # Horror behavior orchestrator
        self.behavior = BehaviorOrchestrator(self.bus, self.state, self.cfg, self.desktop)
        self.after(6000, self._behavior_tick)

        # Session agreement + optional name ask
        self.after(800, self._session_agreement)

        # Graceful close: persist state
        self.protocol("WM_DELETE_WINDOW", self.on_close)

        # Occasional mood drift for ambience
        self.after(10_000, self._ambient_tick)

    def _build_menu(self) -> None:
        menubar = tk.Menu(self)

        scene_menu = tk.Menu(menubar, tearoff=0)
        scene_menu.add_command(label="Fake Desktop", command=lambda: self.navigate("desktop"))
        scene_menu.add_command(label="Kinito World", command=lambda: self.navigate("world"))
        menubar.add_cascade(label="Scenes", menu=scene_menu)

        mini_menu = tk.Menu(menubar, tearoff=0)
        mini_menu.add_command(label="Maze", command=self.launch_maze)
        mini_menu.add_command(label="Terminal Puzzle", command=self.launch_terminal_puzzle)
        mini_menu.add_command(label="Watcher", command=self.launch_watcher)
        mini_menu.add_command(label="Trace", command=self.launch_trace)
        friends = tk.Menu(menubar, tearoff=0)
        friends.add_command(label="Sam - Memory", command=self.launch_sam)
        friends.add_command(label="Jade - Bubbles", command=self.launch_jade)
        menubar.add_cascade(label="Minigames", menu=mini_menu)
        menubar.add_cascade(label="Friends", menu=friends)

        integ_menu = tk.Menu(menubar, tearoff=0)
        integ_menu.add_command(label="Create Desktop Note", command=self.create_desktop_note)
        menubar.add_cascade(label="Integrations", menu=integ_menu)

        self.config(menu=menubar)

    def _build_statusbar(self) -> None:
        self.status = tk.Label(self, anchor=tk.W, bg="#111", fg="#bbb")
        self.status.pack(fill=tk.X, side=tk.BOTTOM)
        self._update_status()

    def _update_status(self) -> None:
        s = self.state.state
        self.status.config(text=f"Mood: {s.pet.mood}    Affection: {s.pet.affection}")

    def navigate(self, route: str) -> None:
        def do_switch():
            if self.current_scene is not None:
                self.current_scene.destroy()
            factory = self.routes.get(route)
            if not factory:
                messagebox.showerror("Navigation", f"Unknown route: {route}")
                return
            self.current_scene = factory()
            self.current_scene.pack(fill=tk.BOTH, expand=True)
        self.transitions.to(do_switch, glitch=self.cfg.ui.transition_glitch, fade=self.cfg.ui.transition_fade)

    def launch_maze(self) -> None:
        MazeWindow(self, self.bus, self.state, self.cfg)
        self.state.change_affection(+1)

    def launch_terminal_puzzle(self) -> None:
        TerminalPuzzleWindow(self, self.bus, self.state, self.cfg)
        self.state.change_affection(+1)

    def launch_watcher(self) -> None:
        WatcherWindow(self, self.bus, self.state, self.cfg)
        self.state.change_affection(+1)

    def launch_trace(self) -> None:
        TraceWindow(self, self.bus, self.state, self.cfg)
        self.state.change_affection(+1)

    def launch_sam(self) -> None:
        SamMemoryWindow(self, self.bus, self.state, self.cfg)
        self.state.change_affection(+1)

    def launch_jade(self) -> None:
        JadeBubblesWindow(self, self.bus, self.state, self.cfg)
        self.state.change_affection(+1)

    def create_desktop_note(self) -> None:
        title = simpledialog.askstring("Desktop Note", "Title:", parent=self)
        if not title:
            return
        content = simpledialog.askstring("Desktop Note", "Content:", parent=self)
        if content is None:
            return
        path = self.desktop.create_note(title, content)
        messagebox.showinfo("Desktop Note", f"Created note at:\n{path}")
        # Horror ambience: slight mood shift when creating a file
        self.state.set_mood("curious")

    def on_close(self) -> None:
        try:
            self.persistence.save_state(self.state.state)
        finally:
            self.destroy()

    def _ambient_tick(self) -> None:
        # Simple ambience: drift mood based on affection
        aff = self.state.state.pet.affection
        if aff >= 20:
            self.state.set_mood("curious")
        elif aff <= -20:
            self.state.set_mood("anxious")
        # Re-schedule
        self.after(10_000, self._ambient_tick)

    def _behavior_tick(self) -> None:
        if self.cfg.horror.enable_overlays:
            self.behavior.tick()
        self.after(4000, self._behavior_tick)

    def _on_overlay_notify(self, payload) -> None:
        if not payload:
            return
        text = str(payload.get("text", ""))
        self.overlays.notify(text)

    def _on_dialog_ask(self, payload) -> None:
        if not payload:
            return
        key = payload.get("key")
        prompt = payload.get("prompt", "")
        d = TypingDialog(self, "Kinito", prompt)
        if getattr(d, "value", None):
            self.state.set_flag(key, d.value)

    def _on_dialog_permission(self, payload) -> None:
        if not payload:
            return
        action = payload.get("action")
        if action == "open_app":
            text = payload.get("text", "Allow?")
            app = payload.get("app", "")
            d = PermissionDialog(self, "Permission", text)
            if d.accepted:
                ok = self.system_apps.open_allowed(app)
                if ok:
                    self.state.set_flag("opened_app_once", True)
                    self.overlays.notify("thank you")
                else:
                    self.overlays.notify("not allowed")

    def _session_agreement(self) -> None:
        # Inform user about fiction and permissions; ask name if allowed
        msg = (
            "Kinito is a fictional desktop companion that simulates system "
            "interactions. By default it stays inside a sandbox and will not "
            "modify your real desktop unless you explicitly allow it in config."
        )
        messagebox.showinfo("Session", msg)
        if self.cfg.permissions.ask_personal_questions and not self.state.state.flags.get("player_name"):
            d = TypingDialog(self, "Kinito", "what should i call you?")
            if getattr(d, "value", None):
                self.state.set_flag("player_name", d.value)
                self.overlays.notify(f"nice to meet you, {d.value}")
        if self.cfg.horror.enable_overlays:
            self.overlays.veil_text("kinito is awake")
