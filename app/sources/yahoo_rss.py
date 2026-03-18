import logging
import xml.etree.ElementTree as ET
from datetime import datetime
from email.utils import parsedate_to_datetime

import httpx

from app.sources.base import Article, NewsSource

logger = logging.getLogger(__name__)

YAHOO_RSS_URL = "https://feeds.finance.yahoo.com/rss/2.0/headline"


class YahooFinanceRSSSource(NewsSource):
    async def fetch(self, ticker: str) -> list[Article]:
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    YAHOO_RSS_URL,
                    params={"s": ticker},
                    timeout=10.0,
                )
                response.raise_for_status()
                content = response.text
        except Exception as exc:
            logger.error("YahooFinanceRSSSource fetch failed for ticker %s: %s", ticker, exc)
            return []

        articles: list[Article] = []
        try:
            root = ET.fromstring(content)
            channel = root.find("channel")
            if channel is None:
                return []
            for item in channel.findall("item"):
                try:
                    title_el = item.find("title")
                    link_el = item.find("link")
                    pubdate_el = item.find("pubDate")
                    title = title_el.text or "" if title_el is not None else ""
                    url = link_el.text or "" if link_el is not None else ""
                    pubdate_str = pubdate_el.text or "" if pubdate_el is not None else ""
                    published_at: datetime = parsedate_to_datetime(pubdate_str)
                    articles.append(
                        Article(
                            title=title,
                            url=url,
                            published_at=published_at,
                            source_name="YahooFinanceRSS",
                        )
                    )
                except Exception as exc:
                    logger.warning("Failed to parse Yahoo RSS article: %s", exc)
                    continue
        except Exception as exc:
            logger.error("YahooFinanceRSSSource XML parse failed for ticker %s: %s", ticker, exc)
            return []

        return articles
