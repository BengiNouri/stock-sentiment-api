from pydantic import BaseModel

from app.sentiment import ScoredArticle, SentimentLabel


class SentimentResult(BaseModel):
    ticker: str
    sentiment: SentimentLabel
    score: float
    confidence: float
    low_data: bool
    article_count: int
    headlines: list[ScoredArticle]


def aggregate(ticker: str, scored_articles: list[ScoredArticle]) -> SentimentResult:
    article_count = len(scored_articles)
    low_data = article_count < 3

    if article_count == 0:
        return SentimentResult(
            ticker=ticker,
            sentiment="neutral",
            score=0.0,
            confidence=0.0,
            low_data=low_data,
            article_count=0,
            headlines=[],
        )

    # Weighted average: weight by confidence
    total_weight = sum(a.confidence for a in scored_articles)
    if total_weight == 0.0:
        overall_score = 0.0
    else:
        overall_score = sum(a.score * a.confidence for a in scored_articles) / total_weight

    overall_confidence = sum(a.confidence for a in scored_articles) / article_count

    if overall_score > 0.05:
        overall_sentiment: SentimentLabel = "positive"
    elif overall_score < -0.05:
        overall_sentiment = "negative"
    else:
        overall_sentiment = "neutral"

    headlines = sorted(scored_articles, key=lambda a: a.score, reverse=True)

    return SentimentResult(
        ticker=ticker,
        sentiment=overall_sentiment,
        score=overall_score,
        confidence=overall_confidence,
        low_data=low_data,
        article_count=article_count,
        headlines=headlines,
    )
