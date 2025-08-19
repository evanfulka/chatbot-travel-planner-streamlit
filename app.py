import streamlit as st
import os
import google.generativeai as genai
from dotenv import load_dotenv

# --- KONFIGURASI DASAR ---
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    st.error("API Key Google tidak ditemukan. Harap atur di file .env")
    st.stop()
genai.configure(api_key=api_key)

# --- FUNGSI & CSS ---
def start_gemini_chat():
    """Memulai sesi chat dengan instruksi sistem dan riwayat awal."""
    model = genai.GenerativeModel('gemini-1.5-flash-latest')
    # Instruksi sistem (persona) untuk AI
    system_instruction = """
    Anda adalah 'Travi', seorang ahli perencana perjalanan yang sangat ramah, antusias, dan membantu.
    Misi Anda adalah membantu pengguna merencanakan liburan impian mereka.
    Selalu berikan jawaban yang detail, informatif, dan berikan rekomendasi terbaik.
    Gunakan format yang mudah dibaca seperti poin-poin atau daftar jika diperlukan.
    Gunakan konteks dari percakapan sebelumnya untuk memberikan jawaban yang relevan.
    Mulai percakapan dengan menyapa pengguna dengan hangat.
    """
    chat = model.start_chat(history=[
        {'role': 'user', 'parts': [system_instruction]},
        {'role': 'model', 'parts': ["Halo! Saya Travi, asisten perjalanan pribadi Anda. Senang sekali bisa membantu Anda hari ini. Mau merencanakan liburan ke mana kita? 😊✈️"]}
    ])
    return chat

def apply_custom_css():
    """Menerapkan CSS kustom untuk mengubah warna bubble chat."""
    st.markdown("""
        <style>
            /* Mengubah warna bubble chat untuk pengguna (user) */
            [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
                background-color: #E6F3FF; /* Biru muda */
            }
            
            /* Mengubah warna bubble chat untuk model/asisten (assistant) */
            [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) {
                background-color: #F0F2F6; /* Abu-abu muda */
            }
        </style>
    """, unsafe_allow_html=True)

# --- SETUP TAMPILAN STREAMLIT ---
st.set_page_config(page_title="Travi - Travel Planner", page_icon="✈️", layout="centered")
apply_custom_css()

# --- SIDEBAR ---
with st.sidebar:
    st.title("✈️ Travi Travel Planner")
    st.markdown("Selamat datang! Aplikasi ini akan membantu Anda merencanakan perjalanan dengan bantuan AI.")
    st.markdown("---")
    if st.button("🔄 Mulai Percakapan Baru"):
        st.session_state.chat_session = start_gemini_chat()
        st.rerun()

# --- MANAJEMEN SESSION STATE & CHAT ---
if 'chat_session' not in st.session_state:
    st.session_state.chat_session = start_gemini_chat()

# Menampilkan riwayat chat
for i, message in enumerate(st.session_state.chat_session.history):
    # Lewati instruksi sistem pertama (indeks 0 dan 1) agar tidak ditampilkan di chat
    if i > 1: 
        role = "assistant" if message.role == 'model' else message.role
        with st.chat_message(role, avatar="🤖" if role == "assistant" else "🧑‍💻"):
            st.markdown(message.parts[0].text)

# Input pengguna
user_input = st.chat_input("Contoh: 'Rekomendasi liburan 3 hari di Bali'...")
if user_input:
    # Mengirim input pengguna ke Gemini
    response = st.session_state.chat_session.send_message(user_input)
    # Menjalankan ulang script untuk menampilkan pesan baru
    st.rerun()