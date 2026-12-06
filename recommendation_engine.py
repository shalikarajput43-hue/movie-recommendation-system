import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def create_movie_catalog(movie_db):
    """Convert the existing movie dictionary into a movie catalogue."""

    records = []

    for genre, movies in movie_db.items():
        for movie in movies:
            records.append({
                "title": movie.strip(),
                "genre": genre
            })

    df = pd.DataFrame(records)
    df = df.drop_duplicates(subset=["title"])
    df = df.reset_index(drop=True)

    return df


def recommend_hybrid(
    movie_db,
    ratings,
    favorite_movie=None,
    preferred_genres=None,
    number=5
):
    """Generate recommendations using content and rating preferences."""

    df = create_movie_catalog(movie_db)

    if df.empty:
        return pd.DataFrame()

    if preferred_genres is None:
        preferred_genres = []

    # Create text features from movie title and genre
    df["features"] = (
        df["title"] + " " +
        df["genre"].str.replace(r"[^\w\s]", "", regex=True)
    )

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2)
    )

    tfidf_matrix = vectorizer.fit_transform(df["features"])

    similarity_matrix = cosine_similarity(tfidf_matrix)

    # Content-based similarity score
    content_scores = [0.0] * len(df)

    if favorite_movie:
        matches = df.index[
            df["title"].str.casefold() ==
            favorite_movie.casefold()
        ].tolist()

        if matches:
            seed_index = matches[0]
            content_scores = similarity_matrix[seed_index].tolist()

    # Rating-based user preference score
    rating_scores = [0.5] * len(df)

    if ratings:
        normalized_ratings = {}

        for title, rating in ratings.items():
            try:
                normalized_ratings[title.casefold()] = (
                    float(rating) - 1
                ) / 4
            except (ValueError, TypeError):
                continue

        genre_ratings = {}

        for _, row in df.iterrows():
            key = row["title"].casefold()

            if key in normalized_ratings:
                genre_ratings.setdefault(
                    row["genre"], []
                ).append(normalized_ratings[key])

        for index, row in df.iterrows():
            values = genre_ratings.get(row["genre"], [])

            if values:
                rating_scores[index] = sum(values) / len(values)

    # Preferred genres contribute to user preference
    for index, row in df.iterrows():
        if row["genre"] in preferred_genres:
            rating_scores[index] = max(
                rating_scores[index], 0.8
            )

    # Hybrid score
    df["content_score"] = content_scores
    df["rating_score"] = rating_scores

    df["hybrid_score"] = (
        0.7 * df["content_score"] +
        0.3 * df["rating_score"]
    )

    # Do not recommend a movie already rated
    rated_titles = {
        title.casefold() for title in ratings
    }

    if favorite_movie:
        rated_titles.add(favorite_movie.casefold())

    recommendations = df[
        ~df["title"].str.casefold().isin(rated_titles)
    ].copy()

    recommendations = recommendations.sort_values(
        by="hybrid_score",
        ascending=False
    )

    return recommendations.head(number)[
        ["title", "genre", "content_score",
         "rating_score", "hybrid_score"]
    ]