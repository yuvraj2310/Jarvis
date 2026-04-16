from __future__ import annotations

import datetime as dt
from pathlib import Path


class TextStore:
    def __init__(self, path: Path) -> None:
        self.path = path

    def append(self, text: str) -> None:
        timestamp = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self.path.open("a", encoding="utf-8") as file:
            file.write(f"[{timestamp}] {text}\n")

    def read(self) -> str:
        if not self.path.exists():
            return ""
        return self.path.read_text(encoding="utf-8").strip()

    def clear(self) -> None:
        self.path.write_text("", encoding="utf-8")

    def has_content(self) -> bool:
        return bool(self.read())
