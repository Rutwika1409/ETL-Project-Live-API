import streamlit as st
import requests
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv
import random
 
load_dotenv()
NASA_API_KEY = os.getenv("NASA_API_KEY", "DEMO_KEY")
 
# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="NASA · Astronomy Picture of the Day",
    page_icon="🔭",
    layout="wide",
    initial_sidebar_state="collapsed",
)
 
# ── Global CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=DM+Sans:ital,wght@0,300;0,400;0,500;1,300&family=Space+Mono:wght@400;700&display=swap');
 
/* ── Reset & base ── */
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
 
html, body, [data-testid="stAppViewContainer"] {
    background: #03020a !important;
    color: #e8e4da !important;
    font-family: 'DM Sans', sans-serif;
}
 
[data-testid="stAppViewContainer"] {
    background:
        radial-gradient(ellipse 80% 60% at 20% 10%, rgba(26,14,60,0.9) 0%, transparent 60%),
        radial-gradient(ellipse 60% 50% at 80% 80%, rgba(8,30,55,0.8) 0%, transparent 60%),
        #03020a !important;
}
 
/* Hide default Streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }
[data-testid="stToolbar"] { display: none; }
[data-testid="stDecoration"] { display: none; }
.stDeployButton { display: none; }
 
/* ── HERO HEADER ── */
.hero-header {
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    padding: 2.5rem 0 1.5rem;
    border-bottom: 1px solid rgba(255,255,255,0.07);
    margin-bottom: 2.5rem;
    flex-wrap: wrap;
    gap: 1rem;
}
.hero-title {
    font-family: 'Bebas Neue', sans-serif;
    font-size: clamp(2.8rem, 6vw, 5.5rem);
    letter-spacing: 0.06em;
    line-height: 0.9;
    color: #ffffff;
    text-shadow: 0 0 60px rgba(90,160,255,0.3);
}
.hero-title span { color: #4fa3ff; }
.hero-sub {
    font-family: 'Space Mono', monospace;
    font-size: 0.68rem;
    letter-spacing: 0.18em;
    color: rgba(255,255,255,0.35);
    text-transform: uppercase;
    line-height: 1.8;
    text-align: right;
}
 
/* ── DATE NAV ── */
.date-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 100px;
    padding: 0.4rem 1.1rem;
    font-family: 'Space Mono', monospace;
    font-size: 0.75rem;
    color: #4fa3ff;
    letter-spacing: 0.08em;
    margin-bottom: 1.8rem;
}
 
/* ── IMAGE FRAME ── */
.img-wrapper {
    position: relative;
    border-radius: 4px;
    overflow: hidden;
    box-shadow:
        0 0 0 1px rgba(255,255,255,0.06),
        0 30px 80px rgba(0,0,0,0.6),
        0 0 120px rgba(79,163,255,0.06);
}
.img-wrapper img {
    width: 100%;
    display: block;
    transition: transform 0.6s ease;
}
.img-wrapper:hover img { transform: scale(1.015); }
.img-overlay {
    position: absolute;
    bottom: 0; left: 0; right: 0;
    background: linear-gradient(to top, rgba(3,2,10,0.92) 0%, transparent 100%);
    padding: 2rem 1.5rem 1.2rem;
}
.img-media-badge {
    font-family: 'Space Mono', monospace;
    font-size: 0.62rem;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: #4fa3ff;
    background: rgba(79,163,255,0.12);
    border: 1px solid rgba(79,163,255,0.25);
    padding: 0.25rem 0.7rem;
    border-radius: 3px;
    display: inline-block;
    margin-bottom: 0.6rem;
}
 
/* ── TITLE SECTION ── */
.apod-title {
    font-family: 'Bebas Neue', sans-serif;
    font-size: clamp(1.8rem, 3.5vw, 3rem);
    letter-spacing: 0.05em;
    line-height: 1.05;
    color: #ffffff;
    margin: 1.5rem 0 0.4rem;
}
.apod-copyright {
    font-family: 'Space Mono', monospace;
    font-size: 0.68rem;
    letter-spacing: 0.1em;
    color: rgba(255,255,255,0.3);
    text-transform: uppercase;
    margin-bottom: 1.5rem;
}
.apod-copyright span { color: rgba(255,255,255,0.55); }
 
/* ── EXPLANATION ── */
.explanation-block {
    background: rgba(255,255,255,0.025);
    border-left: 2px solid rgba(79,163,255,0.5);
    border-radius: 0 4px 4px 0;
    padding: 1.4rem 1.6rem;
    font-size: 0.93rem;
    line-height: 1.8;
    color: rgba(232,228,218,0.82);
    font-weight: 300;
    margin-bottom: 2rem;
}
 
/* ── STAT CARDS ── */
.stats-row {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 1px;
    background: rgba(255,255,255,0.05);
    border-radius: 6px;
    overflow: hidden;
    margin-bottom: 2rem;
}
.stat-card {
    background: rgba(3,2,10,0.9);
    padding: 1.2rem 1.4rem;
    transition: background 0.25s;
}
.stat-card:hover { background: rgba(79,163,255,0.05); }
.stat-label {
    font-family: 'Space Mono', monospace;
    font-size: 0.6rem;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: rgba(255,255,255,0.3);
    margin-bottom: 0.4rem;
}
.stat-value {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 1.3rem;
    letter-spacing: 0.06em;
    color: #e8e4da;
}
 
/* ── RANDOM FACTS ── */
.fact-ticker {
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 4px;
    padding: 1rem 1.4rem;
    background: rgba(255,255,255,0.02);
    margin-bottom: 2rem;
    display: flex;
    align-items: center;
    gap: 1rem;
}
.fact-icon {
    font-size: 1.1rem;
    flex-shrink: 0;
}
.fact-text {
    font-size: 0.82rem;
    line-height: 1.6;
    color: rgba(232,228,218,0.6);
    font-style: italic;
}
 
/* ── VIDEO EMBED ── */
.video-frame {
    position: relative;
    padding-bottom: 56.25%;
    height: 0;
    overflow: hidden;
    border-radius: 4px;
    box-shadow: 0 20px 60px rgba(0,0,0,0.5);
    margin-bottom: 1.5rem;
}
.video-frame iframe {
    position: absolute;
    top: 0; left: 0;
    width: 100%; height: 100%;
    border: none;
}
 
/* ── SECTION LABEL ── */
.section-label {
    font-family: 'Space Mono', monospace;
    font-size: 0.62rem;
    letter-spacing: 0.22em;
    text-transform: uppercase;
    color: rgba(255,255,255,0.25);
    margin-bottom: 0.9rem;
    display: flex;
    align-items: center;
    gap: 0.6rem;
}
.section-label::after {
    content: '';
    flex: 1;
    height: 1px;
    background: rgba(255,255,255,0.06);
}
 
/* ── SIDEBAR / DATE PICKER ── */
[data-testid="stSidebar"] {
    background: rgba(8, 6, 20, 0.98) !important;
    border-right: 1px solid rgba(255,255,255,0.07) !important;
}
 
/* ── BUTTONS ── */
.stButton > button {
    font-family: 'Space Mono', monospace !important;
    font-size: 0.72rem !important;
    letter-spacing: 0.12em !important;
    text-transform: uppercase !important;
    background: rgba(79,163,255,0.1) !important;
    border: 1px solid rgba(79,163,255,0.3) !important;
    color: #4fa3ff !important;
    border-radius: 3px !important;
    padding: 0.5rem 1.2rem !important;
    transition: all 0.2s !important;
    width: 100% !important;
}
.stButton > button:hover {
    background: rgba(79,163,255,0.2) !important;
    border-color: rgba(79,163,255,0.6) !important;
}
 
/* ── DATE INPUT ── */
.stDateInput input {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    color: #e8e4da !important;
    font-family: 'Space Mono', monospace !important;
    font-size: 0.78rem !important;
    border-radius: 3px !important;
}
 
/* ── SCROLLBAR ── */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(79,163,255,0.2); border-radius: 2px; }
 
/* ── LOADING SPINNER ── */
.stSpinner > div { border-top-color: #4fa3ff !important; }
 
/* ── FOOTER ── */
.app-footer {
    margin-top: 4rem;
    padding: 1.5rem 0;
    border-top: 1px solid rgba(255,255,255,0.05);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 1rem;
}
.footer-left {
    font-family: 'Space Mono', monospace;
    font-size: 0.62rem;
    letter-spacing: 0.12em;
    color: rgba(255,255,255,0.2);
    text-transform: uppercase;
}
.footer-right {
    font-family: 'DM Sans', sans-serif;
    font-size: 0.78rem;
    color: rgba(255,255,255,0.2);
}
.footer-right a { color: #4fa3ff; text-decoration: none; }
 
/* ── PULSE ANIMATION ── */
@keyframes pulse-glow {
    0%, 100% { opacity: 0.6; }
    50% { opacity: 1; }
}
.live-dot {
    display: inline-block;
    width: 6px; height: 6px;
    background: #4fa3ff;
    border-radius: 50%;
    animation: pulse-glow 2s ease-in-out infinite;
    margin-right: 0.5rem;
    vertical-align: middle;
}
</style>
""", unsafe_allow_html=True)
 
# ── Space facts for the dynamic ticker ────────────────────────────────────────
SPACE_FACTS = [
    "The observable universe is about 93 billion light-years in diameter.",
    "A neutron star can spin up to 600 times per second.",
    "The Milky Way contains an estimated 100–400 billion stars.",
    "One day on Venus is longer than one year on Venus.",
    "The footprints on the Moon will last for millions of years — there's no wind to erase them.",
    "The largest known star, UY Scuti, is ~1,700 times the Sun's radius.",
    "There are more stars in the universe than grains of sand on all of Earth's beaches.",
    "A teaspoon of neutron star material would weigh ~10 million tons.",
    "The James Webb Space Telescope can see galaxies over 13.6 billion light-years away.",
    "Saturn's rings are only about 10–100 metres thick despite being 282,000 km wide.",
    "If you removed all the empty space from atoms in the human body, everyone on Earth would fit in a sugar cube.",
    "Light from the Sun takes about 8 minutes 20 seconds to reach Earth.",
]
 
# ── API helpers ────────────────────────────────────────────────────────────────
@st.cache_data(ttl=3600, show_spinner=False)
def fetch_apod(date_str: str | None = None):
    params = {"api_key": NASA_API_KEY}
    if date_str:
        params["date"] = date_str
    r = requests.get("https://api.nasa.gov/planetary/apod", params=params, timeout=15)
    r.raise_for_status()
    return r.json()
 
@st.cache_data(ttl=86400, show_spinner=False)
def fetch_random_apod():
    params = {"api_key": NASA_API_KEY, "count": 6}
    r = requests.get("https://api.nasa.gov/planetary/apod", params=params, timeout=15)
    r.raise_for_status()
    return r.json()
 
# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="font-family:'Bebas Neue',sans-serif; font-size:1.6rem; letter-spacing:0.1em; color:#fff; margin-bottom:0.3rem;">
        NAVIGATE
    </div>
    <div style="font-family:'Space Mono',monospace; font-size:0.62rem; letter-spacing:0.16em; color:rgba(255,255,255,0.3); text-transform:uppercase; margin-bottom:1.5rem;">
        Explore the cosmos by date
    </div>
    """, unsafe_allow_html=True)
 
    min_date = datetime(1995, 6, 16).date()
    max_date = datetime.today().date()
 
    selected_date = st.date_input(
        "Select a date",
        value=max_date,
        min_value=min_date,
        max_value=max_date,
        label_visibility="collapsed",
    )
 
    st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)
 
    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("◀  Prev"):
            selected_date = selected_date - timedelta(days=1)
    with col_b:
        if st.button("Next  ▶"):
            if selected_date < max_date:
                selected_date = selected_date + timedelta(days=1)
 
    st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)
 
    if st.button("⚡  Today"):
        selected_date = max_date
 
    if st.button("🎲  Random day"):
        random_days = random.randint(0, (max_date - min_date).days)
        selected_date = min_date + timedelta(days=random_days)
 
    st.markdown("""
    <div style="margin-top:2rem; padding-top:1.5rem; border-top:1px solid rgba(255,255,255,0.06);">
    <div style="font-family:'Space Mono',monospace; font-size:0.6rem; letter-spacing:0.18em; text-transform:uppercase; color:rgba(255,255,255,0.2); margin-bottom:0.7rem;">Data Pipeline</div>
    <div style="font-size:0.78rem; color:rgba(255,255,255,0.4); line-height:1.8; font-family:'DM Sans',sans-serif;">
        🛸 &nbsp;Extract → NASA APOD API<br>
        🔄 &nbsp;Transform → Pandas CSV<br>
        🗄️ &nbsp;Load → Supabase
    </div>
    </div>
    """, unsafe_allow_html=True)
 
# ── HERO HEADER ────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="hero-header">
    <div>
        <div class="hero-title">ASTRONOMY<br><span>PICTURE</span><br>OF THE DAY</div>
    </div>
    <div class="hero-sub">
        <span class="live-dot"></span>NASA APOD API<br>
        DATA PIPELINE PROJECT<br>
        EXTRACT · TRANSFORM · LOAD<br>
        {datetime.today().strftime('%d %b %Y').upper()}
    </div>
</div>
""", unsafe_allow_html=True)
 
# ── FETCH DATA ─────────────────────────────────────────────────────────────────
date_str = selected_date.strftime("%Y-%m-%d")
is_today = selected_date == datetime.today().date()
 
st.markdown(f"""
<div class="date-pill">
    {'📡 &nbsp;LIVE FEED' if is_today else '📅 &nbsp;ARCHIVE'} &nbsp;·&nbsp; {selected_date.strftime('%A, %d %B %Y').upper()}
</div>
""", unsafe_allow_html=True)
 
with st.spinner("Communicating with deep space…"):
    try:
        data = fetch_apod(None if is_today else date_str)
    except requests.HTTPError as e:
        st.error(f"NASA API returned an error: {e}")
        st.stop()
    except Exception as e:
        st.error(f"Connection failed: {e}")
        st.stop()
 
# ── MAIN LAYOUT ────────────────────────────────────────────────────────────────
left_col, right_col = st.columns([6, 4], gap="large")
 
with left_col:
    media_type = data.get("media_type", "image")
 
    if media_type == "image":
        img_url = data.get("hdurl") or data.get("url", "")
        if img_url:
            st.markdown(f"""
            <div class="img-wrapper">
                <img src="{img_url}" alt="NASA APOD" loading="lazy"/>
                <div class="img-overlay">
                    <div class="img-media-badge">✦ Astronomy Image</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
    elif media_type == "video":
        video_url = data.get("url", "")
        # Convert YouTube watch URL to embed URL
        if "watch?v=" in video_url:
            video_url = video_url.replace("watch?v=", "embed/")
        elif "youtu.be/" in video_url:
            vid_id = video_url.split("youtu.be/")[-1]
            video_url = f"https://www.youtube.com/embed/{vid_id}"
        st.markdown(f"""
        <div class="img-media-badge" style="margin-bottom:0.8rem;">▶ Video Feature</div>
        <div class="video-frame">
            <iframe src="{video_url}" allowfullscreen></iframe>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.info("Media type not supported for preview.")
 
    # Random space fact ticker
    fact = random.choice(SPACE_FACTS)
    st.markdown(f"""
    <div class="fact-ticker">
        <span class="fact-icon">✦</span>
        <span class="fact-text"><strong style="color:rgba(232,228,218,0.9); font-style:normal;">DID YOU KNOW?</strong> &nbsp;{fact}</span>
    </div>
    """, unsafe_allow_html=True)
 
with right_col:
    title = data.get("title", "Unknown")
    copyright_raw = data.get("copyright", "")
    copyright_clean = copyright_raw.strip().replace("\n", " ") if copyright_raw else "Public Domain / NASA"
    explanation = data.get("explanation", "No description available.")
    apod_date = data.get("date", date_str)
    service_ver = data.get("service_version", "v1")
 
    # Title & meta
    st.markdown(f"""
    <div class="apod-title">{title}</div>
    <div class="apod-copyright">© <span>{copyright_clean}</span></div>
    """, unsafe_allow_html=True)
 
    # Stats row
    day_of_year = datetime.strptime(apod_date, "%Y-%m-%d").timetuple().tm_yday
    days_since_first = (datetime.strptime(apod_date, "%Y-%m-%d") - datetime(1995, 6, 16)).days + 1
    st.markdown(f"""
    <div class="stats-row">
        <div class="stat-card">
            <div class="stat-label">Published</div>
            <div class="stat-value">{datetime.strptime(apod_date, '%Y-%m-%d').strftime('%d %b %Y')}</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">Day of Year</div>
            <div class="stat-value">#{day_of_year}</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">APOD #</div>
            <div class="stat-value">{days_since_first:,}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
 
    # Explanation
    st.markdown('<div class="section-label">Explanation</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="explanation-block">{explanation}</div>', unsafe_allow_html=True)
 
    # HD link
    hdurl = data.get("hdurl")
    if hdurl and media_type == "image":
        st.markdown(f"""
        <a href="{hdurl}" target="_blank" style="
            display:inline-flex; align-items:center; gap:0.5rem;
            font-family:'Space Mono',monospace; font-size:0.7rem;
            letter-spacing:0.14em; text-transform:uppercase;
            color:#4fa3ff; text-decoration:none;
            border:1px solid rgba(79,163,255,0.25);
            padding:0.55rem 1.1rem; border-radius:3px;
            background:rgba(79,163,255,0.07);
            transition: background 0.2s;
        ">↗ &nbsp; VIEW HD IMAGE</a>
        """, unsafe_allow_html=True)
 
# ── MORE FROM ARCHIVE ──────────────────────────────────────────────────────────
st.markdown("<div style='height:3rem'></div>", unsafe_allow_html=True)
st.markdown('<div class="section-label" style="font-size:0.65rem; letter-spacing:0.22em;">More from the archive</div>', unsafe_allow_html=True)
 
with st.spinner("Loading archive…"):
    try:
        random_apods = fetch_random_apod()
    except Exception:
        random_apods = []
 
if random_apods:
    cols = st.columns(len(random_apods))
    for col, item in zip(cols, random_apods):
        with col:
            thumb = item.get("url", "")
            item_title = item.get("title", "")
            item_date = item.get("date", "")
            item_type = item.get("media_type", "image")
 
            if item_type == "image" and thumb:
                st.markdown(f"""
                <div style="
                    border-radius:3px; overflow:hidden;
                    border:1px solid rgba(255,255,255,0.06);
                    transition: border-color 0.2s;
                    cursor: pointer;
                " onmouseover="this.style.borderColor='rgba(79,163,255,0.3)'"
                   onmouseout="this.style.borderColor='rgba(255,255,255,0.06)'">
                    <img src="{thumb}" style="width:100%; display:block; aspect-ratio:4/3; object-fit:cover; filter:brightness(0.85);" />
                    <div style="padding:0.6rem 0.7rem; background:rgba(3,2,10,0.95);">
                        <div style="font-family:'Space Mono',monospace; font-size:0.58rem; color:rgba(79,163,255,0.7); letter-spacing:0.1em; margin-bottom:0.25rem;">{item_date}</div>
                        <div style="font-size:0.75rem; color:rgba(232,228,218,0.7); line-height:1.4; font-family:'DM Sans',sans-serif; font-weight:400; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">{item_title}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
 
# ── FOOTER ────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="app-footer">
    <div class="footer-left">
        Built with Python · Streamlit · NASA APOD API
        <span style="margin:0 0.6rem; opacity:0.4;">·</span>
        ETL: Extract → Transform → Load
    </div>
    <div class="footer-right">
        Data sourced from <a href="https://api.nasa.gov" target="_blank">api.nasa.gov</a>
        &nbsp;·&nbsp; © NASA
    </div>
</div>
""", unsafe_allow_html=True)