import asyncio
import logging

from app.config import get_sources
from app.sources.base import Article, NewsSource

logger = logging.getLogger(__name__)

MAX_ARTICLES = 10


async def fetch_articles(ticker: str) -> list[Article]:
    sources = get_sources()

    async def safe_fetch(source: NewsSource) -> list[Article]:
        try:
            return await source.fetch(ticker)
        except Exception as exc:
            logger.error("Source %s failed for ticker %s: %s", type(source).__name__, ticker, exc)
            return []

    results = await asyncio.gather(*[safe_fetch(source) for source in sources])

    seen_urls: set[str] = set()
    merged: list[Article] = []
    for batch in results:
        for article in batch:
            if article.url not in seen_urls:
                seen_urls.add(article.url)
                merged.append(article)

    merged.sort(key=lambda a: a.published_at, reverse=True)
    return merged[:MAX_ARTICLES]
