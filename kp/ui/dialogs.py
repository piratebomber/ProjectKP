"""
Custom dialogs for questions and permissions with typing effect.
"""
from __future__ import annotations

import itertools
import tkinter as tk
from tkinter import simpledialog, messagebox
from typing import Optional


class TypingDialog(simpledialog.Dialog):
    def __init__(self, parent, title: str, prompt: str, *, initial: str = ""):
        self.prompt = prompt
        self.initial = initial
        self.value: Optional[str] = None
        super().__init__(parent, title)

    def body(self, master):
        self.lbl = tk.Label(master, text="", anchor=tk.W)
        self.lbl.pack(fill=tk.X)
        self.entry = tk.Entry(master)
        self.entry.pack(fill=tk.X)
        self._type_text(self.prompt)
        return self.entry

    def _type_text(self, text: str, i: int = 0):
        if i <= len(text):
            self.lbl.config(text=text[:i])
            self.after(15, lambda: self._type_text(text, i + 1))

    def apply(self):
        self.value = self.entry.get().strip() or None


class PermissionDialog(simpledialog.Dialog):
    def __init__(self, parent, title: str, text: str):
        self.text = text
        self.accepted = False
        super().__init__(parent, title)

    def body(self, master):
        tk.Label(master, text=self.text, wraplength=360).pack()
        return None

    def buttonbox(self):
        box = tk.Frame(self)
        tk.Button(box, text="Allow", width=10, command=self._allow).pack(side=tk.LEFT, padx=5, pady=5)
        tk.Button(box, text="Deny", width=10, command=self._deny).pack(side=tk.LEFT, padx=5, pady=5)
        box.pack()

    def _allow(self):
        self.accepted = True
        self.ok()

    def _deny(self):
        self.accepted = False
        self.ok()
