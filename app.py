import os
import requests
import streamlit as st

# =============================
# CONFIG
# =============================
API_BASE = os.environ.get("API_BASE", "http://127.0.0.1:8000")
TMDB_IMG = "https://image.tmdb.org/t/p/w500"

# Hide sidebar by default for a true "web app" feel
st.set_page_config(page_title="StreamFlix", page_icon="🍿", layout="wide", initial_sidebar_state="collapsed")

# =============================
# STYLES (Ultra-Modern OTT UI + Animations)
# =============================
st.markdown(
    """
<style>
/* Core Dark Theme */
.stApp {
    background-color: #141414; /* Netflix dark */
    color: #ffffff;
}

/* Hide Streamlit default headers & footers */
header {visibility: hidden;}
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}

/* Full bleed container with padding */
.block-container { 
    padding-top: 1rem !important; 
    padding-bottom: 2rem !important; 
    padding-left: 4% !important;
    padding-right: 4% !important;
    max-width: 100% !important;
    animation: fadeIn 0.8s ease-out; /* Page load animation */
}

/* Typography */
h1, h2, h3, h4, h5, h6 {
    font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
    color: #ffffff !important;
    font-weight: 700 !important;
}

/* --- ANIMATIONS --- */
@keyframes fadeIn {
    0% { opacity: 0; transform: translateY(20px); }
    100% { opacity: 1; transform: translateY(0); }
}

/* --- CUSTOM NETFLIX-STYLE LOADER --- */
.custom-loader-wrapper {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    height: 40vh;
    width: 100%;
}
.custom-loader {
    width: 60px;
    height: 60px;
    border: 4px solid rgba(229, 9, 20, 0.2);
    border-top: 4px solid #E50914; /* Netflix Red */
    border-radius: 50%;
    animation: spinLoader 1s linear infinite;
    margin-bottom: 20px;
}
.custom-loader-text {
    color: #a3a3a3;
    font-size: 1.2rem;
    font-weight: 500;
    letter-spacing: 1.5px;
    animation: pulseText 1.5s infinite;
}
@keyframes spinLoader { 
    0% { transform: rotate(0deg); } 
    100% { transform: rotate(360deg); } 
}
@keyframes pulseText { 
    0% { opacity: 0.6; } 
    50% { opacity: 1; } 
    100% { opacity: 0.6; } 
}

/* OTT Navigation Header */
.ott-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 10px 0px 25px 0px;
    border-bottom: 1px solid rgba(255,255,255,0.05);
    margin-bottom: 25px;
}
.ott-logo {
    font-size: 32px;
    font-weight: 900;
    color: #E50914;
    letter-spacing: 2px;
    margin: 0;
    text-shadow: 2px 2px 4px rgba(0,0,0,0.5);
}

/* Poster Hover Animations (Cinematic) */
div[data-testid="stImage"] {
    transition: transform 0.4s cubic-bezier(0.25, 0.46, 0.45, 0.94), box-shadow 0.4s ease;
    border-radius: 8px;
    overflow: hidden;
    cursor: pointer;
}
div[data-testid="stImage"]:hover {
    transform: scale(1.1) translateY(-5px);
    box-shadow: 0 15px 30px rgba(229, 9, 20, 0.2), 0 10px 10px rgba(0,0,0,0.8);
    z-index: 10;
}

/* Title under posters */
.movie-title { 
    font-size: 0.95rem; 
    font-weight: 600;
    color: #e5e5e5;
    margin-top: 10px;
    margin-bottom: 4px;
    line-height: 1.3rem;
    height: 2.6rem;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
    transition: color 0.3s ease;
}
.movie-title:hover {
    color: #ffffff;
}

/* Sleek Streamlit Action Buttons */
.stButton > button {
    background-color: rgba(43, 43, 43, 0.8) !important;
    color: white !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 6px !important;
    font-weight: 600 !important;
    padding: 0.4rem 1rem !important;
    transition: all 0.3s ease !important;
    width: 100%;
}
.stButton > button:hover {
    background-color: #E50914 !important; 
    border-color: #E50914 !important;
    color: white !important;
    transform: scale(1.05);
    box-shadow: 0 4px 15px rgba(229, 9, 20, 0.4);
}

/* Special styling for the 'Back' button */
.back-btn .stButton > button {
    background-color: transparent !important;
    border: 1px solid rgba(255,255,255,0.3) !important;
    width: auto;
    font-size: 0.9rem !important;
}
.back-btn .stButton > button:hover {
    background-color: white !important;
    color: #141414 !important;
    transform: translateX(-5px);
}

/* Text Inputs (Search Bar) */
.stTextInput > div > div > input {
    background-color: rgba(20, 20, 20, 0.8) !important;
    color: white !important;
    border: 1px solid rgba(255, 255, 255, 0.15) !important;
    border-radius: 8px !important;
    padding: 15px 25px !important;
    font-size: 1.15rem !important;
    transition: all 0.3s ease;
}
.stTextInput > div > div > input:focus {
    border-color: #E50914 !important;
    box-shadow: 0 0 15px rgba(229, 9, 20, 0.3) !important;
    background-color: rgba(0, 0, 0, 0.9) !important;
}

/* Custom Hero Buttons */
.hero-btn-play {
    background-color: white; 
    color: black; 
    border: none; 
    padding: 12px 35px; 
    font-size: 1.1rem; 
    font-weight: bold; 
    border-radius: 4px; 
    cursor: pointer; 
    margin-top: 15px; 
    margin-right: 15px;
    transition: all 0.2s ease;
}
.hero-btn-play:hover {
    background-color: #e6e6e6;
    transform: scale(1.05);
}
.hero-btn-list {
    background-color: rgba(109,109,110,0.7); 
    color: white; 
    border: none; 
    padding: 12px 35px; 
    font-size: 1.1rem; 
    font-weight: bold; 
    border-radius: 4px; 
    cursor: pointer; 
    margin-top: 15px;
    transition: all 0.2s ease;
}
.hero-btn-list:hover {
    background-color: rgba(109,109,110,0.9);
    transform: scale(1.05);
}

/* Radio buttons matching OTT tabs */
div[role="radiogroup"] { gap: 20px; }
div[role="radiogroup"] label {
    background: transparent !important;
    border: 1px solid rgba(255,255,255,0.2);
    padding: 10px 20px;
    border-radius: 30px;
    cursor: pointer;
    transition: all 0.3s;
}
div[role="radiogroup"] label:hover {
    background: rgba(255,255,255,0.1) !important;
    border-color: white;
}

/* OTT Footer */
.ott-footer {
    text-align: center;
    padding: 40px 0;
    margin-top: 60px;
    border-top: 1px solid rgba(255,255,255,0.05);
    color: #555;
    font-size: 0.85rem;
}
</style>
""",
    unsafe_allow_html=True,
)

# =============================
# HELPER: Custom Loading UI
# =============================
def render_loader(text="Fetching Data..."):
    return f"""
    <div class="custom-loader-wrapper">
        <div class="custom-loader"></div>
        <div class="custom-loader-text">{text}</div>
    </div>
    """

# =============================
# STATE + ROUTING
# =============================
if "view" not in st.session_state:
    st.session_state.view = "home"
if "selected_tmdb_id" not in st.session_state:
    st.session_state.selected_tmdb_id = None

qp_view = st.query_params.get("view")
qp_id = st.query_params.get("id")
if qp_view in ("home", "details"):
    st.session_state.view = qp_view
if qp_id:
    try:
        st.session_state.selected_tmdb_id = int(qp_id)
        st.session_state.view = "details"
    except:
        pass

def goto_home():
    st.session_state.view = "home"
    st.query_params["view"] = "home"
    if "id" in st.query_params:
        del st.query_params["id"]
    st.rerun()

def goto_details(tmdb_id: int):
    st.session_state.view = "details"
    st.session_state.selected_tmdb_id = int(tmdb_id)
    st.query_params["view"] = "details"
    st.query_params["id"] = str(int(tmdb_id))
    st.rerun()

# =============================
# API HELPERS
# =============================
@st.cache_data(ttl=30, show_spinner=False)
def api_get_json(path: str, params: dict | None = None):
    try:
        r = requests.get(f"{API_BASE}{path}", params=params, timeout=25)
        if r.status_code >= 400:
            return None, f"HTTP {r.status_code}: {r.text[:300]}"
        return r.json(), None
    except Exception as e:
        return None, f"Request failed: {e}"

def poster_grid(cards, cols=6, key_prefix="grid"):
    if not cards:
        st.info("No titles found for this category.")
        return

    rows = (len(cards) + cols - 1) // cols
    idx = 0
    for r in range(rows):
        colset = st.columns(cols, gap="small")
        for c in range(cols):
            if idx >= len(cards):
                break
            m = cards[idx]
            idx += 1

            tmdb_id = m.get("tmdb_id")
            title = m.get("title", "Untitled")
            poster = m.get("poster_url")

            with colset[c]:
                if poster:
                    st.image(poster, use_container_width=True)
                else:
                    st.markdown(
                        "<div style='aspect-ratio:2/3; display:flex; align-items:center; justify-content:center; background:#222; border-radius:8px; color:#555; font-size:0.9rem;'>No Image</div>",
                        unsafe_allow_html=True
                    )

                st.markdown(f"<div class='movie-title'>{title}</div>", unsafe_allow_html=True)
                
                if st.button("Details", key=f"{key_prefix}_{r}_{c}_{idx}_{tmdb_id}"):
                    if tmdb_id:
                        goto_details(tmdb_id)
        st.write("") 

def to_cards_from_tfidf_items(tfidf_items):
    cards = []
    for x in tfidf_items or []:
        tmdb = x.get("tmdb", x) if isinstance(x, dict) else x
        
        tmdb_id = tmdb.get("tmdb_id") if isinstance(tmdb, dict) else x.get("tmdb_id") or x.get("id")
        title = tmdb.get("title") if isinstance(tmdb, dict) else x.get("title") or "Untitled"
        poster_url = tmdb.get("poster_url") if isinstance(tmdb, dict) else x.get("poster_url")

        if tmdb_id:
            cards.append({
                "tmdb_id": tmdb_id,
                "title": title,
                "poster_url": poster_url,
            })
    return cards

def parse_tmdb_search_to_cards(data, keyword: str, limit: int = 24):
    keyword_l = keyword.strip().lower()
    if isinstance(data, dict) and "results" in data:
        raw = data.get("results") or []
        raw_items = []
        for m in raw:
            title = (m.get("title") or "").strip()
            tmdb_id = m.get("id")
            poster_path = m.get("poster_path")
            if not title or not tmdb_id: continue
            raw_items.append({
                "tmdb_id": int(tmdb_id),
                "title": title,
                "poster_url": f"{TMDB_IMG}{poster_path}" if poster_path else None,
                "release_date": m.get("release_date", ""),
            })
    elif isinstance(data, list):
        raw_items = []
        for m in data:
            tmdb_id = m.get("tmdb_id") or m.get("id")
            title = (m.get("title") or "").strip()
            poster_url = m.get("poster_url")
            if not title or not tmdb_id: continue
            raw_items.append({
                "tmdb_id": int(tmdb_id),
                "title": title,
                "poster_url": poster_url,
                "release_date": m.get("release_date", ""),
            })
    else:
        return [], []

    matched = [x for x in raw_items if keyword_l in x["title"].lower()]
    final_list = matched if matched else raw_items
    cards = [{"tmdb_id": x["tmdb_id"], "title": x["title"], "poster_url": x["poster_url"]} for x in final_list[:limit]]
    return cards

# ==========================================================
# CUSTOM TOP HEADER
# ==========================================================
st.markdown(
    """
    <div class="ott-header">
        <h1 class="ott-logo">STREAMFLIX</h1>
    </div>
    """,
    unsafe_allow_html=True
)

# ==========================================================
# VIEW: HOME
# ==========================================================
if st.session_state.view == "home":
    
    typed = st.text_input("🔍 What do you want to watch?", placeholder="Search movies, shows, genres...")
    
    # SEARCH MODE
    if typed.strip():
        if len(typed.strip()) < 2:
            st.caption("Type at least 2 characters for suggestions.")
        else:
            # Custom Loader for Search
            loader = st.empty()
            loader.markdown(render_loader("Searching database..."), unsafe_allow_html=True)
            
            data, err = api_get_json("/tmdb/search", params={"query": typed.strip()})
            loader.empty() # Remove loader when done
                
            if err or data is None:
                st.error(f"Search failed: {err}")
            else:
                cards = parse_tmdb_search_to_cards(data, typed.strip(), limit=24)
                st.markdown(f"<h3 style='margin-top:20px;'>Results for '{typed}'</h3>", unsafe_allow_html=True)
                poster_grid(cards, cols=6, key_prefix="search_results")
        st.stop()

    # CATEGORY NAVIGATION
    st.markdown("<h3 style='margin-bottom: 15px;'>Explore Categories</h3>", unsafe_allow_html=True)
    home_category = st.radio(
        "Select Category",
        ["trending", "popular", "top_rated", "now_playing", "upcoming"],
        horizontal=True,
        label_visibility="collapsed"
    )

    st.markdown("<br>", unsafe_allow_html=True)

    # HOME FEED MODE
    # Custom Loader for Home Feed
    loader = st.empty()
    loader.markdown(render_loader(f"Loading {home_category.replace('_', ' ').title()}..."), unsafe_allow_html=True)
    
    home_cards, err = api_get_json("/home", params={"category": home_category, "limit": 24})
    loader.empty() # Remove loader when done
        
    if err or not home_cards:
        st.error(f"Home feed failed: {err or 'Unknown error'}")
        st.stop()

    poster_grid(home_cards, cols=6, key_prefix="home_feed")


# ==========================================================
# VIEW: DETAILS
# ==========================================================
elif st.session_state.view == "details":
    tmdb_id = st.session_state.selected_tmdb_id
    if not tmdb_id:
        st.warning("No movie selected.")
        if st.button("← Back to Browse"): goto_home()
        st.stop()

    st.markdown("<div class='back-btn'>", unsafe_allow_html=True)
    if st.button("← Back to Browse"): goto_home()
    st.markdown("</div>", unsafe_allow_html=True)

    # Custom Loader for Details
    loader = st.empty()
    loader.markdown(render_loader("Loading movie details..."), unsafe_allow_html=True)
    
    data, err = api_get_json(f"/movie/id/{tmdb_id}")
    loader.empty() # Remove loader when done
        
    if err or not data:
        st.error(f"Could not load details: {err or 'Unknown error'}")
        st.stop()

    backdrop = data.get("backdrop_url") or "https://via.placeholder.com/1200x500/141414/141414"
    st.markdown(
        f"""
        <div style="
            position: relative;
            background-image: linear-gradient(to top, #141414 0%, rgba(20,20,20,0) 90%), url('{backdrop}');
            background-size: cover;
            background-position: top center;
            height: 55vh;
            border-radius: 12px;
            margin-top: 15px;
            margin-bottom: 30px;
            box-shadow: inset 0 -50px 50px -10px #141414;
        ">
        </div>
        """,
        unsafe_allow_html=True
    )

    col1, col2 = st.columns([1, 3], gap="large")

    with col1:
        if data.get("poster_url"):
            st.image(data["poster_url"], use_container_width=True)

    with col2:
        st.markdown(f"<h1 style='font-size: 3.5rem; margin-bottom: 0; text-shadow: 2px 2px 4px rgba(0,0,0,0.8);'>{data.get('title','')}</h1>", unsafe_allow_html=True)
        
        release = data.get("release_date") or "-"
        genres = ", ".join([g["name"] for g in data.get("genres", [])]) or "-"
        
        st.markdown(
            f"""
            <div style="color: #a3a3a3; font-size: 1.1rem; margin-bottom: 25px; font-weight: 500;">
                <span>{release[:4]}</span> &nbsp;|&nbsp; <span>{genres}</span>
            </div>
            """, unsafe_allow_html=True
        )
        
        st.markdown("<h3 style='color: #fff;'>Synopsis</h3>", unsafe_allow_html=True)
        st.markdown(f"<p style='font-size: 1.15rem; line-height: 1.6; color: #d4d4d4; max-width: 900px;'>{data.get('overview', 'No overview available.')}</p>", unsafe_allow_html=True)
        
        st.markdown(
            """
            <button class='hero-btn-play'>▶ Play</button>
            <button class='hero-btn-list'>+ My List</button>
            """, unsafe_allow_html=True
        )

    st.markdown("<br><br>", unsafe_allow_html=True)
    
    title = (data.get("title") or "").strip()
    if title:
        # Custom Loader for Recommendations
        rec_loader = st.empty()
        rec_loader.markdown(render_loader("Finding similar movies..."), unsafe_allow_html=True)
        
        bundle, err2 = api_get_json("/movie/search", params={"query": title, "tfidf_top_n": 12, "genre_limit": 12})
        rec_loader.empty() # Remove loader when done

        if not err2 and bundle:
            tfidf_recs = to_cards_from_tfidf_items(bundle.get("tfidf_recommendations"))
            if tfidf_recs:
                st.markdown("<h3 style='margin-bottom: 15px;'>More Like This</h3>", unsafe_allow_html=True)
                poster_grid(tfidf_recs, cols=6, key_prefix="details_tfidf")
                st.markdown("<br>", unsafe_allow_html=True)
            
            genre_recs = bundle.get("genre_recommendations", [])
            if genre_recs:
                st.markdown("<h3 style='margin-bottom: 15px;'>Because You Liked This Genre</h3>", unsafe_allow_html=True)
                poster_grid(genre_recs, cols=6, key_prefix="details_genre")
        else:
            genre_only, err3 = api_get_json("/recommend/genre", params={"tmdb_id": tmdb_id, "limit": 18})
            if not err3 and genre_only:
                st.markdown("<h3 style='margin-bottom: 15px;'>Recommended Titles</h3>", unsafe_allow_html=True)
                poster_grid(genre_only, cols=6, key_prefix="details_genre_fallback")

# ==========================================================
# OTT FOOTER
# ==========================================================
st.markdown(
    """
    <div class="ott-footer">
        <p style="font-size: 1rem; color: #777;">Questions? Contact Support</p>
        <p style="margin-top: 15px; color: #555;">FAQ &nbsp;|&nbsp; Help Center &nbsp;|&nbsp; Account &nbsp;|&nbsp; Media Center &nbsp;|&nbsp; Terms of Use &nbsp;|&nbsp; Privacy</p>
        <p style="margin-top: 20px; font-weight: bold;">© 2026 STREAMFLIX, Inc.</p>
    </div>
    """,
    unsafe_allow_html=True
)