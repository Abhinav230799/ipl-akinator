import pandas as pd
import streamlit as st
from google import genai
import time

# --- CONFIG ---
API_KEY = "AIzaSyD8I3ZmD6fmwq6jAwZw8zlTZ0qrTFWX88E"
CSV_FILE = 'ipl_players_dataset.csv'
client = genai.Client(api_key=API_KEY)

# --- 1. THE FUNKY WHITE UI ---
st.set_page_config(page_title="IPL Akinator", page_icon="🏏", layout="centered")

st.markdown("""
    <style>
    /* Global Styles */
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;700&display=swap');
    
    .stApp {
        background-color: #FFFFFF;
        font-family: 'Space Grotesk', sans-serif;
    }
    
    /* Funky Title */
    .title-box {
        text-align: center;
        padding: 2rem 0;
    }
    .title-text {
        font-size: 4.5rem;
        font-weight: 900;
        color: #000000;
        text-transform: uppercase;
        letter-spacing: -2px;
        line-height: 0.9;
        margin-bottom: 10px;
    }
    .subtitle-text {
        color: #FF2E63;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 2px;
    }

    /* Neo-Brutalist Card */
    .question-card {
        background: #FFFFFF;
        padding: 2.5rem;
        border: 4px solid #000000;
        border-radius: 0px; /* Sharp corners for that funky look */
        box-shadow: 12px 12px 0px #000000;
        margin: 2rem 0;
        text-align: center;
    }

    /* Big Chunky Buttons */
    .stButton>button {
        background: #000000;
        color: #FFFFFF;
        border: 3px solid #000000;
        border-radius: 0px;
        height: 4rem;
        font-size: 1.2rem;
        font-weight: 900;
        text-transform: uppercase;
        transition: all 0.1s ease;
        box-shadow: 6px 6px 0px #FF2E63;
    }

    .stButton>button:hover {
        background: #FF2E63;
        color: #FFFFFF;
        border-color: #000000;
        transform: translate(-2px, -2px);
        box-shadow: 10px 10px 0px #000000;
    }

    .stButton>button:active {
        transform: translate(4px, 4px);
        box-shadow: 0px 0px 0px #000000;
    }

    /* Sidebar History */
    [data-testid="stSidebar"] {
        background-color: #F9F9F9;
        border-right: 4px solid #000000;
    }
    
    h1, h2, h3, p { color: #000000 !important; }
    </style>
    """, unsafe_allow_html=True)

# --- 2. LOGIC (Same Robust Backoff) ---
if 'history' not in st.session_state:
    st.session_state.history = []
if 'current_model_idx' not in st.session_state:
    st.session_state.current_model_idx = 0
if 'current_q' not in st.session_state:
    st.session_state.current_q = None
if 'is_guess' not in st.session_state:
    st.session_state.is_guess = False

MODELS = ['gemini-2.5-flash', 'gemini-3-flash', 'gemini-3-flash-preview']

def call_ai_with_backoff(prompt):
    wait_time = 3
    for i in range(3):
        model_name = MODELS[st.session_state.current_model_idx]
        try:
            response = client.models.generate_content(model=model_name, contents=prompt)
            return response.text.strip()
        except Exception:
            time.sleep(wait_time)
            if i == 1: st.session_state.current_model_idx = (st.session_state.current_model_idx + 1) % len(MODELS)
    return None

def get_next_move():
    df = pd.read_csv(CSV_FILE)
    names = df['player_name'].tolist()[:40]
    prompt = f"IPL Akinator Game. History: {st.session_state.history}. Candidates: {names}. Ask 1 specific question or GUESS. Be bold and witty."
    output = call_ai_with_backoff(prompt)
    if output:
        if "GUESS:" in output:
            st.session_state.is_guess = True
            st.session_state.current_q = output.split("GUESS:")[-1].strip(" []")
        else:
            st.session_state.is_guess = False
            st.session_state.current_q = output

# --- 3. THE UI ---

# Header
st.markdown('<div class="title-box"><p class="title-text">IPL<br>AKINATOR</p><p class="subtitle-text">Mind Reading in Session</p></div>', unsafe_allow_html=True)

if st.session_state.current_q is None:
    get_next_move()

# Game Area
st.markdown('<div class="question-card">', unsafe_allow_html=True)

if st.session_state.is_guess:
    st.markdown("<p style='font-weight: 700; color: #FF2E63;'>I KNOW WHO IT IS...</p>", unsafe_allow_html=True)
    st.markdown(f"<h1 style='font-size: 3rem; text-decoration: underline;'>{st.session_state.current_q}</h1>", unsafe_allow_html=True)
    
    st.write(" ")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("YES! SCORE"): st.balloons()
    with c2:
        if st.button("NOPE"):
            st.session_state.history.append((st.session_state.current_q, "no"))
            get_next_move()
            st.rerun()
else:
    st.markdown(f"<p style='opacity: 0.5;'>QUESTION #{len(st.session_state.history) + 1}</p>", unsafe_allow_html=True)
    st.markdown(f"<h2 style='font-size: 2rem;'>{st.session_state.current_q}</h2>", unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("YES"):
            st.session_state.history.append((st.session_state.current_q, "yes"))
            get_next_move()
            st.rerun()
    with col2:
        if st.button("NO"):
            st.session_state.history.append((st.session_state.current_q, "no"))
            get_next_move()
            st.rerun()
    with col3:
        if st.button("MAYBE"):
            st.session_state.history.append((st.session_state.current_q, "maybe"))
            get_next_move()
            st.rerun()

st.markdown('</div>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("<h1 style='letter-spacing:-1px;'>LOG_DATA</h1>", unsafe_allow_html=True)
    for q, a in st.session_state.history:
        st.write(f"**{a.upper()}** to '{q}'")
    
    if st.button("RESET_CORE"):
        st.session_state.clear()
        st.rerun()