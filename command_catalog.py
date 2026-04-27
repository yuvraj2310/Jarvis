from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True)
class CommandIntent:
    action: str
    phrases: List[str]
    description: str


COMMAND_INTENTS: List[CommandIntent] = [
    CommandIntent("greet", [
        "hello", "hello jarvis", "hi", "hi jarvis", "hey jarvis", "good morning",
        "good afternoon", "good evening", "jarvis are you there", "wake up jarvis"
    ], "Basic greetings."),
    CommandIntent("exit", [
        "exit", "quit", "close jarvis", "stop jarvis", "shutdown jarvis"
    ], "Close the assistant."),
    CommandIntent("help", [
        "help", "show commands", "what can you do", "jarvis help", "command list"
    ], "Show supported capabilities."),
    CommandIntent("time", [
        "time", "what time is it", "current time", "tell me the time", "jarvis time"
    ], "Tell the current time."),
    CommandIntent("date", [
        "date", "what is today's date", "today date", "tell me the date", "jarvis date"
    ], "Tell the current date."),
    CommandIntent("day", [
        "what day is it", "current day", "today day", "day name", "tell me the day"
    ], "Tell the weekday."),
    CommandIntent("open_google", [
        "open google", "go to google", "launch google", "start google", "google website"
    ], "Open Google in the browser."),
    CommandIntent("open_youtube", [
        "open youtube", "go to youtube", "launch youtube", "start youtube", "youtube website"
    ], "Open YouTube."),
    CommandIntent("open_gmail", [
        "open gmail", "go to gmail", "launch gmail", "check gmail", "gmail website"
    ], "Open Gmail."),
    CommandIntent("open_github", [
        "open github", "go to github", "launch github", "start github", "github website"
    ], "Open GitHub."),
    CommandIntent("open_stackoverflow", [
        "open stackoverflow", "open stack overflow", "go to stackoverflow",
        "launch stackoverflow", "developer help site"
    ], "Open Stack Overflow."),
    CommandIntent("open_linkedin", [
        "open linkedin", "go to linkedin", "launch linkedin", "linkedin website", "start linkedin"
    ], "Open LinkedIn."),
    CommandIntent("open_twitter", [
        "open twitter", "open x", "go to twitter", "launch twitter", "twitter website"
    ], "Open Twitter/X."),
    CommandIntent("open_instagram", [
        "open instagram", "go to instagram", "launch instagram", "instagram website", "start instagram"
    ], "Open Instagram."),
    CommandIntent("open_facebook", [
        "open facebook", "go to facebook", "launch facebook", "facebook website", "start facebook"
    ], "Open Facebook."),
    CommandIntent("open_reddit", [
        "open reddit", "go to reddit", "launch reddit", "reddit website", "start reddit"
    ], "Open Reddit."),
    CommandIntent("open_whatsapp_web", [
        "open whatsapp", "open whatsapp web", "go to whatsapp web", "launch whatsapp web", "start whatsapp"
    ], "Open WhatsApp Web."),
    CommandIntent("open_chatgpt", [
        "open chatgpt", "go to chatgpt", "launch chatgpt", "start chatgpt", "chatgpt website"
    ], "Open ChatGPT."),
    CommandIntent("open_calendar", [
        "open calendar", "open google calendar", "launch calendar", "show calendar", "calendar website"
    ], "Open calendar."),
    CommandIntent("open_maps", [
        "open maps", "open google maps", "launch maps", "show maps", "maps website"
    ], "Open maps."),
    CommandIntent("open_news", [
        "open news", "show news", "launch news", "google news", "latest headlines"
    ], "Open Google News."),
    CommandIntent("open_weather", [
        "open weather", "show weather", "launch weather", "weather website", "current weather"
    ], "Open a weather page."),
    CommandIntent("open_amazon", [
        "open amazon", "go to amazon", "launch amazon", "amazon website", "start amazon"
    ], "Open Amazon."),
    CommandIntent("open_flipkart", [
        "open flipkart", "go to flipkart", "launch flipkart", "flipkart website", "start flipkart"
    ], "Open Flipkart."),
    CommandIntent("open_netflix", [
        "open netflix", "go to netflix", "launch netflix", "netflix website", "start netflix"
    ], "Open Netflix."),
    CommandIntent("open_spotify", [
        "open spotify", "go to spotify", "launch spotify", "spotify website", "start spotify"
    ], "Open Spotify."),
    CommandIntent("open_hotstar", [
        "open hotstar", "open disney plus hotstar", "go to hotstar", "launch hotstar", "start hotstar"
    ], "Open Hotstar."),
    CommandIntent("open_drive", [
        "open google drive", "open drive", "launch drive", "show drive", "drive website"
    ], "Open Google Drive."),
    CommandIntent("open_docs", [
        "open google docs", "open docs", "launch docs", "show docs", "docs website"
    ], "Open Google Docs."),
    CommandIntent("open_sheets", [
        "open google sheets", "open sheets", "launch sheets", "show sheets", "sheets website"
    ], "Open Google Sheets."),
    CommandIntent("open_slides", [
        "open google slides", "open slides", "launch slides", "show slides", "slides website"
    ], "Open Google Slides."),
    CommandIntent("open_calculator", [
        "open calculator", "launch calculator", "start calculator", "show calculator", "calc"
    ], "Launch Calculator."),
    CommandIntent("open_notepad", [
        "open notepad", "launch notepad", "start notepad", "show notepad", "notepad"
    ], "Launch Notepad."),
    CommandIntent("open_paint", [
        "open paint", "launch paint", "start paint", "show paint", "mspaint"
    ], "Launch Paint."),
    CommandIntent("open_cmd", [
        "open command prompt", "open cmd", "launch cmd", "start command prompt", "show cmd"
    ], "Launch Command Prompt."),
    CommandIntent("open_powershell", [
        "open powershell", "launch powershell", "start powershell", "show powershell", "powershell window"
    ], "Launch PowerShell."),
    CommandIntent("open_explorer", [
        "open file explorer", "launch explorer", "start explorer", "show explorer", "open explorer"
    ], "Launch File Explorer."),
    CommandIntent("open_control_panel", [
        "open control panel", "launch control panel", "start control panel", "show control panel", "control panel"
    ], "Launch Control Panel."),
    CommandIntent("open_settings", [
        "open settings", "launch settings", "start settings", "show settings", "windows settings"
    ], "Launch Windows Settings."),
    CommandIntent("lock_pc", [
        "lock computer", "lock pc", "lock system", "secure computer", "lock windows"
    ], "Lock the workstation."),
    CommandIntent("ip_address", [
        "my ip address", "show ip address", "current ip", "what is my ip", "network ip"
    ], "Display local IP address."),
    CommandIntent("system_info", [
        "system info", "computer info", "pc details", "device information", "machine info"
    ], "Show basic system details."),
    CommandIntent("battery", [
        "battery status", "battery level", "show battery", "power status", "laptop battery"
    ], "Show battery information when available."),
    CommandIntent("cpu_usage", [
        "cpu usage", "processor usage", "show cpu", "current cpu load", "cpu load"
    ], "Show CPU usage."),
    CommandIntent("memory_usage", [
        "memory usage", "ram usage", "show memory", "current ram load", "memory load"
    ], "Show memory usage."),
    CommandIntent("disk_usage", [
        "disk usage", "storage usage", "show disk space", "drive space", "free storage"
    ], "Show disk usage."),
    CommandIntent("tell_joke", [
        "tell me a joke", "make me laugh", "joke", "funny joke", "jarvis joke"
    ], "Tell a joke."),
    CommandIntent("motivate", [
        "motivate me", "encourage me", "say something inspiring", "i need motivation", "inspire me"
    ], "Say something motivational."),
    CommandIntent("who_are_you", [
        "who are you", "introduce yourself", "what are you", "tell me about yourself", "your name"
    ], "Introduce the assistant."),
    CommandIntent("how_are_you", [
        "how are you", "how are you jarvis", "are you okay", "how do you feel", "jarvis how are you"
    ], "Small talk."),
    CommandIntent("creator", [
        "who made you", "who created you", "your creator", "who built you", "who is your maker"
    ], "State who built the assistant."),
    CommandIntent("repeat_after_me", [
        "repeat after me", "say after me", "repeat my words", "echo my words", "speak after me"
    ], "Repeat user text."),
    CommandIntent("write_note", [
        "write a note", "take a note", "save note", "create note", "note this"
    ], "Write a note to file."),
    CommandIntent("read_notes", [
        "read my notes", "show notes", "open notes", "display notes", "notes file"
    ], "Read saved notes."),
    CommandIntent("clear_notes", [
        "clear notes", "delete notes", "erase notes", "remove all notes", "wipe notes"
    ], "Clear saved notes."),
    CommandIntent("add_todo", [
        "add todo", "create todo", "new task", "save task", "remember a task"
    ], "Add a todo item."),
    CommandIntent("show_todos", [
        "show todos", "list tasks", "display todo list", "my tasks", "pending tasks"
    ], "Show todo items."),
    CommandIntent("clear_todos", [
        "clear todos", "delete tasks", "remove todo list", "erase tasks", "wipe todo list"
    ], "Clear todo items."),
    CommandIntent("set_reminder", [
        "set reminder", "remind me", "create reminder", "save reminder", "remember this"
    ], "Save a simple reminder."),
    CommandIntent("show_reminders", [
        "show reminders", "list reminders", "my reminders", "display reminders", "open reminders"
    ], "Show reminders."),
    CommandIntent("clear_reminders", [
        "clear reminders", "delete reminders", "erase reminders", "remove reminders", "wipe reminders"
    ], "Clear reminders."),
    CommandIntent("search_google", [
        "search google", "google search", "find on google", "look up online", "search the web"
    ], "Search Google for a topic."),
    CommandIntent("search_youtube", [
        "search youtube", "find on youtube", "youtube search", "look on youtube", "search videos"
    ], "Search YouTube."),
    CommandIntent("search_wikipedia", [
        "search wikipedia", "wikipedia search", "look up on wikipedia", "find on wikipedia", "wiki search"
    ], "Search Wikipedia."),
    CommandIntent("smart_search", [
        "search", "find", "look up", "search on google", "search on youtube"
    ], "Route a search request to Google, YouTube, Wikipedia, GitHub, Maps, or Amazon."),
    CommandIntent("play_youtube", [
        "play song", "play on youtube", "play music", "play video", "youtube play"
    ], "Play media via YouTube."),
    CommandIntent("play_first_result", [
        "play first", "play first result", "play first video"
    ], "Play the first YouTube result from the latest search."),
    CommandIntent("play_second_result", [
        "play second", "play second result", "play second video"
    ], "Play the second YouTube result from the latest search."),
    CommandIntent("play_third_result", [
        "play third", "play third result", "play third video"
    ], "Play the third YouTube result from the latest search."),
    CommandIntent("play_fourth_result", [
        "play fourth", "play fourth result", "play fourth video"
    ], "Play the fourth YouTube result from the latest search."),
    CommandIntent("open_first_result", [
        "open first result", "open first video", "open result one", "open result 1"
    ], "Open the first saved result from the latest search."),
    CommandIntent("open_second_result", [
        "open second result", "open second video", "open result two", "open result 2"
    ], "Open the second saved result from the latest search."),
    CommandIntent("open_third_result", [
        "open third result", "open third video", "open result three", "open result 3"
    ], "Open the third saved result from the latest search."),
    CommandIntent("open_fourth_result", [
        "open fourth result", "open fourth video", "open result four", "open result 4"
    ], "Open the fourth saved result from the latest search."),
    CommandIntent("pending_tasks", [
        "pending tasks", "what are my pending tasks", "show pending tasks", "how many tasks do i have"
    ], "Summarize the current todo list."),
    CommandIntent("summarize_notes", [
        "summarize notes", "summarize my notes", "note summary", "what are my notes about"
    ], "Summarize saved notes."),
    CommandIntent("remember_preference", [
        "remember my favorite browser", "remember my name", "remember my favorite app", "remember that i live in"
    ], "Save a small personal preference or detail."),
    CommandIntent("recall_profile", [
        "what do you remember about me", "show my memory", "what do you know about me", "what is my favorite browser", "what is my name"
    ], "Recall saved personal details."),
    CommandIntent("ask_ai", [
        "ask ai", "jarvis ai", "ai question"
    ], "Ask the AI responder a free-form question."),
    CommandIntent("pause_media", [
        "pause", "pause video", "pause song", "pause youtube", "pause music"
    ], "Pause currently playing media."),
    CommandIntent("resume_media", [
        "resume", "resume video", "resume song", "resume youtube", "resume music"
    ], "Resume currently playing media."),
    CommandIntent("calculate", [
        "calculate", "solve math", "math answer", "do calculation", "compute this"
    ], "Calculate a math expression."),
    CommandIntent("volume_up", [
        "volume up", "increase volume", "raise volume", "sound louder", "turn volume up"
    ], "Raise system volume."),
    CommandIntent("volume_down", [
        "volume down", "decrease volume", "lower volume", "sound softer", "turn volume down"
    ], "Lower system volume."),
    CommandIntent("mute_volume", [
        "mute volume", "mute sound", "silence computer", "turn off sound", "audio mute"
    ], "Mute system volume."),
    CommandIntent("screenshot", [
        "take screenshot", "capture screen", "screen shot", "save screenshot", "snapshot screen"
    ], "Save a screenshot."),
    CommandIntent("open_camera", [
        "open camera", "launch camera", "start camera", "show camera", "windows camera"
    ], "Open the camera app."),
    CommandIntent("open_downloads", [
        "open downloads", "show downloads", "downloads folder", "launch downloads", "go to downloads"
    ], "Open Downloads folder."),
    CommandIntent("open_documents", [
        "open documents", "show documents", "documents folder", "launch documents", "go to documents"
    ], "Open Documents folder."),
    CommandIntent("open_desktop", [
        "open desktop", "show desktop folder", "desktop folder", "launch desktop", "go to desktop"
    ], "Open Desktop folder."),
    CommandIntent("open_music_folder", [
        "open music folder", "show music folder", "music folder", "launch music folder", "go to music folder"
    ], "Open Music folder."),
    CommandIntent("open_pictures", [
        "open pictures", "show pictures", "pictures folder", "launch pictures", "go to pictures"
    ], "Open Pictures folder."),
    CommandIntent("open_videos", [
        "open videos", "show videos", "videos folder", "launch videos", "go to videos"
    ], "Open Videos folder."),
    CommandIntent("empty_recycle_warning", [
        "empty recycle bin", "clear recycle bin", "erase recycle bin", "trash cleanup", "recycle bin cleanup"
    ], "Explain that destructive cleanup is not automated."),
    CommandIntent("open_py_docs", [
        "open python docs", "python documentation", "launch python docs", "show python docs", "python help site"
    ], "Open Python docs."),
    CommandIntent("open_openai", [
        "open openai", "go to openai", "launch openai", "start openai website", "openai site"
    ], "Open OpenAI."),
]


TRIGGER_TO_ACTION: Dict[str, str] = {}
for intent in COMMAND_INTENTS:
    for phrase in intent.phrases:
        TRIGGER_TO_ACTION[phrase.lower()] = intent.action


def supported_phrase_count() -> int:
    return sum(len(intent.phrases) for intent in COMMAND_INTENTS)


def help_text() -> str:
    lines = [f"Jarvis currently understands {supported_phrase_count()} trigger phrases."]
    for intent in COMMAND_INTENTS:
        lines.append(f"- {intent.action}: {intent.description}")
    return "\n".join(lines)
