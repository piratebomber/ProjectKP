"""
Overlay UI for psychological effects and notifications.

- Notification toasts inside the main window (bottom-right).
- Full-screen veil effect with typed text (optional usage).
"""
from __future__ import annotations

import tkinter as tk
from typing import Optional


class OverlayManager:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.layer = tk.Canvas(root, highlightthickness=0, bg="", bd=0)
        self.layer.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.layer.lower()  # keep behind content until needed
        self.toasts: list[int] = []

    # Toasts ---------------------------------------------------------------

    def notify(self, text: str, duration_ms: int = 3000) -> None:
        w = self.root.winfo_width() or 1000
        h = self.root.winfo_height() or 700
        x = w - 320
        y = h - 100 - len(self.toasts) * 70
        box = self.layer.create_rectangle(x, y, x + 300, y + 60, fill="#111518", outline="#263241")
        msg = self.layer.create_text(x + 10, y + 10, anchor=tk.NW, fill="#c7d0da", width=280, text=text)
        self.layer.lift()
        self.toasts.append(box)

        def expire(item=box, text_item=msg):
            # fade-out simulation by quick hide
            self.layer.delete(item)
            self.layer.delete(text_item)
            try:
                self.toasts.remove(item)
            except ValueError:
                pass
            if not self.toasts:
                self.layer.lower()
        self.root.after(max(800, duration_ms), expire)

    # Veil -----------------------------------------------------------------

    def veil_text(self, text: str, duration_ms: int = 1500) -> None:
        w = self.root.winfo_width() or 1000
        h = self.root.winfo_height() or 700
        self.layer.delete("all")
        # Semi-transparent dark veil approximation
        rect = self.layer.create_rectangle(0, 0, w, h, fill="#000000", outline="")
        msg = self.layer.create_text(w // 2, h // 2, text=text, fill="#7aa2ff", font=("Consolas", 16))
        self.layer.lift()

        def clear():
            self.layer.delete("all")
            self.layer.lower()
        self.root.after(duration_ms, clear)
