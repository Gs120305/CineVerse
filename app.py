import streamlit as st
import pandas as pd
import requests
import pickle

# Page setup
st.set_page_config(
    page_title="CineVerse - Movie Recommender",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom styling
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap');
.stApp {
    background-color: #0f1117;
    color: #ffffff;
    font-family: 'Poppins', sans-serif;
}
#MainMenu {
    visibility: hidden;
}
footer {
    visibility: hidden;
}
.main-title {
    font-size: 64px;
    font-weight: 700;
    text-align: center;
    color: #ffffff;
    margin-top: 10px;
    margin-bottom: 5px;
    letter-spacing: 1px;
}
.subtitle {
    text-align: center;
    font-size: 20px;
    color: #b0b3b8;
    margin-bottom: 40px;
}

.section-title {
    font-size: 28px;
    font-weight: 600;
    margin-top: 20px;
    margin-bottom: 20px;
    color: white;
}



.movie-title {
    text-align: center;
    font-size: 15px;
    font-weight: 600;
    margin-top: 10px;
    color: #ffffff;
}

div.stButton > button {
    width: 100%;
    background: linear-gradient(135deg, #8b5cf6, #6366f1);
    color: white;
    border-radius: 12px;
    border: none;
    height: 3em;
    font-size: 16px;
    font-weight: 600;
    transition: 0.3s ease;
}

div.stButton > button:hover {
    transform: scale(1.02);
    background: linear-gradient(135deg, #7c3aed, #4f46e5);
}

.stSelectbox label,
.stTextInput label {
    color: #ffffff !important;
    font-size: 16px;
    font-weight: 500;
}

section[data-testid="stSidebar"] {
    background-color: #151823;
    border-right: 1px solid rgba(255,255,255,0.05);
}

.sidebar-title {
    font-size: 30px;
    font-weight: 700;
    color: #ffffff;
    text-align: center;
}

.streamlit-expanderHeader {
    color: white !important;
}

.footer {
    text-align: center;
    color: #9ca3af;
    padding: 20px;
    margin-top: 40px;
    font-size: 14px;
}

</style>
""", unsafe_allow_html=True)

# Load dataset
with open('movie_data.pkl', 'rb') as file:
    movies, cosine_sim = pickle.load(file)

# Recommendation logic
def get_recommendations(title, cosine_sim=cosine_sim):

    idx = movies[movies['title'] == title].index[0]

    sim_scores = list(enumerate(cosine_sim[idx]))

    sim_scores = sorted(
        sim_scores,
        key=lambda x: x[1],
        reverse=True
    )[1:11]

    movie_indices = [i[0] for i in sim_scores]

    return movies[['title']].iloc[movie_indices]

# Fetch poster from TMDB
def fetch_poster(movie_title):

    api_key = '7b995d3c6fd91a2284b4ad8cb390c7b8'

    try:

        search_url = f"https://api.themoviedb.org/3/search/movie?api_key={api_key}&query={movie_title}"
        response = requests.get(search_url)
        data = response.json()

        if data['results']:
            poster_path = data['results'][0]['poster_path']
            if poster_path:

                return f"https://image.tmdb.org/t/p/w500{poster_path}"

        return "https://via.placeholder.com/500x750?text=No+Poster"

    except:
        return "https://via.placeholder.com/500x750?text=Error"

# Fetch trailer from TMDB
def fetch_trailer(movie_title):
    api_key = '7b995d3c6fd91a2284b4ad8cb390c7b8'
    try:
        search_url = f"https://api.themoviedb.org/3/search/movie?api_key={api_key}&query={movie_title}"
        response = requests.get(search_url)
        data = response.json()

        if data['results']:
            movie_id = data['results'][0]['id']
            video_url = f"https://api.themoviedb.org/3/movie/{movie_id}/videos?api_key={api_key}"
            video_response = requests.get(video_url)
            video_data = video_response.json()
            results = video_data.get('results')

            if results:
                for video in results:
                    if video['site'] == 'YouTube':
                        trailer_key = video['key']
                        return f"https://www.youtube.com/watch?v={trailer_key}"
        return None

    except:
        return None

# Mood-based movie lists
mood_recommendations = {
    "Happy 😊": ["Toy Story","The Mask","Finding Nemo"],
    "Sad 😢": ["Titanic", "Joker","The Fault in Our Stars"],
    "Romantic ❤️": ["Titanic","La La Land","The Notebook"],
    "Thriller 😈": [ "Inception", "Se7en", "Shutter Island"],
    "Sci-Fi 🚀": ["Interstellar","Avatar","The Matrix"]
}

# Sidebar section
with st.sidebar:
    st.markdown(
        '<div class="sidebar-title">🎥 CineVerse</div>',
        unsafe_allow_html=True
    )
    st.write("---")
    st.info(
        "Discover amazing movies using AI-powered recommendations."
    )

    st.write("### Features")
    st.write("✅ Smart AI Recommendations")
    st.write("✅ Beautiful Posters")
    st.write("✅ Trailer Preview")
    st.write("✅ Mood-Based Movies")
    st.write("✅ Smart Search")
    st.write("✅ Cinematic UI")
    st.write("---")

    st.caption("Built with ❤️ using Streamlit")

# Main heading
st.markdown(
    '<div class="main-title">🎬 CineVerse</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Your Movie Recommender Buddy 🍿</div>',
    unsafe_allow_html=True
)

# Search feature
search_query = st.text_input(
    "🔍 Search Movies"
)

if search_query:

    filtered_movies = movies[
        movies['title'].str.contains(
            search_query,
            case=False,
            na=False
        )
    ]

    st.markdown(
        '<div class="section-title">Search Results</div>',
        unsafe_allow_html=True
    )

    for movie in filtered_movies['title'].head(10):

        st.write("🎬", movie)

# Movie dropdown
selected_movie = st.selectbox(
    "Choose Your Favorite Movie",
    movies['title'].values
)

# Recommendation button
if st.button('✨ Show Recommendations'):

    with st.spinner('Finding amazing movies for you... 🍿'):
        recommendations = get_recommendations(selected_movie)

    st.markdown(
        '<div class="section-title">🎯 Recommended For You</div>',
        unsafe_allow_html=True
    )

    for i in range(0, 10, 5):
        cols = st.columns(5)
        for col, j in zip(cols, range(i, i + 5)):
            if j < len(recommendations):
                movie_title = recommendations.iloc[j]['title']
                poster_url = fetch_poster(movie_title)
                trailer_url = fetch_trailer(movie_title)

                with col:
                    st.markdown(
                        '<div class="movie-card">',
                        unsafe_allow_html=True
                    )
                    st.image(
                        poster_url,
                        use_container_width=True
                    )

                    st.markdown(
                        f'<div class="movie-title">{movie_title}</div>',
                        unsafe_allow_html=True
                    )

                    if trailer_url:

                        with st.expander("▶ Watch Trailer"):

                            st.video(trailer_url)

                    st.markdown(
                        '</div>',
                        unsafe_allow_html=True
                    )

# Mood selector
selected_mood = st.selectbox(
    "Select Your Mood 🎭",
    list(mood_recommendations.keys())
)

# Mood recommendation button
if st.button("🎭 Recommend By Mood"):

    mood_movies = mood_recommendations[selected_mood]

    st.markdown(
        f'<div class="section-title">Movies for {selected_mood}</div>',
        unsafe_allow_html=True
    )

    cols = st.columns(3)

    for col, movie in zip(cols, mood_movies):
        poster = fetch_poster(movie)
        trailer_url = fetch_trailer(movie)

        with col:
            st.image(
                poster,
                use_container_width=True
            )

            st.markdown(
                f'<div class="movie-title">{movie}</div>',
                unsafe_allow_html=True
            )

            if trailer_url:

                with st.expander("▶ Watch Trailer"):

                    st.video(trailer_url)

# Footer
st.markdown(
    """
    <div class='footer'>
        Built with 🎬 AI • Streamlit • Machine Learning
    </div>
    """,
    unsafe_allow_html=True
)