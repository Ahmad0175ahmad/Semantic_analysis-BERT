import streamlit as st
import requests

st.set_page_config(
    page_title="Sentiment Analyzer",
    page_icon="🎬",
    layout="centered"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=DM+Sans:wght@300;400;500&display=swap');

    .stApp { background-color: #F3F4F4; }
    #MainMenu, footer, header { visibility: hidden; }
    .block-container { padding-top: 2rem; padding-bottom: 2rem; }

    .main-title {
        font-family: 'Playfair Display', serif;
        font-size: 3rem;
        font-weight: 900;
        color: #612D53;
        text-align: center;
        line-height: 1.1;
        margin-bottom: 0.2rem;
    }
    .sub-title {
        font-family: 'DM Sans', sans-serif;
        font-size: 1rem;
        font-weight: 300;
        color: #9B7A8E;
        text-align: center;
        margin-bottom: 1.5rem;
        letter-spacing: 0.08em;
        text-transform: uppercase;
    }
    .api-status-wrap { text-align: center; margin-bottom: 1.5rem; }
    .api-online {
        font-family: 'DM Sans', sans-serif;
        font-size: 0.82rem;
        background: #D8F3DC;
        color: #2D6A4F;
        padding: 0.4rem 1.2rem;
        border-radius: 20px;
        display: inline-block;
    }
    .stTextArea textarea {
        font-family: 'DM Sans', sans-serif;
        font-size: 1rem;
        border: 2px solid #E0D6DC !important;
        border-radius: 12px !important;
        background-color: #FFFFFF !important;
        color: #2D1A26 !important;
        padding: 1rem !important;
    }
    .stTextArea textarea:focus {
        border: 2px solid #612D53 !important;
        box-shadow: 0 0 0 2px rgba(97,45,83,0.15) !important;
    }
    .stButton > button {
        font-family: 'DM Sans', sans-serif !important;
        font-weight: 500 !important;
        background-color: #612D53 !important;
        color: #F3F4F4 !important;
        border: none !important;
        border-radius: 10px !important;
        width: 100% !important;
        min-height: 52px !important;
        transition: all 0.2s ease !important;
    }
    .stButton > button:hover {
        background-color: #4A2040 !important;
        box-shadow: 0 4px 16px rgba(97,45,83,0.3) !important;
        transform: translateY(-1px) !important;
    }
    .example-label {
        font-family: 'DM Sans', sans-serif;
        font-size: 0.8rem;
        color: #9B7A8E;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-top: 1.2rem;
        margin-bottom: 0.5rem;
    }
    .result-card {
        background: #FFFFFF;
        border-radius: 16px;
        padding: 2rem;
        margin-top: 1.5rem;
        box-shadow: 0 4px 24px rgba(97,45,83,0.1);
    }
    .card-pos { border-left: 5px solid #2D6A4F; }
    .card-neg { border-left: 5px solid #C0526F; }
    .sent-label {
        font-family: 'Playfair Display', serif;
        font-size: 2rem;
        font-weight: 700;
        margin-bottom: 0.2rem;
    }
    .sent-pos { color: #2D6A4F; }
    .sent-neg { color: #C0526F; }
    .conf-text {
        font-family: 'DM Sans', sans-serif;
        font-size: 0.9rem;
        color: #9B7A8E;
        margin-bottom: 1rem;
    }
    .divider { border: none; border-top: 1px solid #F0E8ED; margin: 1.2rem 0; }
    .bar-wrap { background: #F3F4F4; border-radius: 50px; height: 10px; overflow: hidden; }
    .bar-pos  { height: 10px; border-radius: 50px; background: linear-gradient(90deg,#2D6A4F,#52B788); }
    .bar-neg  { height: 10px; border-radius: 50px; background: linear-gradient(90deg,#A4243B,#C0526F); }
    .rating-label {
        font-family: 'DM Sans', sans-serif;
        font-size: 0.85rem;
        color: #9B7A8E;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        margin-bottom: 0.3rem;
    }
    .stars-row { font-size: 2rem; letter-spacing: 0.1rem; margin-bottom: 0.4rem; line-height: 1; }
    .star-f { color: #612D53; }
    .star-h { color: #C09AB8; }
    .star-e { color: #E0D6DC; }
    .star-desc { font-family: 'DM Sans', sans-serif; font-size: 0.85rem; color: #9B7A8E; }
</style>
""", unsafe_allow_html=True)


def check_api():
    try:
        r = requests.get("http://localhost:8000/", timeout=2)
        return r.status_code == 200
    except:
        return False


def build_stars(confidence):
    raw    = max(0.0, min(1.0, (confidence - 0.5) / 0.5))
    stars  = 1 + raw * 4
    filled = int(stars)
    half   = 1 if (stars - filled) >= 0.4 else 0
    empty  = 5 - filled - half
    html   = ""
    if filled > 0:
        html += '<span class="star-f">' + ("&#9733;" * filled) + "</span>"
    if half:
        html += '<span class="star-h">&#9733;</span>'
    if empty > 0:
        html += '<span class="star-e">' + ("&#9733;" * empty) + "</span>"
    if stars >= 4.5:
        desc = "Very confident"
    elif stars >= 3.5:
        desc = "Confident"
    elif stars >= 2.5:
        desc = "Moderately confident"
    else:
        desc = "Uncertain"
    return html, round(stars, 1), desc


def get_prediction(text):
    try:
        r = requests.post("http://localhost:8000/predict", json={"text": text}, timeout=30)
        if r.status_code == 200:
            return r.json(), None
        return None, f"API error {r.status_code}"
    except requests.exceptions.ConnectionError:
        return None, "Cannot connect. Make sure FastAPI is running on port 8000."
    except Exception as e:
        return None, str(e)


# ── UI ──────────────────────────────────────────────

st.markdown('<div class="main-title">Sentiment Analyzer</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Powered by Fine-Tuned BERT &middot; IMDB &middot; 92.46% Accuracy</div>', unsafe_allow_html=True)

if check_api():
    st.markdown('<div class="api-status-wrap"><span class="api-online">&#9679; API Online</span></div>', unsafe_allow_html=True)

text_input = st.text_area(
    "Enter your review or any text:",
    placeholder="e.g. This movie was absolutely brilliant! The performances were outstanding...",
    height=150
)

analyze_clicked = st.button("Analyze Sentiment \u2192", use_container_width=True)

st.markdown('<div class="example-label">Try an example:</div>', unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)
with col1:
    pos_click = st.button("😊 Positive", use_container_width=True, key="pos")
with col2:
    neg_click = st.button("😞 Negative", use_container_width=True, key="neg")
with col3:
    mix_click = st.button("😐 Mixed", use_container_width=True, key="mix")

if pos_click:
    st.session_state["inject"] = "This film was a masterpiece! The storytelling was captivating and the acting superb. I was completely absorbed from start to finish."
if neg_click:
    st.session_state["inject"] = "Absolutely terrible. The plot made no sense and the acting was wooden. Complete waste of money and time."
if mix_click:
    st.session_state["inject"] = "The visuals were stunning but the story was weak. Some scenes were brilliant while others dragged on forever."

if "inject" in st.session_state:
    text_input = st.session_state.pop("inject")
    st.rerun()

# ── RESULT ──────────────────────────────────────────

if analyze_clicked:
    if not text_input.strip():
        st.warning("Please enter some text to analyze.")
    else:
        with st.spinner("Analyzing..."):
            result, error = get_prediction(text_input)

        if error:
            st.error(f"Error: {error}")
        else:
            confidence = result["confidence"]
            label      = result["label"]
            conf_pct   = round(confidence * 100, 1)
            is_pos     = label == 1

            stars_html, star_count, star_desc = build_stars(confidence)

            card_cls  = "card-pos" if is_pos else "card-neg"
            sent_cls  = "sent-pos" if is_pos else "sent-neg"
            sent_text = "&#10022; Positive" if is_pos else "&#10022; Negative"
            bar_cls   = "bar-pos" if is_pos else "bar-neg"

            parts = [
                '<div class="result-card ' + card_cls + '">',
                '  <div class="sent-label ' + sent_cls + '">' + sent_text + '</div>',
                '  <div class="conf-text">Model confidence: ' + str(conf_pct) + '%</div>',
                '  <div class="bar-wrap"><div class="' + bar_cls + '" style="width:' + str(conf_pct) + '%"></div></div>',
                '  <hr class="divider"/>',
                '  <div class="rating-label">Sentiment Strength</div>',
                '  <div class="stars-row">' + stars_html + '</div>',
                '  <div class="star-desc">' + str(star_count) + ' / 5 stars &mdash; ' + star_desc + '</div>',
                '</div>',
            ]

            st.markdown("\n".join(parts), unsafe_allow_html=True)