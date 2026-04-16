from __future__ import annotations

import webbrowser
from dataclasses import dataclass, field

try:
    import pywhatkit
except Exception:
    pywhatkit = None

try:
    from youtubesearchpython import VideosSearch
except Exception:
    VideosSearch = None


@dataclass
class YouTubeState:
    last_results: list[str] = field(default_factory=list)
    last_query: str = ""


class YouTubeController:
    def __init__(self) -> None:
        self.state = YouTubeState()

    def cache_results(self, query: str) -> None:
        self.state.last_query = query
        self.state.last_results = []
        if VideosSearch is None:
            return
        try:
            search = VideosSearch(query, limit=5)
            results = search.result().get("result", [])
            for item in results:
                url = item.get("link")
                if url:
                    self.state.last_results.append(url)
        except Exception:
            self.state.last_results = []

    def play_query(self, query: str) -> str:
        self.cache_results(query)
        if self.state.last_results:
            webbrowser.open(self.state.last_results[0])
            return f"Playing the first YouTube result for {query}. Say play second if you want the next result."
        if pywhatkit:
            try:
                pywhatkit.playonyt(query)
                return f"Playing {query} on YouTube."
            except Exception:
                pass
        webbrowser.open("https://www.youtube.com/results?search_query=" + query.replace(" ", "+"))
        return f"I opened YouTube results for {query}."

    def play_result(self, index: int) -> str:
        if len(self.state.last_results) <= index:
            return "I do not have enough recent YouTube results yet. First say something like play kanha song youtube."
        webbrowser.open(self.state.last_results[index])
        labels = ["first", "second", "third", "fourth"]
        label = labels[index] if index < len(labels) else f"number {index + 1}"
        return f"Playing the {label} YouTube result for {self.state.last_query}."
