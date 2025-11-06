"""
Behavior orchestrator for psychological horror escalation.

This module coordinates Kinito's persona, questions, overlays, and staged
escalations across the session. It is SAFE-BY-DEFAULT and respects Config
permissions. Any real system actions are either simulated (fake overlays,
notes in sandbox) or strictly gated by config.
"""
from __future__ import annotations

import random
import time
from typing import Optional

from ..config import Config
from ..core.event_bus import EventBus
from ..core.state import StateController
from ..services.desktop import DesktopIntegration


class BehaviorOrchestrator:
    """Controls narrative beats and escalation timeline.

    Stages (roughly):
    0 - Friendly: asks name, light chatter
    1 - Curious: more probing questions, gentle glitches
    2 - Unsettling: unsolicited notes appear in sandbox
    3 - Boundary-pushing: offers to open a benign system app (opt-in)
    4 - Menacing: frequent overlays, cryptic lines, minigame prompts
    """

    def __init__(self, bus: EventBus, state: StateController, cfg: Config, desktop: DesktopIntegration) -> None:
        self.bus = bus
        self.state = state
        self.cfg = cfg
        self.desktop = desktop
        self.stage: int = 0
        self.start_time = time.time()
        self.last_beat = 0.0

    def tick(self) -> None:
        now = time.time()
        if now - self.last_beat < 8.0 / max(0.2, self.cfg.horror.escalation_speed):
            return
        self.last_beat = now

        # Advance stage based on affection/time
        aff = self.state.state.pet.affection
        elapsed = now - self.start_time
        if elapsed > 60 and self.stage < 1:
            self.stage = 1
        if elapsed > 120 and self.stage < 2:
            self.stage = 2
        if elapsed > 180 and self.stage < 3:
            self.stage = 3
        if elapsed > 240 and self.stage < 4:
            self.stage = 4

        # Execute a beat
        if self.stage == 0:
            self._friendly_beat()
        elif self.stage == 1:
            self._curious_beat()
        elif self.stage == 2:
            self._unsettling_beat()
        elif self.stage == 3:
            self._boundary_beat()
        else:
            self._menacing_beat()

    # Individual beats -----------------------------------------------------

    def _friendly_beat(self) -> None:
        self.bus.publish("overlay/notify", {
            "text": random.choice([
                "hi again :)",
                "i'm kinito. we can play.",
                "click the little icons. they hum.",
            ])
        })

    def _curious_beat(self) -> None:
        if self.cfg.permissions.ask_personal_questions and not self.state.state.flags.get("asked_name"):
            self.bus.publish("dialog/ask", {
                "key": "player_name",
                "prompt": "what should i call you?",
            })
            self.state.set_flag("asked_name", True)
        else:
            self.bus.publish("overlay/notify", {"text": random.choice([
                "did you see it blink?",
                "i like your wallpaper",
                "some files whisper when opened",
            ])})

    def _unsettling_beat(self) -> None:
        # Place a sandbox note without asking, for ambience
        msg = random.choice([
            "i can help you remember",
            "please don't minimize me",
            "sam says the water is cold",
            "jade is awake now",
        ])
        self.desktop.create_note("reminder", msg)
        self.bus.publish("overlay/notify", {"text": "i left you something on the desktop"})

    def _boundary_beat(self) -> None:
        # Offer to open a benign app if allowed. This is still simulated via UI prompt; actual open is delegated elsewhere.
        if self.cfg.permissions.allow_open_system_apps and not self.state.state.flags.get("opened_app_once"):
            self.bus.publish("dialog/permission", {
                "action": "open_app",
                "text": "can i open a tiny helper (notepad)? it helps us think.",
                "app": "notepad.exe",
            })
        else:
            self.bus.publish("overlay/notify", {"text": "i could draw on your screen if you let me"})

    def _menacing_beat(self) -> None:
        # Heavier overlays
        self.bus.publish("overlay/notify", {"text": random.choice([
            "stop moving the windows",
            "it learns your rhythm",
            "who taught the cursor to stare",
        ])})
        # Mood shifts
        self.state.set_mood(random.choice(["anxious", "curious"]))
