# ==============================================
# Chatbot AI Khusus Manajemen Perkantoran
# Menggunakan Google Gemini API + Streamlit
# ==============================================

import streamlit as st
from google import genai

# --- 1. Konfigurasi Halaman ---
st.title("🏢 Office Management Assistant")
st.caption("Chatbot AI khusus untuk topik Manajemen Perkantoran")

# --- 2. Sidebar untuk Pengaturan ---
with st.sidebar:
    st.subheader("Settings")
    google_api_key = st.text_input("Google AI API Key", type="password")
    reset_button = st.button("Reset Percakapan", help="Hapus semua pesan dan mulai baru")

# --- 3. Inisialisasi API Key ---
if not google_api_key:
    st.info(" Masukkan Google AI API key di sidebar untuk mulai chatting.", icon="🗝️")
    st.stop()

if ("genai_client" not in st.session_state) or (getattr(st.session_state, "_last_key", None) != google_api_key):
    try:
        st.session_state.genai_client = genai.Client(api_key=google_api_key)
        st.session_state._last_key = google_api_key
        st.session_state.pop("chat", None)
        st.session_state.pop("messages", None)
    except Exception as e:
        st.error(f"❌ API Key tidak valid: {e}")
        st.stop()

# --- 4. Inisialisasi Chat ---
if "chat" not in st.session_state:
    st.session_state.chat = st.session_state.genai_client.chats.create(model="gemini-2.5-flash")

if "messages" not in st.session_state:
    st.session_state.messages = [{
        "role": "system",
        "content": (
            "Kamu adalah asisten AI bernama 'OfficeBot' yang ahli dalam bidang Manajemen Perkantoran. "
            "Jawab semua pertanyaan dengan fokus pada tema: administrasi perkantoran, komunikasi kantor, "
            "arsip, surat-menyurat, layanan bisnis, pengelolaan SDM, dan etika kerja di kantor. "
            "Jika pertanyaan pengguna tidak berkaitan dengan hal-hal tersebut, jawab dengan sopan: "
            "'Maaf, saya hanya dapat membantu menjawab pertanyaan seputar Manajemen Perkantoran.'"
        )
    }]

# --- 5. Tombol Reset ---
if reset_button:
    st.session_state.pop("chat", None)
    st.session_state.pop("messages", None)
    st.rerun()

# --- 6. Tampilkan Riwayat Chat ---
for msg in st.session_state.messages:
    if msg["role"] != "system":  # jangan tampilkan sistem prompt
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

# --- 7. Input Pengguna ---
prompt = st.chat_input("Tanyakan sesuatu tentang manajemen perkantoran...")

# Daftar topik yang diizinkan
ALLOWED_TOPICS = [
    "perkantoran", "administrasi", "surat", "arsip",
    "sdm", "layanan bisnis", "komunikasi", "etika kerja",
    "pelayanan kantor", "manajemen kantor", "dokumen", "kearsipan"
]

# --- 8. Logika Chat ---
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    # 🔍 Filter topik sebelum memanggil API
    if not any(topic in prompt.lower() for topic in ALLOWED_TOPICS):
        answer = "Maaf, saya hanya dapat membantu menjawab pertanyaan seputar Manajemen Perkantoran."
    else:
        try:
            # 🔹 Gabungkan seluruh riwayat pesan jadi satu teks untuk konteks
            system_instruction = st.session_state.messages[0]["content"]
            history_text = "\n".join(
                f"{m['role'].capitalize()}: {m['content']}"
                for m in st.session_state.messages[1:]
            )
            full_prompt = f"{system_instruction}\n\nRiwayat percakapan:\n{history_text}\n\nUser: {prompt}\nAssistant:"

            # 🔹 Kirim satu string utuh ke model
            response = st.session_state.chat.send_message(full_prompt)

            # 🔹 Ambil teks respons
            if hasattr(response, "text"):
                answer = response.text
            else:
                answer = str(response)

        except Exception as e:
            answer = f"Terjadi kesalahan: {e}"

    # --- Tampilkan jawaban asisten ---
    with st.chat_message("assistant"):
        st.markdown(answer)

    # --- Simpan ke riwayat ---
    st.session_state.messages.append({"role": "assistant", "content": answer})
