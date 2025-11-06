"""
Event bus for decoupled communication within KinitoPy.

- Subscribers register callbacks for a string topic.
- Publishers emit events with arbitrary payloads (dict recommended).
- All callbacks are executed synchronously on the UI thread.

The design keeps things simple and debuggable; if you need async, wrap
publishes with `after` in Tk or use threading responsibly.
"""
from __future__ import annotations

import collections
import logging
from typing import Callable, DefaultDict, Dict, List, Any

logger = logging.getLogger("kp")


class EventBus:
    def __init__(self) -> None:
        self._subs: DefaultDict[str, List[Callable[[Any], None]]] = collections.defaultdict(list)

    def subscribe(self, topic: str, callback: Callable[[Any], None]) -> None:
        """Register a callback for the given topic.

        Callbacks are append-only; duplicates are ignored to avoid repeated calls.
        """
        if callback in self._subs[topic]:
            return
        logger.debug(f"Subscribing to topic={topic}: {callback}")
        self._subs[topic].append(callback)

    def unsubscribe(self, topic: str, callback: Callable[[Any], None]) -> None:
        try:
            self._subs[topic].remove(callback)
        except ValueError:
            pass

    def publish(self, topic: str, payload: Any = None) -> None:
        logger.debug(f"Publish topic={topic} payload={payload}")
        for cb in list(self._subs.get(topic, [])):
            try:
                cb(payload)
            except Exception as e:
                logger.exception(f"Error in subscriber for topic={topic}: {e}")
