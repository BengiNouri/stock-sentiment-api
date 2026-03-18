import logging
import os
from datetime import datetime

import httpx

from app.sources.base import Article, NewsSource

logger = logging.getLogger(__name__)

NEWSAPI_URL = "https://newsapi.org/v2/everything"


class NewsAPISource(NewsSource):
    def __init__(self) -> None:
        api_key = os.environ.get("NEWSAPI_KEY")
        if not api_key:
            raise ValueError("NEWSAPI_KEY environment variable is not set")
        self._api_key = api_key

    async def fetch(self, ticker: str) -> list[Article]:
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    NEWSAPI_URL,
                    params={"q": ticker, "apiKey": self._api_key, "language": "en"},
                    timeout=10.0,
                )
                response.raise_for_status()
                data = response.json()
        except Exception as exc:
            logger.error("NewsAPISource fetch failed for ticker %s: %s", ticker, exc)
            return []

        articles: list[Article] = []
        for item in data.get("articles", []):
            try:
                published_raw = item.get("publishedAt") or ""
                published_at = datetime.fromisoformat(
                    published_raw.replace("Z", "+00:00")
                )
                articles.append(
                    Article(
                        title=item.get("title") or "",
                        url=item.get("url") or "",
                        published_at=published_at,
                        source_name="NewsAPI",
                    )
                )
            except Exception as exc:
                logger.warning("Failed to parse NewsAPI article: %s", exc)
                continue

        return articles
