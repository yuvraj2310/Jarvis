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
from . import __version__
from .ai import AIResponder
from .compat import ensure_distutils_compat
from .desktop import DesktopController
from .listener import Listener
from .search import SearchController
from .speech import Speaker
from .storage import JsonStore, TextStore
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
        self.version = __version__
        self.base_dir = Path(__file__).resolve().parent.parent
        self.notes = TextStore(self.base_dir / "jarvis_notes.txt")
        self.todos = TextStore(self.base_dir / "jarvis_todos.txt")
        self.reminders = TextStore(self.base_dir / "jarvis_reminders.txt")
        self.profile_store = JsonStore(self.base_dir / "jarvis_profile.json")
        self.profile = self.profile_store.read()
        self.speaker = Speaker()
        self.listener = Listener(self.respond)
        self.search = SearchController()
        self.youtube = YouTubeController(self.search)
        self.desktop = DesktopController()
        self.ai = AIResponder()
        self.recent_commands: list[str] = []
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
            "smart_search": self._smart_search,
            "play_youtube": self._play_youtube,
            "play_first_result": lambda _: self.youtube.play_result(0),
            "play_second_result": lambda _: self.youtube.play_result(1),
            "play_third_result": lambda _: self.youtube.play_result(2),
            "play_fourth_result": lambda _: self.youtube.play_result(3),
            "open_first_result": lambda _: self.search.open_result(0),
            "open_second_result": lambda _: self.search.open_result(1),
            "open_third_result": lambda _: self.search.open_result(2),
            "open_fourth_result": lambda _: self.search.open_result(3),
            "pending_tasks": self._pending_tasks,
            "summarize_notes": self._summarize_notes,
            "remember_preference": self._remember_preference,
            "recall_profile": self._recall_profile,
            "ask_ai": self._ask_ai,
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
            f"{self.name} {self.version} is ready. I can speak, listen, write notes, manage tasks, and understand {supported_phrase_count()} command phrases."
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
        self._remember_recent_command(clean)
        if clean.startswith(("ask ai ", "jarvis ai ", "ai question ")):
            return self._ask_ai(clean)
        action = TRIGGER_TO_ACTION.get(clean)
        if action and action in self.handlers:
            return self.handlers[action](clean)
        app_request = self._parse_dynamic_app_request(clean)
        if app_request:
            action_name, app_name = app_request
            if action_name == "open":
                return self.desktop.open_app(app_name)
            return self.desktop.close_app(app_name)
        profile_statement = self._parse_profile_statement(clean)
        if profile_statement:
            key, value = profile_statement
            self.profile[key] = value
            self._save_profile()
            label = key.replace("_", " ")
            return f"I will remember your {label} is {value}."
        profile_question = self._parse_profile_question(clean)
        if profile_question:
            return profile_question
        smart_search = self._parse_smart_search(clean)
        if smart_search:
            provider, query = smart_search
            return self.search.search(query, provider)
        if clean.startswith("play ") and "youtube" in clean:
            return self._play_youtube(clean)
        if clean.startswith("play first"):
            return self.youtube.play_result(0)
        if clean.startswith("play second"):
            return self.youtube.play_result(1)
        if clean.startswith("play third"):
            return self.youtube.play_result(2)
        if clean.startswith("play fourth"):
            return self.youtube.play_result(3)
        if clean.startswith("open first result"):
            return self.search.open_result(0)
        if clean.startswith("open second result"):
            return self.search.open_result(1)
        if clean.startswith("open third result"):
            return self.search.open_result(2)
        if clean.startswith("open fourth result"):
            return self.search.open_result(3)
        for trigger, mapped_action in TRIGGER_TO_ACTION.items():
            if clean.startswith(trigger) or trigger in clean:
                handler = self.handlers.get(mapped_action)
                if handler:
                    return handler(clean)
        if clean.startswith("search "):
            return self._open_search(clean.replace("search ", "", 1), "https://www.google.com/search?q=", "Searching Google for")
        if clean.startswith("open "):
            return self._open_search(clean.replace("open ", "", 1), "https://www.google.com/search?q=", "I did not find a built-in app, so I searched Google for")
        return self.ai.answer(clean, self._profile_context())

    def _greet(self, _: str) -> str:
        return random.choice([
            f"Hello. {self.name} {self.version} is ready to help.",
            "Hi. What would you like me to do?",
            f"Hello. {self.name} {self.version} online and listening.",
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
        return (
            f"I am {self.name} {self.version}, your Python desktop assistant for voice commands, "
            "smart search, notes, reminders, app control, and quick actions."
        )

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

    def _pending_tasks(self, _: str) -> str:
        content = self.todos.read()
        if not content:
            return "You do not have any pending tasks right now."
        lines = [line for line in content.splitlines() if line.strip()]
        preview = "; ".join(line.split("] ", 1)[-1] for line in lines[:3])
        if len(lines) > 3:
            preview += f"; and {len(lines) - 3} more"
        return f"You have {len(lines)} pending tasks: {preview}."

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
        return self.search.search(query, "google")

    def _search_youtube(self, command: str) -> str:
        query = self._extract_with_heads(command, ("search youtube", "find on youtube", "youtube search", "look on youtube", "search videos"))
        if not query:
            query = input("YouTube search query: ").strip()
        return self.search.search(query, "youtube")

    def _search_wikipedia(self, command: str) -> str:
        query = self._extract_with_heads(command, ("search wikipedia", "wikipedia search", "look up on wikipedia", "find on wikipedia", "wiki search"))
        if not query:
            query = input("Wikipedia topic: ").strip()
        return self.search.search(query, "wikipedia")

    def _smart_search(self, command: str) -> str:
        parsed = self._parse_smart_search(command)
        if not parsed:
            return "Tell me what you want to search, like search Python tutorials on YouTube."
        provider, query = parsed
        return self.search.search(query, provider)

    def _play_youtube(self, command: str) -> str:
        query = self._extract_youtube_play_query(command)
        if not query:
            query = input("What should I play on YouTube? ").strip()
        if not query:
            return "Please tell me what to play."
        return self.youtube.play_query(query)

    def _summarize_notes(self, _: str) -> str:
        content = self.notes.read()
        if not content:
            return "You do not have any notes to summarize yet."
        lines = [line.split("] ", 1)[-1] for line in content.splitlines() if line.strip()]
        if len(lines) == 1:
            return f"You have one note: {lines[0]}"
        preview = "; ".join(lines[:3])
        if len(lines) > 3:
            return f"You have {len(lines)} notes. The main items are {preview}; and {len(lines) - 3} more."
        return f"You have {len(lines)} notes. The main items are {preview}."

    def _remember_preference(self, command: str) -> str:
        parsed = self._parse_profile_statement(command)
        if not parsed:
            return "Tell me something like remember my favorite browser is chrome."
        key, value = parsed
        self.profile[key] = value
        self._save_profile()
        return f"I will remember your {key.replace('_', ' ')} is {value}."

    def _recall_profile(self, command: str) -> str:
        direct = self._parse_profile_question(command)
        if direct:
            return direct
        return self._profile_summary()

    def _ask_ai(self, command: str) -> str:
        prompt = self._extract_with_heads(command, ("ask ai", "jarvis ai", "ai question"))
        if not prompt:
            prompt = input("What should I ask the AI? ").strip()
        return self.ai.answer(prompt, self._profile_context())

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

    def _parse_dynamic_app_request(self, command: str) -> tuple[str, str] | None:
        open_match = re.fullmatch(r"(?:open|launch|start)\s+(?:app\s+)?(.+)", command)
        if open_match:
            app_name = open_match.group(1).strip()
            if app_name == "browser" and self.profile.get("favorite_browser"):
                app_name = str(self.profile["favorite_browser"])
            return "open", app_name
        close_match = re.fullmatch(r"(?:close|stop|quit)\s+(?:app\s+)?(.+)", command)
        if close_match:
            return "close", close_match.group(1).strip()
        return None

    def _parse_profile_statement(self, command: str) -> tuple[str, str] | None:
        patterns = (
            (r"(?:remember\s+)?my name is\s+(.+)", "user_name"),
            (r"(?:remember\s+)?my favorite browser is\s+(.+)", "favorite_browser"),
            (r"(?:remember\s+)?my favorite app is\s+(.+)", "favorite_app"),
            (r"remember that i live in\s+(.+)", "location"),
        )
        for pattern, key in patterns:
            match = re.fullmatch(pattern, command)
            if match:
                return key, match.group(1).strip(" .")
        return None

    def _parse_profile_question(self, command: str) -> str | None:
        if command in {"what do you remember about me", "show my memory", "what do you know about me"}:
            return self._profile_summary()
        if command in {"what did i ask before", "what was my last command", "show recent commands"}:
            if len(self.recent_commands) < 2:
                return "I do not have enough recent command history yet."
            return f"Your previous command was: {self.recent_commands[-2]}."
        if command in {"what is my favorite browser", "which browser do i like"}:
            browser = self.profile.get("favorite_browser")
            return f"Your favorite browser is {browser}." if browser else "You have not told me your favorite browser yet."
        if command in {"what is my name", "who am i"}:
            user_name = self.profile.get("user_name")
            return f"Your name is {user_name}." if user_name else "You have not told me your name yet."
        return None

    def _remember_recent_command(self, command: str) -> None:
        self.recent_commands.append(command)
        if len(self.recent_commands) > 12:
            self.recent_commands = self.recent_commands[-12:]

    def _profile_context(self) -> dict[str, str]:
        return {key: str(value) for key, value in self.profile.items() if isinstance(value, (str, int, float))}

    def _profile_summary(self) -> str:
        if not self.profile:
            return "I do not have any saved personal details yet."
        parts = [f"{key.replace('_', ' ')}: {value}" for key, value in sorted(self.profile.items())]
        return "Here is what I remember about you: " + "; ".join(parts) + "."

    def _save_profile(self) -> None:
        self.profile_store.write(self.profile)

    def _parse_smart_search(self, command: str) -> tuple[str, str] | None:
        text = command.lower().strip()
        patterns = (
            r"^(?:search|find|look up)\s+(?P<provider>google|youtube|wikipedia|wiki|github|maps|amazon)\s+for\s+(?P<query>.+)$",
            r"^(?:search|find|look up)\s+(?P<query>.+?)\s+on\s+(?P<provider>google|youtube|wikipedia|wiki|github|maps|amazon)$",
            r"^(?:search|find|look up)\s+(?P<query>.+?)\s+in\s+(?P<provider>google|youtube|wikipedia|wiki|github|maps|amazon)$",
            r"^search\s+(?P<query>.+)$",
        )
        for pattern in patterns:
            match = re.fullmatch(pattern, text)
            if not match:
                continue
            provider = match.groupdict().get("provider") or "google"
            query = match.groupdict().get("query", "").strip(" :,-")
            if query:
                return provider, query
        return None
