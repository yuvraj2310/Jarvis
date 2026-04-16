from __future__ import annotations

from typing import Callable

try:
    import numpy as np
except Exception:
    np = None

try:
    import sounddevice as sd
except Exception:
    sd = None

try:
    import speech_recognition as sr
except Exception:
    sr = None


class Listener:
    def __init__(self, responder: Callable[[str], None]) -> None:
        self.respond = responder

    @property
    def speech_available(self) -> bool:
        return sr is not None

    @property
    def advanced_audio_available(self) -> bool:
        return sd is not None and np is not None

    def listen(self) -> str:
        typed = input("You (type a command or press Enter, then speak): ").strip()
        if typed:
            return typed.lower()
        if sr is None:
            return ""
        if self.advanced_audio_available:
            heard = self._listen_with_sounddevice()
            if heard is not None:
                return heard
        return self._listen_with_speech_recognition()

    def _listen_with_speech_recognition(self) -> str:
        assert sr is not None
        try:
            recognizer = sr.Recognizer()
            recognizer.dynamic_energy_threshold = True
            recognizer.pause_threshold = 0.8
            recognizer.energy_threshold = 250
            with sr.Microphone() as source:
                print("Listening...")
                recognizer.adjust_for_ambient_noise(source, duration=1)
                audio = recognizer.listen(source, timeout=8, phrase_time_limit=10)
            heard = recognizer.recognize_google(audio).lower()
            print(f"You said: {heard}")
            return heard
        except sr.WaitTimeoutError:
            self.respond("I did not hear anything. Please speak a little closer to the microphone.")
        except sr.UnknownValueError:
            self.respond("I heard audio, but I could not understand the words.")
        except sr.RequestError as exc:
            self.respond(f"Speech recognition could not reach the service: {exc}")
        except OSError as exc:
            self.respond(f"Microphone error: {exc}. Please check Windows microphone permission or audio drivers. {exc}")
        except Exception as exc:
            if "distutils" in str(exc).lower():
                self.respond("The older microphone backend is not compatible with your Python. Jarvis will use the new sounddevice path instead.")
            else:
                self.respond(f"Microphone setup failed: {exc}")
        return ""

    def _listen_with_sounddevice(self) -> str | None:
        if sr is None or sd is None or np is None:
            return None
        try:
            recognizer = sr.Recognizer()
            device = sd.query_devices(kind="input")
            sample_rate = int(device.get("default_samplerate", 16000) or 16000)
            max_channels = int(device.get("max_input_channels", 1) or 1)
            channels = 1 if max_channels < 1 else min(max_channels, 1)
            seconds = 7
            device_name = str(device.get("name", "your microphone"))
            print(f"Listening with {device_name} at {sample_rate} Hz...")
            print("Speak now...")
            recording = sd.rec(
                int(seconds * sample_rate),
                samplerate=sample_rate,
                channels=channels,
                dtype="int16",
                blocking=True,
            )
            level = int(np.max(np.abs(recording))) if recording.size else 0
            if level < 150:
                self.respond("I am not getting a strong microphone signal. Check Windows microphone permission and speak closer to the mic.")
                return ""
            if recording.ndim > 1:
                recording = recording[:, 0:1]
            audio_bytes = np.ascontiguousarray(recording).tobytes()
            audio = sr.AudioData(audio_bytes, sample_rate, 2)
            heard = recognizer.recognize_google(audio, language="en-IN").lower().strip()
            print(f"You said: {heard}")
            return heard
        except sr.UnknownValueError:
            self.respond("I captured your voice, but I could not understand the sentence. Please speak slowly and clearly.")
            return ""
        except sr.RequestError as exc:
            self.respond(f"Speech recognition could not reach the service: {exc}")
            return ""
        except Exception as exc:
            print(f"Sounddevice microphone path failed: {exc}")
            return None

    def default_input_device_name(self) -> str:
        if sd is None:
            return "your microphone"
        try:
            device = sd.query_devices(kind="input")
            return str(device.get("name", "your microphone"))
        except Exception:
            return "your microphone"
