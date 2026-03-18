from abc import ABC, abstractmethod
from datetime import datetime

from pydantic import BaseModel


class Article(BaseModel):
    title: str
    url: str
    published_at: datetime
    source_name: str


class NewsSource(ABC):
    @abstractmethod
    async def fetch(self, ticker: str) -> list[Article]:
        ...
