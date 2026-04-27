from __future__ import annotations

import os
import subprocess
import sys

try:
    import pyttsx3
except Exception:
    pyttsx3 = None


class Speaker:
    def __init__(self) -> None:
        self.backend = self._resolve_backend()
        self.engine = None
        if self.backend in ("auto", "pyttsx3"):
            self.engine = self._build_engine()

    def _resolve_backend(self) -> str:
        backend = os.getenv("JARVIS_TTS_BACKEND", "").strip().lower()
        if backend in {"windows", "pyttsx3", "auto"}:
            return backend
        return "windows" if sys.platform.startswith("win") else "auto"

    def _build_engine(self):
        if pyttsx3 is None:
            return None
        try:
            driver_name = "sapi5" if sys.platform.startswith("win") else None
            engine = pyttsx3.init(driverName=driver_name)
            self._configure_voice(engine)
            return engine
        except Exception:
            try:
                engine = pyttsx3.init()
                self._configure_voice(engine)
                return engine
            except Exception:
                return None

    def _configure_voice(self, engine) -> None:
        try:
            voices = engine.getProperty("voices")
        except Exception:
            return

        preferred = None
        preferred_keywords = ("david", "mark", "male", "guy")
        fallback_keywords = ("zira", "hazel")

        for voice in voices:
            info = f"{getattr(voice, 'name', '')} {getattr(voice, 'id', '')}".lower()
            if any(word in info for word in preferred_keywords):
                preferred = voice.id
                break

        if preferred is None:
            for voice in voices:
                info = f"{getattr(voice, 'name', '')} {getattr(voice, 'id', '')}".lower()
                if not any(word in info for word in fallback_keywords):
                    preferred = voice.id
                    break

        if preferred is None and voices:
            preferred = voices[0].id

        if preferred is not None:
            engine.setProperty("voice", preferred)
        engine.setProperty("rate", 155)
        engine.setProperty("volume", 1.0)

    def speak(self, message: str) -> None:
        if not message.strip():
            return

        if self.backend == "windows":
            if self._speak_with_windows_fallback(message):
                return
            self._ensure_engine()
            self._speak_with_engine(message)
            return

        if self.backend == "pyttsx3":
            self._ensure_engine()
            if self._speak_with_engine(message):
                return
            self._speak_with_windows_fallback(message)
            return

        # Auto mode: try engine first, then windows speech.
        self._ensure_engine()
        if self._speak_with_engine(message):
            return
        if self._speak_with_windows_fallback(message):
            return
        self._ensure_engine(force_rebuild=True)
        self._speak_with_engine(message)

    def _ensure_engine(self, force_rebuild: bool = False) -> None:
        if force_rebuild or self.engine is None:
            self.engine = self._build_engine()

    def _speak_with_engine(self, message: str) -> bool:
        if self.engine is None:
            return False
        try:
            self.engine.say(message)
            self.engine.runAndWait()
            return True
        except Exception:
            return False

    def _speak_with_windows_fallback(self, message: str) -> bool:
        if not sys.platform.startswith("win"):
            return False
        try:
            escaped = message.replace("'", "''")
            command = (
                "Add-Type -AssemblyName System.Speech; "
                "$speaker = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                "$preferred = $speaker.GetInstalledVoices() | "
                "Where-Object { $_.Enabled -and $_.VoiceInfo.Gender -eq 'Male' -and $_.VoiceInfo.Culture.Name -like 'en*' } | "
                "Select-Object -First 1; "
                "if (-not $preferred) { "
                "$preferred = $speaker.GetInstalledVoices() | "
                "Where-Object { $_.Enabled -and $_.VoiceInfo.Gender -eq 'Male' } | "
                "Select-Object -First 1 "
                "}; "
                "if ($preferred) { $speaker.SelectVoice($preferred.VoiceInfo.Name) }; "
                "$speaker.Volume = 100; "
                "$speaker.Rate = 0; "
                f"$speaker.Speak('{escaped}')"
            )
            completed = subprocess.run(
                ["powershell.exe", "-NoProfile", "-Command", command],
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            return completed.returncode == 0
        except Exception:
            return False
