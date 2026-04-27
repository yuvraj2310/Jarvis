from __future__ import annotations

import datetime as dt
import json
from pathlib import Path
from typing import Any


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


class JsonStore:
    def __init__(self, path: Path) -> None:
        self.path = path

    def read(self) -> dict[str, Any]:
        if not self.path.exists():
            return {}
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except Exception:
            return {}

    def write(self, data: dict[str, Any]) -> None:
        self.path.write_text(json.dumps(data, indent=2, sort_keys=True), encoding="utf-8")
