from __future__ import annotations

import html
import re
import urllib.parse
import urllib.request
import webbrowser
from dataclasses import dataclass, field

try:
    import wikipedia
except Exception:
    wikipedia = None

try:
    from youtubesearchpython import VideosSearch
except Exception:
    VideosSearch = None


@dataclass
class SearchState:
    last_provider: str = ""
    last_query: str = ""
    last_results: list[str] = field(default_factory=list)


class SearchController:
    _ENGINE_URLS = {
        "google": "https://www.google.com/search?q={query}",
        "youtube": "https://www.youtube.com/results?search_query={query}",
        "wikipedia": "https://en.wikipedia.org/w/index.php?search={query}",
        "github": "https://github.com/search?q={query}",
        "maps": "https://www.google.com/maps/search/{query}",
        "amazon": "https://www.amazon.in/s?k={query}",
    }

    _PROVIDER_ALIASES = {
        "google": "google",
        "web": "google",
        "youtube": "youtube",
        "yt": "youtube",
        "video": "youtube",
        "videos": "youtube",
        "wikipedia": "wikipedia",
        "wiki": "wikipedia",
        "github": "github",
        "git hub": "github",
        "maps": "maps",
        "map": "maps",
        "amazon": "amazon",
    }

    def __init__(self) -> None:
        self.state = SearchState()

    def normalize_provider(self, provider: str | None) -> str:
        if not provider:
            return "google"
        return self._PROVIDER_ALIASES.get(provider.strip().lower(), "google")

    def search(self, query: str, provider: str) -> str:
        provider = self.normalize_provider(provider)
        query = " ".join(query.split()).strip()
        if not query:
            return f"Please tell me what you want to search on {provider}."

        self.state.last_provider = provider
        self.state.last_query = query
        self.state.last_results = self._fetch_results(query, provider)

        if self.state.last_results:
            webbrowser.open(self.state.last_results[0])
            return (
                f"I found results for {query} on {provider} and opened the first one. "
                "Say open second result if you want another option."
            )

        webbrowser.open(self._search_url(query, provider))
        return f"I opened {provider} search results for {query}."

    def open_result(self, index: int) -> str:
        if len(self.state.last_results) <= index:
            return (
                "I do not have that many saved search results yet. "
                "Try a search first, like search Python tutorials on YouTube."
            )
        webbrowser.open(self.state.last_results[index])
        labels = ["first", "second", "third", "fourth", "fifth"]
        label = labels[index] if index < len(labels) else f"number {index + 1}"
        return f"Opening the {label} result for {self.state.last_query} on {self.state.last_provider}."

    def _search_url(self, query: str, provider: str) -> str:
        template = self._ENGINE_URLS.get(provider, self._ENGINE_URLS["google"])
        return template.format(query=urllib.parse.quote_plus(query))

    def _fetch_results(self, query: str, provider: str) -> list[str]:
        if provider == "youtube":
            return self._youtube_results(query)
        if provider == "wikipedia":
            return self._wikipedia_results(query)
        if provider == "google":
            return self._google_results(query)
        return []

    def _youtube_results(self, query: str) -> list[str]:
        if VideosSearch is None:
            return []
        try:
            results: list[str] = []
            search = VideosSearch(query, limit=5)
            for item in search.result().get("result", []):
                url = item.get("link")
                if url:
                    results.append(url)
            return results
        except Exception:
            return []

    def _wikipedia_results(self, query: str) -> list[str]:
        if wikipedia is None:
            return []
        try:
            results: list[str] = []
            for title in wikipedia.search(query, results=5):
                slug = urllib.parse.quote(title.replace(" ", "_"))
                results.append(f"https://en.wikipedia.org/wiki/{slug}")
            return results
        except Exception:
            return []

    def _google_results(self, query: str) -> list[str]:
        url = self._search_url(query, "google")
        request = urllib.request.Request(
            url,
            headers={
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
                )
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=6) as response:
                html_text = response.read().decode("utf-8", errors="ignore")
        except Exception:
            return []

        matches = re.findall(r'href="/url\?q=(.*?)&(?:amp;)?', html_text)
        results: list[str] = []
        seen: set[str] = set()
        for match in matches:
            candidate = html.unescape(urllib.parse.unquote(match))
            if not candidate.startswith("http"):
                continue
            if "google." in urllib.parse.urlparse(candidate).netloc:
                continue
            if candidate in seen:
                continue
            seen.add(candidate)
            results.append(candidate)
            if len(results) == 5:
                break
        return results
