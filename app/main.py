import logging
import re
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, HTTPException, Query

from app.aggregator import SentimentResult, aggregate
from app.fetcher import fetch_articles
from app.sentiment import SentimentAnalyzer

logger = logging.getLogger(__name__)

_analyzer: SentimentAnalyzer | None = None

TICKER_PATTERN = re.compile(r"^[A-Za-z0-9]{1,10}$")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    global _analyzer
    logger.info("Loading SentimentAnalyzer...")
    _analyzer = SentimentAnalyzer()
    logger.info("SentimentAnalyzer ready")
    yield
    _analyzer = None


app = FastAPI(lifespan=lifespan)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/sentiment", response_model=SentimentResult)
async def get_sentiment(
    ticker: str = Query(..., description="Stock ticker symbol"),
) -> SentimentResult:
    if not ticker or not TICKER_PATTERN.match(ticker):
        raise HTTPException(
            status_code=400,
            detail="Invalid ticker: must be 1-10 alphanumeric characters",
        )

    articles = await fetch_articles(ticker.upper())

    if not articles:
        raise HTTPException(
            status_code=503,
            detail="No articles available from any news source",
        )

    assert _analyzer is not None
    scored = [_analyzer.score(article) for article in articles]
    return aggregate(ticker.upper(), scored)
