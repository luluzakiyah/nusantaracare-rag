import streamlit as st
import requests

# 1. Konfigurasi Halaman Utama Streamlit
st.set_page_config(
    page_title="NusantaraCare AI Assistant",
    page_icon="🤖",
    layout="centered"
)

# URL API Backend FastAPI Anda
BACKEND_URL = "http://127.0.0.1:8000/api/v1/query"

# 2. Judul Aplikasi
st.title("🤖 NusantaraCare AI Assistant")
st.markdown("---")
st.caption("Silakan tanyakan informasi operasional, kebijakan internal, atau panduan layanan NusantaraCare.")

# 3. Inisialisasi Riwayat Obrolan di Sesi Browser
if "messages" not in st.session_state:
    st.session_state.messages = []

# Menampilkan riwayat obrolan yang sudah ada
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 4. Input Kueri Pengguna via Chat Input Streamlit
if user_input := st.chat_input("Ketik pertanyaan Anda di sini..."):
    
    # Tampilkan pesan pengguna di layar
    with st.chat_message("user"):
        st.markdown(user_input)
    st.session_state.messages.append({"role": "user", "content": user_input})

    # Tampilkan indikator loading saat memproses jawaban
    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        with st.spinner("Sedang mencari dokumen dan merumuskan jawaban..."):
            try:
                # Mengirim request ke backend FastAPI dengan payload JSON 'query'
                # Ini mengunci kecocokan data agar tidak terjadi eror 422
                payload = {"query": user_input}
                response = requests.post(BACKEND_URL, json=payload, timeout=30)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    # Ambil teks jawaban (sesuaikan 'answer' dengan key kembalian agent.py Anda)
                    # Jika agent.py Anda mengembalikan string langsung atau dict dengan key lain, sesuaikan di bawah ini
                    answer = data.get("answer", data.get("response", str(data)))
                    
                    response_placeholder.markdown(answer)
                    st.session_state.messages.append({"role": "assistant", "content": answer})
                else:
                    error_msg = f"❌ Gagal mendapatkan jawaban. (Status: {response.status_code})"
                    response_placeholder.error(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})
                    
            except requests.exceptions.ConnectionError:
                error_msg = "❌ Tidak dapat terhubung ke Backend FastAPI. Pastikan Uvicorn di port 8000 sudah dinyalakan."
                response_placeholder.error(error_msg)
            except Exception as e:
                error_msg = f"❌ Terjadi kesalahan: {str(e)}"
                response_placeholder.error(error_msg)