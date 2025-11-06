"""
Centralized game/application state.

This module defines the in-memory state for the pet, progression, and flags.
State is persisted via the persistence service; this object only models
state shape and exposes mutation helpers with event publications.
"""
from __future__ import annotations

import dataclasses as dc
import time
from typing import Dict, Any

from .event_bus import EventBus


@dc.dataclass
class Pet:
    name: str = "Kinito"
    mood: str = "neutral"  # neutral, curious, anxious, hostile
    affection: int = 0  # -100..+100


@dc.dataclass
class AppState:
    pet: Pet = dc.field(default_factory=Pet)
    flags: Dict[str, Any] = dc.field(default_factory=dict)
    last_update: float = dc.field(default_factory=time.time)


class StateController:
    """Owns the AppState and publishes events on mutation.

    Events:
    - state/updated: payload is the new AppState
    - pet/mood: payload is the new mood string
    - pet/affection: payload is the new affection int
    """

    def __init__(self, bus: EventBus) -> None:
        self.bus = bus
        self.state = AppState()

    def set_mood(self, mood: str) -> None:
        self.state.pet.mood = mood
        self._touch()
        self.bus.publish("pet/mood", mood)
        self.bus.publish("state/updated", self.state)

    def change_affection(self, delta: int) -> None:
        aff = max(-100, min(100, self.state.pet.affection + delta))
        self.state.pet.affection = aff
        self._touch()
        self.bus.publish("pet/affection", aff)
        self.bus.publish("state/updated", self.state)

    def set_flag(self, key: str, value: Any) -> None:
        self.state.flags[key] = value
        self._touch()
        self.bus.publish("state/updated", self.state)

    def _touch(self) -> None:
        self.state.last_update = time.time()
