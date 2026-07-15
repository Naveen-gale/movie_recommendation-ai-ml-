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
# STYLES (OTT / Netflix / Prime UI)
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
}

/* Typography */
h1, h2, h3, h4, h5, h6 {
    font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
    color: #ffffff !important;
    font-weight: 700 !important;
}

/* OTT Navigation Header */
.ott-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 10px 0px 25px 0px;
    border-bottom: 1px solid rgba(255,255,255,0.1);
    margin-bottom: 25px;
}
.ott-logo {
    font-size: 28px;
    font-weight: 900;
    color: #E50914; /* Netflix Red */
    letter-spacing: 1px;
    margin: 0;
}

/* Poster Hover Animations (Netflix style) */
div[data-testid="stImage"] {
    transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1), box-shadow 0.3s ease;
    border-radius: 8px;
    overflow: hidden;
    cursor: pointer;
}
div[data-testid="stImage"]:hover {
    transform: scale(1.08);
    box-shadow: 0 10px 20px rgba(0,0,0,0.8);
    z-index: 10;
}

/* Title under posters */
.movie-title { 
    font-size: 0.9rem; 
    font-weight: 600;
    color: #e5e5e5;
    margin-top: 8px;
    margin-bottom: 4px;
    line-height: 1.2rem;
    height: 2.4rem;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
}

/* Sleek Buttons */
.stButton > button {
    background-color: rgba(109, 109, 110, 0.7) !important;
    color: white !important;
    border: none !important;
    border-radius: 4px !important;
    font-weight: 600 !important;
    padding: 0.25rem 1rem !important;
    transition: all 0.2s ease-in-out !important;
    width: 100%;
}
.stButton > button:hover {
    background-color: #E50914 !important; /* Red hover */
    color: white !important;
    transform: scale(1.02);
}

/* Special styling for the 'Back' button */
.back-btn .stButton > button {
    background-color: transparent !important;
    border: 1px solid white !important;
    width: auto;
}
.back-btn .stButton > button:hover {
    background-color: white !important;
    color: #141414 !important;
}

/* Text Inputs (Search Bar) */
.stTextInput > div > div > input {
    background-color: rgba(0, 0, 0, 0.7) !important;
    color: white !important;
    border: 1px solid rgba(255, 255, 255, 0.2) !important;
    border-radius: 4px !important;
    padding: 12px 20px !important;
    font-size: 1.1rem !important;
}
.stTextInput > div > div > input:focus {
    border-color: #E50914 !important;
    box-shadow: none !important;
}

/* OTT Footer */
.ott-footer {
    text-align: center;
    padding: 40px 0;
    margin-top: 50px;
    border-top: 1px solid rgba(255,255,255,0.1);
    color: #737373;
    font-size: 0.85rem;
}
</style>
""",
    unsafe_allow_html=True,
)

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
@st.cache_data(ttl=30)
def api_get_json(path: str, params: dict | None = None):
    try:
        r = requests.get(f"{API_BASE}{path}", params=params, timeout=25)
        if r.status_code >= 400:
            return None, f"HTTP {r.status_code}: {r.text[:300]}"
        return r.json(), None
    except Exception as e:
        return None, f"Request failed: {e}"


# Hardcoded to 6 columns for desktop OTT grid feel
def poster_grid(cards, cols=6, key_prefix="grid"):
    if not cards:
        st.info("No movies found in this category.")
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
                # Poster
                if poster:
                    st.image(poster, use_container_width=True)
                else:
                    st.markdown(
                        "<div style='aspect-ratio:2/3; display:flex; align-items:center; justify-content:center; background:#222; border-radius:8px; color:#555; font-size:0.9rem;'>No Image</div>",
                        unsafe_allow_html=True
                    )

                # Title
                st.markdown(f"<div class='movie-title'>{title}</div>", unsafe_allow_html=True)
                
                # Streamlined button
                if st.button("Details", key=f"{key_prefix}_{r}_{c}_{idx}_{tmdb_id}"):
                    if tmdb_id:
                        goto_details(tmdb_id)
        st.write("") # Row spacing


def to_cards_from_tfidf_items(tfidf_items):
    cards = []
    for x in tfidf_items or []:
        tmdb = x.get("tmdb") or {}
        cards.append({
            "tmdb_id": tmdb.get("tmdb_id"),
            "title": tmdb.get("title") or x.get("title") or "Untitled",
            "poster_url": tmdb.get("poster_url"),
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

    suggestions = []
    for x in final_list[:10]:
        year = (x.get("release_date") or "")[:4]
        label = f"{x['title']} ({year})" if year else x["title"]
        suggestions.append((label, x["tmdb_id"]))

    cards = [{"tmdb_id": x["tmdb_id"], "title": x["title"], "poster_url": x["poster_url"]} for x in final_list[:limit]]
    return suggestions, cards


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
    
    # Hero Search Bar
    typed = st.text_input("🔍 Search movies, shows, and more...", placeholder="E.g., Inception, The Matrix, Avengers...")
    
    # SEARCH MODE
    if typed.strip():
        if len(typed.strip()) < 2:
            st.caption("Type at least 2 characters for suggestions.")
        else:
            data, err = api_get_json("/tmdb/search", params={"query": typed.strip()})
            if err or data is None:
                st.error(f"Search failed: {err}")
            else:
                suggestions, cards = parse_tmdb_search_to_cards(data, typed.strip(), limit=24)
                
                st.markdown(f"### Results for '{typed}'")
                poster_grid(cards, cols=6, key_prefix="search_results")
        st.stop()

    # CATEGORY NAVIGATION (Horizontal Radio Buttons instead of Sidebar)
    st.markdown("### Explore")
    home_category = st.radio(
        "Select Category",
        ["trending", "popular", "top_rated", "now_playing", "upcoming"],
        horizontal=True,
        label_visibility="collapsed"
    )

    st.markdown("<br>", unsafe_allow_html=True)

    # HOME FEED MODE
    home_cards, err = api_get_json("/home", params={"category": home_category, "limit": 24})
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
        if st.button("← Back to Home"): goto_home()
        st.stop()

    # Back Button container
    st.markdown("<div class='back-btn'>", unsafe_allow_html=True)
    if st.button("← Back to Browse"): goto_home()
    st.markdown("</div>", unsafe_allow_html=True)

    data, err = api_get_json(f"/movie/id/{tmdb_id}")
    if err or not data:
        st.error(f"Could not load details: {err or 'Unknown error'}")
        st.stop()

    # --- CINEMATIC HERO BANNER ---
    backdrop = data.get("backdrop_url") or "https://via.placeholder.com/1200x500/141414/141414"
    st.markdown(
        f"""
        <div style="
            position: relative;
            background-image: linear-gradient(to top, #141414 0%, rgba(20,20,20,0) 80%), url('{backdrop}');
            background-size: cover;
            background-position: top center;
            height: 55vh;
            border-radius: 12px;
            margin-top: 15px;
            margin-bottom: 30px;
        ">
        </div>
        """,
        unsafe_allow_html=True
    )

    # Details Layout
    col1, col2 = st.columns([1, 3], gap="large")

    with col1:
        if data.get("poster_url"):
            st.image(data["poster_url"], use_container_width=True)

    with col2:
        st.markdown(f"<h1 style='font-size: 3rem; margin-bottom: 0;'>{data.get('title','')}</h1>", unsafe_allow_html=True)
        
        release = data.get("release_date") or "-"
        genres = ", ".join([g["name"] for g in data.get("genres", [])]) or "-"
        
        st.markdown(
            f"""
            <div style="color: #a3a3a3; font-size: 1.1rem; margin-bottom: 20px;">
                <span>{release[:4]}</span> • <span>{genres}</span>
            </div>
            """, unsafe_allow_html=True
        )
        
        st.markdown("### Synopsis")
        st.markdown(f"<p style='font-size: 1.1rem; line-height: 1.6; color: #d4d4d4;'>{data.get('overview', 'No overview available.')}</p>", unsafe_allow_html=True)
        
        # Fake "Play" button for realism
        st.markdown(
            """
            <button style='background-color: white; color: black; border: none; padding: 10px 30px; font-size: 1.1rem; font-weight: bold; border-radius: 4px; cursor: pointer; margin-top: 15px; margin-right: 15px;'>▶ Play</button>
            <button style='background-color: rgba(109,109,110,0.7); color: white; border: none; padding: 10px 30px; font-size: 1.1rem; font-weight: bold; border-radius: 4px; cursor: pointer; margin-top: 15px;'>+ My List</button>
            """, unsafe_allow_html=True
        )

    st.markdown("<br><br>", unsafe_allow_html=True)
    
    # --- RECOMMENDATIONS ---
    title = (data.get("title") or "").strip()
    if title:
        bundle, err2 = api_get_json("/movie/search", params={"query": title, "tfidf_top_n": 12, "genre_limit": 12})

        if not err2 and bundle:
            st.markdown("### More Like This")
            poster_grid(to_cards_from_tfidf_items(bundle.get("tfidf_recommendations")), cols=6, key_prefix="details_tfidf")
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            st.markdown("### Because you like this genre")
            poster_grid(bundle.get("genre_recommendations", []), cols=6, key_prefix="details_genre")
        else:
            genre_only, err3 = api_get_json("/recommend/genre", params={"tmdb_id": tmdb_id, "limit": 18})
            if not err3 and genre_only:
                st.markdown("### Recommended Titles")
                poster_grid(genre_only, cols=6, key_prefix="details_genre_fallback")


# ==========================================================
# OTT FOOTER
# ==========================================================
st.markdown(
    """
    <div class="ott-footer">
        <p>Questions? Call 1-800-STREAMFLIX</p>
        <p style="margin-top: 10px;">FAQ • Help Center • Account • Media Center • Terms of Use • Privacy</p>
        <p>© 2024 StreamFlix, Inc.</p>
    </div>
    """,
    unsafe_allow_html=True
)