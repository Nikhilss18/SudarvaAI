
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

analyzer = SentimentIntensityAnalyzer()


def analyze_sentiment(message):

    if not isinstance(message, str) or not message.strip():
        raise ValueError("Customer message cannot be empty.")

    scores = analyzer.polarity_scores(message)

    compound = scores["compound"]

    if compound >= 0.05:
        sentiment = "positive"

    elif compound <= -0.05:
        sentiment = "negative"

    else:
        sentiment = "neutral"

    return {
        "sentiment": sentiment,
        "positive_score": round(scores["pos"], 4),
        "negative_score": round(scores["neg"], 4),
        "neutral_score": round(scores["neu"], 4),
        "compound_score": round(compound, 4)
    }


if __name__ == "__main__":

    test_messages = [
        "Thank you! Your support was excellent.",
        "My order has not arrived and I am very disappointed.",
        "I want to know the status of my order.",
        "This is the worst customer service experience."
    ]

    for message in test_messages:

        result = analyze_sentiment(message)

        print("\nCustomer:", message)
        print("Sentiment:", result["sentiment"])
        print("Scores:", result)
