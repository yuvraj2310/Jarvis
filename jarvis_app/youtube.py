from __future__ import annotations

try:
    import pywhatkit
except Exception:
    pywhatkit = None

from .search import SearchController


class YouTubeController:
    def __init__(self, search: SearchController) -> None:
        self.search = search

    def cache_results(self, query: str) -> None:
        self.search.state.last_provider = "youtube"
        self.search.state.last_query = query
        self.search.state.last_results = self.search._youtube_results(query)

    def play_query(self, query: str) -> str:
        self.cache_results(query)
        if self.search.state.last_results:
            return self.search.open_result(0).replace("Opening", "Playing", 1)
        if pywhatkit:
            try:
                pywhatkit.playonyt(query)
                return f"Playing {query} on YouTube."
            except Exception:
                pass
        return self.search.search(query, "youtube")

    def play_result(self, index: int) -> str:
        if self.search.state.last_provider != "youtube":
            return "I do not have recent YouTube results yet. First say something like play kanha song youtube."
        return self.search.open_result(index).replace("Opening", "Playing", 1)
