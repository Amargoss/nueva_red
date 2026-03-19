from __future__ import annotations

import re
from typing import Any
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from assistant.skills.base_skill import BaseSkill


class WebSearchSkill(BaseSkill):
    """Live web search via DuckDuckGo HTML endpoint."""

    RESULT_RE = re.compile(r'<a[^>]*class="result__a"[^>]*href="(?P<href>[^"]+)"[^>]*>(?P<title>.*?)</a>', re.IGNORECASE)

    def _strip_html(self, text: str) -> str:
        return re.sub(r"<[^>]+>", "", text).strip()

    def _fetch_html(self, query: str) -> str:
        payload = urlencode({"q": query})
        req = Request(
            f"https://html.duckduckgo.com/html/?{payload}",
            headers={"User-Agent": "AVI08-Assistant/1.0"},
        )
        with urlopen(req, timeout=10) as resp:  # nosec - controlled domain
            return resp.read().decode("utf-8", errors="ignore")

    def run(self, query: str = "", max_results: int = 5, **kwargs: Any):
        if not query.strip():
            return {"error": "empty_query"}

        html = self._fetch_html(query)
        results = []
        for match in self.RESULT_RE.finditer(html):
            href = match.group("href")
            title = self._strip_html(match.group("title"))
            if href and title:
                results.append({"title": title, "url": href})
            if len(results) >= max_results:
                break

        summary = "; ".join(r["title"] for r in results[:3]) if results else "No results found"
        return {"query": query, "summary": summary, "results": results}
