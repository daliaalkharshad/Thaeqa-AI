import base64
import html
import os
import re
from pathlib import Path

import streamlit as st

import thaiqa_core as core

st.set_page_config(page_title="Tha'iqa", page_icon="📖", layout="centered")

st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;700&display=swap');
.stApp, .stApp p, .stApp label, .stApp input, .stApp textarea, .stApp button {font-family:'Tajawal',sans-serif}
.block-container {max-width:760px}
.logo {display:block; margin:0 auto; width:min(100%,420px)}
.result {overflow-wrap:anywhere;
         background:#fff; border-inline-start:5px solid #D9A441; border-radius:8px; padding:20px; line-height:1.7}
         background:#fff; border-inline-start:5px solid #D9A441; border-radius:8px; padding:20px; line-height:1.7}
.stApp {background:#F8F1E7; color:#2B1A1F}
.stApp p, .stApp label {color:#2B1A1F}
.stApp input, .stApp textarea {background:#fff; color:#2B1A1F}
.stApp [data-testid="stFormSubmitButton"] button {background:#5A1E2E}
.stApp [data-testid="stFormSubmitButton"] button p {color:#fff}
</style>""", unsafe_allow_html=True)</style>""", unsafe_allow_html=True)

logo = base64.b64encode((Path(__file__).parent / "assets" / "logo.svg").read_bytes()).decode()
st.markdown(f'<img class="logo" alt="Tha’iqa" src="data:image/svg+xml;base64,{logo}">', unsafe_allow_html=True)
st.write("Discover your next book, or check whether a specific one suits you, without spoilers.")


def secret(name):
    try:
        return st.secrets[name]
    except Exception:
        return os.getenv(name, "")


groq_key, books_key = secret("GROQ_API_KEY"), secret("GOOGLE_BOOKS_API_KEY")
if not (groq_key and books_key):
    st.error("API keys are missing. Add GROQ_API_KEY and GOOGLE_BOOKS_API_KEY to .streamlit/secrets.toml, then restart.")
    st.stop()


@st.cache_resource
def connect(groq, books):
    core.configure(groq, books)
    return True


connect(groq_key, books_key)

service = st.radio("What would you like to do?", ["Discover books", "Check a book"], horizontal=True)
checking = service == "Check a book"
levels = {"Any": "any", "Beginner": "beginner", "Intermediate": "intermediate", "Advanced": "advanced"}

with st.form("reader"):
    title = author = ""
    if checking:
        title = st.text_input("Book title", max_chars=500)
        author = st.text_input("Author (optional)", max_chars=500)
    age = st.number_input("Age", min_value=0, max_value=120, value=None, step=1)
    genre = st.text_input("Genre", placeholder="Fantasy", max_chars=500)
    level = st.selectbox("Reading level", list(levels))
    interests = st.text_area("Interests", placeholder="Magic and friendship", max_chars=500)
    avoid = st.text_input("Content to avoid", placeholder="Graphic violence", max_chars=500)
    values = st.text_input("Your values", placeholder="Respect my Islamic values", max_chars=500)
    pages = st.number_input("Maximum pages (optional)", min_value=1, value=None, step=10)
    request = st.text_input("Extra request (optional)", max_chars=500)
    submitted = st.form_submit_button("Check this book" if checking else "Find books", type="primary")

if submitted:
    if checking and not title.strip():
        st.warning("Enter the title of the book you want to check.")
        st.stop()
    reader = {
        "age": None if age is None else int(age),
        "genre": genre,
        "reading_level": levels[level],
        "interests": interests.strip() or "No preference",
        "avoid_content": avoid.strip() or "No preference",
        "values": values.strip() or "No preference",
        "max_pages": None if pages is None else int(pages),
        "book_title": title.strip(),
        "book_author": author.strip(),
        "request": request,
    }
    with st.spinner("The agents are searching and reviewing..."):
        result = core.run_mybook(reader, verbose=False)

    if result["status"] == "released":
        st.success("This response passed the copyright check and review.")
    else:
        st.warning("No approved result. See the reason below.")
    text = html.escape(result["response"])
    text = re.sub(r"(https://[^\s<]+)", r'<a href="\1" target="_blank" rel="noopener">\1</a>', text)
    st.markdown(f'<div class="result">{text.replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)

    with st.expander("Agent steps"):
        for event in result["logs"]:
            st.text(f"{event['agent']}: {event['status']}")
