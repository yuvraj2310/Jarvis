from __future__ import annotations

import subprocess
from dataclasses import dataclass


@dataclass(frozen=True)
class AppDefinition:
    launch: str
    process_names: tuple[str, ...]
    display_name: str
    shell: bool = False


class DesktopController:
    def __init__(self) -> None:
        self.apps: dict[str, AppDefinition] = {
            "chrome": AppDefinition("chrome.exe", ("chrome.exe",), "Google Chrome"),
            "google chrome": AppDefinition("chrome.exe", ("chrome.exe",), "Google Chrome"),
            "edge": AppDefinition("msedge.exe", ("msedge.exe",), "Microsoft Edge"),
            "microsoft edge": AppDefinition("msedge.exe", ("msedge.exe",), "Microsoft Edge"),
            "firefox": AppDefinition("firefox.exe", ("firefox.exe",), "Mozilla Firefox"),
            "brave": AppDefinition("brave.exe", ("brave.exe",), "Brave"),
            "vscode": AppDefinition("code.exe", ("Code.exe", "code.exe"), "Visual Studio Code"),
            "visual studio code": AppDefinition("code.exe", ("Code.exe", "code.exe"), "Visual Studio Code"),
            "spotify": AppDefinition("spotify.exe", ("Spotify.exe", "spotify.exe"), "Spotify"),
            "notepad": AppDefinition("notepad.exe", ("notepad.exe",), "Notepad"),
            "calculator": AppDefinition("calc.exe", ("CalculatorApp.exe", "calc.exe"), "Calculator"),
            "paint": AppDefinition("mspaint.exe", ("mspaint.exe",), "Paint"),
            "file explorer": AppDefinition("explorer.exe", ("explorer.exe",), "File Explorer"),
            "explorer": AppDefinition("explorer.exe", ("explorer.exe",), "File Explorer"),
            "powershell": AppDefinition("powershell.exe", ("powershell.exe",), "PowerShell"),
            "command prompt": AppDefinition("cmd.exe", ("cmd.exe",), "Command Prompt"),
            "cmd": AppDefinition("cmd.exe", ("cmd.exe",), "Command Prompt"),
            "camera": AppDefinition("start microsoft.windows.camera:", ("WindowsCamera.exe",), "Camera", shell=True),
        }

    def open_app(self, name: str) -> str:
        app = self._lookup(name)
        if not app:
            try:
                subprocess.Popen(f'start "" "{name}"', shell=True)
                return f"Trying to open {name}."
            except Exception as exc:
                return f"I do not know how to open {name} yet: {exc}"
        try:
            subprocess.Popen(app.launch, shell=app.shell)
            return f"Opening {app.display_name}."
        except Exception as exc:
            try:
                subprocess.Popen(f'start "" "{name}"', shell=True)
                return f"Trying to open {app.display_name}."
            except Exception:
                return f"I could not open {app.display_name}: {exc}"

    def close_app(self, name: str) -> str:
        app = self._lookup(name)
        if not app:
            guessed_processes = [name if name.lower().endswith(".exe") else f"{name}.exe"]
            app = AppDefinition(name, tuple(guessed_processes), name)
        closed_any = False
        errors: list[str] = []
        for process_name in app.process_names:
            try:
                completed = subprocess.run(
                    ["taskkill", "/IM", process_name, "/F"],
                    check=False,
                    capture_output=True,
                    text=True,
                )
            except Exception as exc:
                errors.append(str(exc))
                continue
            if completed.returncode == 0:
                closed_any = True
            elif "not found" not in completed.stderr.lower():
                errors.append(completed.stderr.strip() or completed.stdout.strip())
        if closed_any:
            return f"Closed {app.display_name}."
        if errors:
            return f"I could not close {app.display_name}: {errors[0]}"
        return f"{app.display_name} does not appear to be running."

    def known_apps(self) -> list[str]:
        names = sorted({app.display_name for app in self.apps.values()})
        return names

    def _lookup(self, name: str) -> AppDefinition | None:
        return self.apps.get(name.strip().lower())
