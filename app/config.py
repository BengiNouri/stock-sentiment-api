from app.sources.base import NewsSource
from app.sources.newsapi import NewsAPISource
from app.sources.yahoo_rss import YahooFinanceRSSSource


def get_sources() -> list[NewsSource]:
    sources: list[NewsSource] = []
    try:
        sources.append(NewsAPISource())
    except ValueError:
        pass
    sources.append(YahooFinanceRSSSource())
    return sources
