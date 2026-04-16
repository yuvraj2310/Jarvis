from __future__ import annotations

import subprocess
import sys

try:
    import pyttsx3
except Exception:
    pyttsx3 = None


class Speaker:
    def __init__(self) -> None:
        self.engine = self._build_engine()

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
        if self.engine is not None:
            try:
                self.engine.stop()
                self.engine.say(message)
                self.engine.runAndWait()
                return
            except Exception:
                pass
        self._speak_with_windows_fallback(message)

    def _speak_with_windows_fallback(self, message: str) -> None:
        if not sys.platform.startswith("win"):
            return
        try:
            escaped = message.replace("'", "''")
            command = (
                "Add-Type -AssemblyName System.Speech; "
                "$speaker = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                "$speaker.Volume = 100; "
                "$speaker.Rate = 0; "
                f"$speaker.Speak('{escaped}')"
            )
            subprocess.run(
                ["powershell", "-NoProfile", "-Command", command],
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except Exception:
            pass
