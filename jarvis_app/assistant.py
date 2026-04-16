from __future__ import annotations

import datetime as dt
import platform
import random
import re
import socket
import subprocess
import urllib.parse
import webbrowser
from pathlib import Path
from typing import Callable

from command_catalog import TRIGGER_TO_ACTION, help_text, supported_phrase_count
from .compat import ensure_distutils_compat
from .listener import Listener
from .speech import Speaker
from .storage import TextStore
from .youtube import YouTubeController

ensure_distutils_compat()

try:
    import pyjokes
except Exception:
    pyjokes = None

try:
    import wikipedia
except Exception:
    wikipedia = None

try:
    import ctypes
except Exception:
    ctypes = None


class JarvisAssistant:
    def __init__(self, name: str = "Jarvis") -> None:
        self.name = name
        self.base_dir = Path(__file__).resolve().parent.parent
        self.notes = TextStore(self.base_dir / "jarvis_notes.txt")
        self.todos = TextStore(self.base_dir / "jarvis_todos.txt")
        self.reminders = TextStore(self.base_dir / "jarvis_reminders.txt")
        self.speaker = Speaker()
        self.listener = Listener(self.respond)
        self.youtube = YouTubeController()
        self.running = True
        self.handlers: dict[str, Callable[[str], str]] = {
            "greet": self._greet,
            "exit": self._exit,
            "help": self._help,
            "time": self._time,
            "date": self._date,
            "day": self._day,
            "open_google": lambda _: self._open_url("https://www.google.com", "Opening Google."),
            "open_youtube": lambda _: self._open_url("https://www.youtube.com", "Opening YouTube."),
            "open_gmail": lambda _: self._open_url("https://mail.google.com", "Opening Gmail."),
            "open_github": lambda _: self._open_url("https://github.com", "Opening GitHub."),
            "open_stackoverflow": lambda _: self._open_url("https://stackoverflow.com", "Opening Stack Overflow."),
            "open_linkedin": lambda _: self._open_url("https://www.linkedin.com", "Opening LinkedIn."),
            "open_twitter": lambda _: self._open_url("https://x.com", "Opening X."),
            "open_instagram": lambda _: self._open_url("https://www.instagram.com", "Opening Instagram."),
            "open_facebook": lambda _: self._open_url("https://www.facebook.com", "Opening Facebook."),
            "open_reddit": lambda _: self._open_url("https://www.reddit.com", "Opening Reddit."),
            "open_whatsapp_web": lambda _: self._open_url("https://web.whatsapp.com", "Opening WhatsApp Web."),
            "open_chatgpt": lambda _: self._open_url("https://chatgpt.com", "Opening ChatGPT."),
            "open_calendar": lambda _: self._open_url("https://calendar.google.com", "Opening Calendar."),
            "open_maps": lambda _: self._open_url("https://maps.google.com", "Opening Maps."),
            "open_news": lambda _: self._open_url("https://news.google.com", "Opening Google News."),
            "open_weather": lambda _: self._open_url("https://www.google.com/search?q=weather", "Opening weather."),
            "open_amazon": lambda _: self._open_url("https://www.amazon.in", "Opening Amazon."),
            "open_flipkart": lambda _: self._open_url("https://www.flipkart.com", "Opening Flipkart."),
            "open_netflix": lambda _: self._open_url("https://www.netflix.com", "Opening Netflix."),
            "open_spotify": lambda _: self._open_url("https://open.spotify.com", "Opening Spotify."),
            "open_hotstar": lambda _: self._open_url("https://www.hotstar.com", "Opening Hotstar."),
            "open_drive": lambda _: self._open_url("https://drive.google.com", "Opening Google Drive."),
            "open_docs": lambda _: self._open_url("https://docs.google.com/document", "Opening Google Docs."),
            "open_sheets": lambda _: self._open_url("https://docs.google.com/spreadsheets", "Opening Google Sheets."),
            "open_slides": lambda _: self._open_url("https://docs.google.com/presentation", "Opening Google Slides."),
            "open_calculator": lambda _: self._open_app("calc.exe", "Opening Calculator."),
            "open_notepad": lambda _: self._open_app("notepad.exe", "Opening Notepad."),
            "open_paint": lambda _: self._open_app("mspaint.exe", "Opening Paint."),
            "open_cmd": lambda _: self._open_app("cmd.exe", "Opening Command Prompt."),
            "open_powershell": lambda _: self._open_app("powershell.exe", "Opening PowerShell."),
            "open_explorer": lambda _: self._open_app("explorer.exe", "Opening File Explorer."),
            "open_control_panel": lambda _: self._open_app("control.exe", "Opening Control Panel."),
            "open_settings": lambda _: self._open_app("start ms-settings:", "Opening Settings.", shell=True),
            "lock_pc": self._lock_pc,
            "ip_address": self._ip_address,
            "system_info": self._system_info,
            "battery": self._battery,
            "cpu_usage": self._cpu_usage,
            "memory_usage": self._memory_usage,
            "disk_usage": self._disk_usage,
            "tell_joke": self._tell_joke,
            "motivate": self._motivate,
            "who_are_you": self._who_are_you,
            "how_are_you": self._how_are_you,
            "creator": self._creator,
            "repeat_after_me": self._repeat_after_me,
            "write_note": self._write_note,
            "read_notes": self._read_notes,
            "clear_notes": self._clear_notes,
            "add_todo": self._add_todo,
            "show_todos": self._show_todos,
            "clear_todos": self._clear_todos,
            "set_reminder": self._set_reminder,
            "show_reminders": self._show_reminders,
            "clear_reminders": self._clear_reminders,
            "search_google": self._search_google,
            "search_youtube": self._search_youtube,
            "search_wikipedia": self._search_wikipedia,
            "play_youtube": self._play_youtube,
            "play_first_result": lambda _: self.youtube.play_result(0),
            "play_second_result": lambda _: self.youtube.play_result(1),
            "pause_media": lambda _: self._send_media_key(0xB3, "Toggling play or pause."),
            "resume_media": lambda _: self._send_media_key(0xB3, "Toggling play or pause."),
            "calculate": self._calculate,
            "volume_up": lambda _: self._send_media_key(0xAF, "Turning the volume up."),
            "volume_down": lambda _: self._send_media_key(0xAE, "Turning the volume down."),
            "mute_volume": lambda _: self._send_media_key(0xAD, "Muting the volume."),
            "screenshot": self._screenshot,
            "open_camera": lambda _: self._open_app("start microsoft.windows.camera:", "Opening Camera.", shell=True),
            "open_downloads": lambda _: self._open_folder(Path.home() / "Downloads"),
            "open_documents": lambda _: self._open_folder(Path.home() / "Documents"),
            "open_desktop": lambda _: self._open_folder(Path.home() / "Desktop"),
            "open_music_folder": lambda _: self._open_folder(Path.home() / "Music"),
            "open_pictures": lambda _: self._open_folder(Path.home() / "Pictures"),
            "open_videos": lambda _: self._open_folder(Path.home() / "Videos"),
            "empty_recycle_warning": self._empty_recycle_warning,
            "open_py_docs": lambda _: self._open_url("https://docs.python.org/3/", "Opening Python documentation."),
            "open_openai": lambda _: self._open_url("https://openai.com", "Opening OpenAI."),
        }

    def run(self) -> None:
        self.respond(
            f"{self.name} is ready. I can speak, listen, write notes, manage tasks, and understand {supported_phrase_count()} command phrases."
        )
        if not self.listener.speech_available:
            self.respond("SpeechRecognition is not installed, so microphone listening is off until you install the requirements.")
        elif not self.listener.advanced_audio_available:
            self.respond("Advanced microphone mode is unavailable, so Jarvis will try the older audio path.")
        while self.running:
            command = self.listener.listen()
            if not command:
                continue
            response = self.handle_command(command)
            self.respond(response)

    def speak(self, message: str) -> None:
        self.speaker.speak(message)

    def respond(self, message: str) -> None:
        print(f"{self.name}: {message}")
        self.speak(message)

    def handle_command(self, command: str) -> str:
        clean = " ".join(command.lower().strip().split())
        action = TRIGGER_TO_ACTION.get(clean)
        if action and action in self.handlers:
            return self.handlers[action](clean)
        if clean.startswith("play ") and "youtube" in clean:
            return self._play_youtube(clean)
        if clean.startswith("play first"):
            return self.youtube.play_result(0)
        if clean.startswith("play second"):
            return self.youtube.play_result(1)
        for trigger, mapped_action in TRIGGER_TO_ACTION.items():
            if clean.startswith(trigger) or trigger in clean:
                handler = self.handlers.get(mapped_action)
                if handler:
                    return handler(clean)
        if clean.startswith("search "):
            return self._open_search(clean.replace("search ", "", 1), "https://www.google.com/search?q=", "Searching Google for")
        if clean.startswith("open "):
            return self._open_search(clean.replace("open ", "", 1), "https://www.google.com/search?q=", "I did not find a built-in app, so I searched Google for")
        return "I did not understand that command yet. Say help to see the supported command groups."

    def _greet(self, _: str) -> str:
        return random.choice([
            "Hello. I am ready to help.",
            "Hi. What would you like me to do?",
            "Hello. Jarvis online and listening.",
        ])

    def _exit(self, _: str) -> str:
        self.running = False
        return "Shutting down Jarvis. See you soon."

    def _help(self, _: str) -> str:
        print(help_text())
        return "I printed the full command list in the terminal."

    def _time(self, _: str) -> str:
        return f"The current time is {dt.datetime.now().strftime('%I:%M %p')}."

    def _date(self, _: str) -> str:
        return f"Today's date is {dt.datetime.now().strftime('%d %B %Y')}."

    def _day(self, _: str) -> str:
        return f"Today is {dt.datetime.now().strftime('%A')}."

    def _open_url(self, url: str, message: str) -> str:
        webbrowser.open(url)
        return message

    def _open_search(self, text: str, prefix: str, message: str) -> str:
        if not text:
            return "Please tell me what you want to search for."
        webbrowser.open(prefix + urllib.parse.quote_plus(text))
        return f"{message} {text}."

    def _open_app(self, command: str, message: str, shell: bool = False) -> str:
        try:
            subprocess.Popen(command, shell=shell)
            return message
        except Exception as exc:
            return f"I could not open that application: {exc}"

    def _open_folder(self, path: Path) -> str:
        try:
            subprocess.Popen(["explorer.exe", str(path)])
            return f"Opening {path.name}."
        except Exception as exc:
            return f"I could not open {path.name}: {exc}"

    def _lock_pc(self, _: str) -> str:
        if ctypes is None:
            return "Locking is not available in this Python environment."
        try:
            ctypes.windll.user32.LockWorkStation()
            return "Locking your computer."
        except Exception as exc:
            return f"I could not lock the computer: {exc}"

    def _ip_address(self, _: str) -> str:
        try:
            host = socket.gethostname()
            ip = socket.gethostbyname(host)
            return f"Your local IP address looks like {ip}."
        except Exception as exc:
            return f"I could not read the IP address: {exc}"

    def _system_info(self, _: str) -> str:
        return f"System: {platform.system()} {platform.release()}, machine: {platform.machine()}, processor: {platform.processor()}."

    def _battery(self, _: str) -> str:
        try:
            import psutil  # type: ignore
            battery = psutil.sensors_battery()
            if not battery:
                return "Battery information is not available."
            return f"Battery is at {battery.percent} percent."
        except Exception:
            return "Battery details need the optional psutil package."

    def _cpu_usage(self, _: str) -> str:
        try:
            import psutil  # type: ignore
            return f"CPU usage is {psutil.cpu_percent(interval=0.5)} percent."
        except Exception:
            return "CPU usage needs the optional psutil package."

    def _memory_usage(self, _: str) -> str:
        try:
            import psutil  # type: ignore
            memory = psutil.virtual_memory()
            return f"Memory usage is {memory.percent} percent."
        except Exception:
            return "Memory usage needs the optional psutil package."

    def _disk_usage(self, _: str) -> str:
        try:
            import psutil  # type: ignore
            disk = psutil.disk_usage(str(Path.home().anchor))
            free_gb = disk.free / (1024 ** 3)
            return f"Disk usage is {disk.percent} percent and free space is {free_gb:.1f} GB."
        except Exception:
            return "Disk usage needs the optional psutil package."

    def _tell_joke(self, _: str) -> str:
        if pyjokes:
            return pyjokes.get_joke()
        return "Why do programmers prefer dark mode? Because light attracts bugs."

    def _motivate(self, _: str) -> str:
        return random.choice([
            "You are making progress even on the days it feels slow.",
            "Small steps count. Keep building.",
            "You can learn this. One task at a time.",
        ])

    def _who_are_you(self, _: str) -> str:
        return "I am Jarvis, your Python desktop assistant for voice commands, notes, search, and quick actions."

    def _how_are_you(self, _: str) -> str:
        return "I am functioning well and ready to work with you."

    def _creator(self, _: str) -> str:
        return "I was assembled in Python for you, and you can keep improving me from this project."

    def _repeat_after_me(self, command: str) -> str:
        for head in ("repeat after me", "say after me", "repeat my words", "echo my words", "speak after me"):
            if head in command:
                text = command.split(head, 1)[1].strip(" :,-")
                if text:
                    return text
        return "Tell me what to repeat after the command."

    def _write_note(self, command: str) -> str:
        text = self._extract_with_heads(command, ("write a note", "take a note", "save note", "create note", "note this"))
        if not text:
            text = input("Enter note text: ").strip()
        if not text:
            return "I did not receive any note text."
        self.notes.append(text)
        return "Your note has been saved."

    def _read_notes(self, _: str) -> str:
        return self._show_store(self.notes, "notes")

    def _clear_notes(self, _: str) -> str:
        self.notes.clear()
        return "All notes have been cleared."

    def _add_todo(self, command: str) -> str:
        text = self._extract_with_heads(command, ("add todo", "create todo", "new task", "save task", "remember a task"))
        if not text:
            text = input("Enter task: ").strip()
        if not text:
            return "I did not receive a task."
        self.todos.append(text)
        return "Task added to your todo list."

    def _show_todos(self, _: str) -> str:
        return self._show_store(self.todos, "todo list")

    def _clear_todos(self, _: str) -> str:
        self.todos.clear()
        return "Your todo list is now empty."

    def _set_reminder(self, command: str) -> str:
        text = self._extract_with_heads(command, ("set reminder", "remind me", "create reminder", "save reminder", "remember this"))
        if not text:
            text = input("Enter reminder: ").strip()
        if not text:
            return "I did not receive a reminder."
        self.reminders.append(text)
        return "Reminder saved."

    def _show_reminders(self, _: str) -> str:
        return self._show_store(self.reminders, "reminders")

    def _clear_reminders(self, _: str) -> str:
        self.reminders.clear()
        return "All reminders have been cleared."

    def _search_google(self, command: str) -> str:
        query = self._extract_with_heads(command, ("search google", "google search", "find on google", "look up online", "search the web"))
        if not query:
            query = input("Google search query: ").strip()
        return self._open_search(query, "https://www.google.com/search?q=", "Searching Google for")

    def _search_youtube(self, command: str) -> str:
        query = self._extract_with_heads(command, ("search youtube", "find on youtube", "youtube search", "look on youtube", "search videos"))
        if not query:
            query = input("YouTube search query: ").strip()
        if not query:
            return "Please tell me what to search on YouTube."
        self.youtube.cache_results(query)
        return self._open_search(query, "https://www.youtube.com/results?search_query=", "Searching YouTube for")

    def _search_wikipedia(self, command: str) -> str:
        query = self._extract_with_heads(command, ("search wikipedia", "wikipedia search", "look up on wikipedia", "find on wikipedia", "wiki search"))
        if not query:
            query = input("Wikipedia topic: ").strip()
        if not query:
            return "Please tell me what to search on Wikipedia."
        if wikipedia is None:
            webbrowser.open("https://en.wikipedia.org/wiki/" + urllib.parse.quote(query.replace(" ", "_")))
            return f"Wikipedia package is unavailable, so I opened the topic page for {query}."
        try:
            summary = wikipedia.summary(query, sentences=2, auto_suggest=True)
            print(summary)
            return summary
        except Exception:
            webbrowser.open("https://en.wikipedia.org/wiki/" + urllib.parse.quote(query.replace(" ", "_")))
            return f"I could not fetch the summary, so I opened Wikipedia for {query}."

    def _play_youtube(self, command: str) -> str:
        query = self._extract_youtube_play_query(command)
        if not query:
            query = input("What should I play on YouTube? ").strip()
        if not query:
            return "Please tell me what to play."
        return self.youtube.play_query(query)

    def _calculate(self, command: str) -> str:
        expression = self._extract_with_heads(command, ("calculate", "solve math", "math answer", "do calculation", "compute this"))
        if not expression:
            expression = input("Enter math expression: ").strip()
        if not expression:
            return "Please provide a math expression."
        if not re.fullmatch(r"[\d\.\+\-\*\/\(\)\%\s]+", expression):
            return "For safety, I only evaluate simple arithmetic expressions."
        try:
            result = eval(expression, {"__builtins__": {}}, {})
            return f"The answer is {result}."
        except Exception as exc:
            return f"I could not calculate that: {exc}"

    def _send_media_key(self, vk_code: int, message: str) -> str:
        if ctypes is None:
            return "Media key control is not available in this environment."
        try:
            ctypes.windll.user32.keybd_event(vk_code, 0, 0, 0)
            ctypes.windll.user32.keybd_event(vk_code, 0, 2, 0)
            return message
        except Exception as exc:
            return f"I could not control the volume or media: {exc}"

    def _screenshot(self, _: str) -> str:
        try:
            from PIL import ImageGrab  # type: ignore
            file_name = f"screenshot_{dt.datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            target = self.base_dir / file_name
            ImageGrab.grab().save(target)
            return f"Screenshot saved to {target.name}."
        except Exception:
            return "Screenshot support needs the pillow package."

    def _empty_recycle_warning(self, _: str) -> str:
        return "I do not empty the recycle bin automatically because that is destructive. You can add that later if you want explicit cleanup commands."

    def _show_store(self, store: TextStore, label: str) -> str:
        content = store.read()
        if not content:
            return f"You do not have any {label} yet."
        print(content)
        return f"I printed your {label} in the terminal."

    def _extract_with_heads(self, command: str, heads: tuple[str, ...]) -> str:
        for head in heads:
            if head in command:
                return command.split(head, 1)[1].strip(" :,-")
        return ""

    def _extract_youtube_play_query(self, command: str) -> str:
        text = command.lower().strip()
        for head in ("play song", "play on youtube", "play music", "play video", "youtube play"):
            if head in text:
                candidate = text.split(head, 1)[1].strip(" :,-")
                if candidate:
                    return candidate.replace(" youtube", "").strip()
        if text.startswith("play ") and "youtube" in text:
            return text[5:].replace("youtube", "").strip(" :,-")
        return ""
