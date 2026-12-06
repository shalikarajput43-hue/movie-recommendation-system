import random
import json
from pathlib import Path
from recommendation_engine import recommend_hybrid
import streamlit as st
import pandas as pd

# Original movie database from the Google Colab project
movie_db = {'Action🕸️': ['First Blood', 'Jawan', 'Gangs of Wasseypur', 'The Dark Knight', 'Terminator 2', 'Die Hard', 'The Matrix', 'Dhoom 2', 'Sholay', 'Gladiator', 'Inception', 'True Lies', 'Dhurandhar', 'The Boys', 'Apex', 'Man on Fire', 'Star Wars', 'Captain America : The Winter Soldier', 'Supercop', 'Star Wars', 'Mermaid', 'Marty Supreme', 'Scarlet', 'Revenge', 'Off The Grid', 'Power', 'GOAT', 'Mardaani 3', ' The Bluff', 'Lee'], 'Comedy😂': ['Hera Pheri', 'Andaz Apna Apna', '3  Idiot', 'Chup Chup Ke', 'Dhamaal', 'The Hangover', 'Step Brothers', 'Booksmart', 'Palm springs', 'Daadi Ki Shaadi', 'Toaster', 'Kis Kis Ko Pyaar Karu 2', 'De De Pyaar De', 'Ishq Vishk Rebound', 'Bhool Chuuk Maaf', 'Loveyapa', 'Dhoom Dhaam', 'Mrs', 'Happy Ending', 'Pati Patni Aur Woh', 'Befikre', 'Lapataa Ladies', 'Murder Mubarak', 'Dry Day', 'Kho Gaye Hum Kaha', 'The Archives', 'Hunter', 'Dunki', 'Hasee Toh Phasee', 'Dawaat-e-ishq'], 'Drama🎭': ['The Shawshank Redemption', 'Forrest Gump', 'The Green Mile', "Schindler's List", 'A Beautiful Mind', 'Good Will Hunting', 'The Pursuit of Happyness', 'Dead Poets Society', 'The Pianist', '12 Years a Slave', 'Moonlight', 'Manchester by the Sea', 'Marriage Story', 'The Social Network', 'Whiplash', 'There Will Be Blood', 'The Godfather', 'The Godfather Part II', 'Fight Club', 'American Beauty', 'The Curious Case of Benjamin Button', 'Room', 'Lion', 'Her', 'The Father', 'Nomadland', 'Revolutionary Road', 'The Revenant', 'Spotlight', "The King's Speech"], 'Sci-Fi🔭': ['2001: A Space Odyssey', 'Blade Runner', 'Blade Runner 2049', 'Interstellar', 'Inception', 'The Matrix', 'The Matrix Reloaded', 'The Matrix Revolutions', 'Arrival', 'Dune', 'Dune: Part Two', 'Star Wars: Episode IV - A New Hope', 'Star Wars: Episode V - The Empire Strikes Back', 'Alien', 'Aliens', 'Predator', 'Terminator 2: Judgment Day', 'The Terminator', 'Ex Machina', 'Annihilation', 'Moon', 'District 9', 'Edge of Tomorrow', 'Children of Men', 'Gattaca', 'E.T. the Extra-Terrestrial', 'Close Encounters of the Third Kind', 'The Fifth Element', 'Avatar', 'Avatar: The Way of Water'], 'Horror🧟\u200d♀️': ['The Exorcist', 'The Shining', 'Halloween', 'A Nightmare on Elm Street', 'Friday the 13th', 'Scream', 'The Texas Chain Saw Massacre', 'Psycho', "Rosemary's Baby", 'The Omen', 'Hereditary', 'Midsommar', 'The Conjuring', 'The Conjuring 2', 'Insidious', 'Sinister', 'It', 'It Chapter Two', 'Get Out', 'Us', 'The Babadook', 'The Ring', 'The Grudge', 'Paranormal Activity', 'The Blair Witch Project', 'Saw', '28 Days Later', 'Train to Busan', 'The Witch', 'Talk to Me']}

DATA_FILE = Path("movie_database.json")

def load_movies():
    if DATA_FILE.exists():
        try:
            saved = json.loads(DATA_FILE.read_text(encoding="utf-8"))
            for genre, movies in saved.items():
                movie_db.setdefault(genre, [])
                for movie in movies:
                    if movie not in movie_db[genre]:
                        movie_db[genre].append(movie)
        except (json.JSONDecodeError, OSError):
            st.warning("Saved movie data could not be read. Using the original collection.")

def save_movies():
    DATA_FILE.write_text(json.dumps(movie_db, ensure_ascii=False, indent=4), encoding="utf-8")

st.set_page_config(page_title="Movie Recommendation System", page_icon="🎬", layout="wide")
load_movies()
# Custom Pink and Blue Theme
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #10172a, #211a38, #172b45);
    color: #ffffff;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #252344, #172b45);
}

h1 {
    color: #ffb6d9 !important;
    font-weight: 800;
}

h2, h3 {
    color: #a9c9ff !important;
}

.stButton > button {
    background: linear-gradient(90deg, #ed8fc5, #829fff);
    color: white;
    border: none;
    border-radius: 12px;
    padding: 10px 22px;
    font-weight: bold;
}

.stButton > button:hover {
    background: linear-gradient(90deg, #829fff, #ed8fc5);
    color: white;
    border: 1px solid white;
}

div[data-testid="stMetric"] {
    background: #292746;
    padding: 18px;
    border-radius: 15px;
    border: 1px solid #a78bfa;
}

input, textarea {
    border-radius: 10px !important;
}

div[data-baseweb="tab"] {
    color: #ffb6d9;
}
</style>
""", unsafe_allow_html=True)

st.title("🎬 Movie Recommendation System")
st.markdown("## 📊 Movie Dashboard")

col1, col2, col3 = st.columns(3)

total_movies = sum(len(movies) for movies in movie_db.values())
total_genres = len(movie_db)

with col1:
    st.metric("🎬 Total Movies", total_movies)

with col2:
    st.metric("🎭 Total Genres", total_genres)

with col3:
    st.metric("⭐ Recommendation System", "Hybrid")
    st.markdown("### 🎭 Movie Collection by Genre")

genre_colors = [
    "#263D68", "#713E70", "#345C70",
    "#594C83", "#854B75"
]

genre_emojis = {
    "Action": "⚡",
    "Comedy": "😂",
    "Drama": "🎭",
    "Sci-Fi": "🚀",
    "Horror": "👻"
}

genre_items = list(movie_db.items())

for start in range(0, len(genre_items), 2):
    cols = st.columns(2)

    for col, (genre, movies) in zip(cols, genre_items[start:start + 2]):
        color = genre_colors[start % len(genre_colors)]
        emoji = genre_emojis.get(genre, "🎬")

        with col:
            st.markdown(
                f"""
                <div style="
                    background: {color};
                    padding: 22px;
                    border-radius: 15px;
                    margin-bottom: 15px;
                    border: 1px solid #A9B9FF;
                ">
                    <h2 style="color: white; margin: 0;">
                        {len(movies)}
                    </h2>
                    <h4 style="color: white; margin: 5px 0;">
                        {emoji} {genre}
                    </h4>
                    <p style="color: #E5E9FF; margin: 0;">
                        Movies available
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )
st.write("Get genre-based movie suggestions, add movies, and search your collection.")

tab1, tab2, tab3 = st.tabs(["🍿 Recommendations", "➕ Add a Movie", "🔎 Search"])

with tab1:
    st.subheader("Get Personalized Movie Recommendations")

    st.write("Tell us your preferences to discover movies you may enjoy!")

    favorite_movie = st.selectbox(
        "Choose a movie you liked",
        ["None"] + [movie for movies in movie_db.values() for movie in movies]
    )

    preferred_genres = st.multiselect(
        "Choose your favourite genres",
        list(movie_db.keys())
    )

    st.markdown("### Rate movies you have watched")

    ratings = {}

    rating_movies = st.multiselect(
        "Select movies you want to rate",
        [movie for movies in movie_db.values() for movie in movies]
    )

    for movie in rating_movies:
        ratings[movie] = st.slider(
            f"How much did you like {movie}?",
            min_value=1,
            max_value=5,
            value=3,
            key=f"rating_{movie}"
        )

    count = st.number_input(
        "Number of recommendations",
        min_value=1,
        max_value=20,
        value=5
    )

    if st.button("Get My Recommendations", type="primary"):
        results = recommend_hybrid(
            movie_db=movie_db,
            ratings=ratings,
            favorite_movie=None if favorite_movie == "None" else favorite_movie,
            preferred_genres=preferred_genres,
            number=int(count)
        )

        if results.empty:
            st.warning("No recommendations available. Try different preferences.")
        else:
            st.success("Your personalized recommendations are ready!")

            for number, (_, movie) in enumerate(results.iterrows(), 1):
                score = float(movie["hybrid_score"])

                with st.container(border=True):
                    st.markdown(f"### 🎬 {number}. {movie['title']}")
                    st.write(f"**Genre:** {movie['genre']}")
                    st.write(f"**Match Score:** {score * 100:.1f}%")
                    st.progress(max(0.0, min(1.0, score)))

                    if favorite_movie != "None" and movie["content_score"] > 0:
                        st.caption(
                            "Recommended because it shares content similarities with your favourite movie."
                        )
                    elif movie["genre"] in preferred_genres:
                        st.caption(
                            "Recommended because it matches your favourite genre."
                        )
                    else:
                        st.caption(
                            "Recommended using your movie rating preferences."
                        )

            

with tab2:
    st.subheader("🎬 Add a New Movie")
    st.write("Expand your movie collection by adding your favourite movies!")

    with st.container(border=True):
        choice = st.radio(
            "Choose Genre Option",
            ["Choose Existing Genre", "Create New Genre"],
            horizontal=True
        )

        if choice == "Choose Existing Genre":
            genre_to_add = st.selectbox(
                "Select Movie Genre",
                list(movie_db.keys()),
                key="add_existing"
            )
        else:
            genre_to_add = st.text_input(
                "Enter New Genre Name",
                placeholder="Example: Romance"
            )

        title_to_add = st.text_input(
            "Enter Movie Title",
            placeholder="Example: Titanic"
        )

        if st.button("➕ Add Movie", type="primary"):
            genre_clean = genre_to_add.strip()
            title_clean = title_to_add.strip()

            if not genre_clean or not title_clean:
                st.error("Please enter both genre and movie title.")

            elif title_clean.casefold() in [
                m.casefold() for m in movie_db.get(genre_clean, [])
            ]:
                st.warning("This movie already exists in this genre.")

            else:
                movie_db.setdefault(genre_clean, []).append(title_clean)
                save_movies()
                st.success(f"🎉 '{title_clean}' successfully added to {genre_clean}!")
                st.balloons()

with tab3:
    st.subheader("🔍 Search the Movie Collection")
    st.write("Find your favourite movie from our collection.")

    query = st.text_input(
        "Enter movie title",
        placeholder="Example: Inception"
    )

    if st.button("🔎 Search Movie", type="primary"):
        term = query.strip().casefold()

        if not term:
            st.warning("Please enter a movie title.")

        else:
            found = [
                (movie, genre)
                for genre, movies in movie_db.items()
                for movie in movies
                if term in movie.casefold()
            ]

            if found:
                st.success(f"🎉 Found {len(found)} matching movie(s)!")

                for number, (movie, genre) in enumerate(found, 1):
                    with st.container(border=True):
                        st.markdown(f"### 🎬 {number}. {movie}")
                        st.write(f"**Genre:** {genre}")
                        st.caption("Available in your movie collection.")

            else:
                st.info("😔 Movie not found. Try another title.")

with st.sidebar:
    st.header("📚 Movie Collection")

    total_movies = sum(len(items) for items in movie_db.values())

    st.metric("🎭 Genres", len(movie_db))
    st.metric("🎬 Total Movies", total_movies)

    st.markdown("---")
    st.subheader("Browse by Genre")

    for genre, movies in movie_db.items():
        with st.expander(f"🎞️ {genre} ({len(movies)})"):
            for movie in movies:
                st.write(f"• {movie}")
