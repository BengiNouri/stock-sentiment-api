import logging
from typing import Literal

from pydantic import BaseModel

from app.sources.base import Article

logger = logging.getLogger(__name__)

SentimentLabel = Literal["positive", "neutral", "negative"]


class ScoredArticle(Article):
    sentiment: SentimentLabel
    score: float
    confidence: float


class SentimentAnalyzer:
    def __init__(self) -> None:
        self._use_finbert = False
        self._finbert_pipeline = None
        self._vader = None

        try:
            from transformers import pipeline  # type: ignore[import-untyped]

            self._finbert_pipeline = pipeline(  # pyright: ignore[reportCallIssue, reportArgumentType]
                "sentiment-analysis",  # pyright: ignore[reportArgumentType]
                model="ProsusAI/finbert",
                truncation=True,
                max_length=512,
            )
            self._use_finbert = True
            logger.info("FinBERT loaded successfully")
        except Exception as exc:
            logger.warning("FinBERT failed to load (%s); falling back to VADER", exc)
            try:
                from vaderSentiment.vaderSentiment import (  # type: ignore[import-untyped]
                    SentimentIntensityAnalyzer,
                )

                self._vader = SentimentIntensityAnalyzer()
                logger.info("VADER loaded successfully")
            except Exception as vader_exc:
                logger.error("VADER also failed to load: %s", vader_exc)

    def score(self, article: Article) -> ScoredArticle:
        text = article.title

        if self._use_finbert and self._finbert_pipeline is not None:
            return self._score_finbert(article, text)
        elif self._vader is not None:
            return self._score_vader(article, text)
        else:
            # No analyzer available — return neutral with zero score
            return ScoredArticle(
                **article.model_dump(),
                sentiment="neutral",
                score=0.0,
                confidence=0.0,
            )

    def _score_finbert(self, article: Article, text: str) -> ScoredArticle:
        result = self._finbert_pipeline(text)  # type: ignore[misc]
        label: str = result[0]["label"].lower()
        confidence: float = float(result[0]["score"])

        if label == "positive":
            sentiment: SentimentLabel = "positive"
            score = confidence
        elif label == "negative":
            sentiment = "negative"
            score = -confidence
        else:
            sentiment = "neutral"
            score = 0.0

        return ScoredArticle(
            **article.model_dump(),
            sentiment=sentiment,
            score=score,
            confidence=confidence,
        )

    def _score_vader(self, article: Article, text: str) -> ScoredArticle:
        scores = self._vader.polarity_scores(text)  # type: ignore[union-attr]
        compound: float = float(scores["compound"])

        if compound > 0.05:
            sentiment: SentimentLabel = "positive"
        elif compound < -0.05:
            sentiment = "negative"
        else:
            sentiment = "neutral"

        # Confidence: absolute value of compound (0 to 1)
        confidence = abs(compound)

        return ScoredArticle(
            **article.model_dump(),
            sentiment=sentiment,
            score=compound,
            confidence=confidence,
        )
