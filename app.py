import streamlit as st
import requests

# Konfigurasi Halaman
st.set_page_config(page_title="AI Public Speaking Coach", layout="centered")

# URL Backend
API_URL = "http://127.0.0.1:8000/analyze-speech"

st.title("🎤 AI Public Speaking Feedback")
st.write("Rekam suaramu atau upload file untuk mendapatkan analisis.")

# --- TABS: Pilihan Input ---
tab1, tab2 = st.tabs(["🔴 Rekam Suara (Native)", "📂 Upload File"])

audio_data_to_send = None # Variabel penampung

# === TAB 1: REKAM LANGSUNG (FITUR BARU) ===
with tab1:
    st.info("Pastikan browser mengizinkan akses mikrofon.")
    # Ini fitur bawaan baru, tidak butuh library tambahan!
    audio_value = st.audio_input("Tekan ikon mikrofon untuk merekam")
    
    if audio_value is not None:
        # Tampilkan audio player
        # st.audio(audio_value) # (Opsional: st.audio_input sudah punya player sendiri)
        
        # Simpan data rekaman
        # Kita perlu membaca bytes-nya karena audio_value adalah file-like object
        audio_bytes = audio_value.read()
        audio_data_to_send = ("recording.wav", audio_bytes, "audio/wav")
        st.success("Audio terekam! Siap dianalisis.")

# === TAB 2: UPLOAD FILE ===
with tab2:
    uploaded_file = st.file_uploader("Pilih file audio (.wav / .mp3)", type=["wav", "mp3"])
    
    if uploaded_file is not None:
        st.audio(uploaded_file)
        uploaded_file.seek(0) # Reset pointer file ke awal
        audio_data_to_send = (uploaded_file.name, uploaded_file, uploaded_file.type)

# === TOMBOL EKSEKUSI ===
if st.button("🚀 Analisis Sekarang", type="primary"):
    if audio_data_to_send is None:
        st.warning("⚠️ Belum ada audio. Silakan rekam atau upload dulu.")
    else:
        with st.spinner("Sedang mengirim ke AI Engine... (Tunggu sebentar)"):
            try:
                # Reset pointer file jika input dari upload (untuk jaga-jaga)
                if hasattr(audio_data_to_send[1], 'seek'):
                     audio_data_to_send[1].seek(0)
                elif isinstance(audio_data_to_send[1], bytes):
                     pass # Kalau bytes aman

                files_payload = {"file": audio_data_to_send}
                
                # Tembak ke Backend
                response = requests.post(API_URL, files=files_payload)
                
                if response.status_code == 200:
                    data = response.json()
                    transcript = data.get('transcript', "Tidak ada teks terdeteksi")
                    stats = data.get('analysis', {})
                    
                    # --- TAMPILKAN HASIL ---
                    st.divider()
                    
                    st.subheader("📝 Transkripsi")
                    st.info(f'"{transcript}"')
                    
                    if stats:
                        with st.container():
                            col1, col2, col3 = st.columns(3)
                            col1.metric("WPM", f"{stats.get('wpm', 0)}")
                            col2.metric("Fillers", f"{stats.get('filler_count', 0)}")
                            col3.metric("Grammar", f"{stats.get('grammar_score', 0)}")
                        
                        st.subheader("💡 Saran")
                        st.write(stats.get('feedback', ''))
                        
                        if stats.get('grammar_issues'):
                            with st.expander("Detail Grammar"):
                                for error in stats['grammar_issues']:
                                    st.write(f"- {error['context']} -> {error['suggestion']}")
                            
                else:
                    st.error(f"Gagal: Server merespon dengan kode {response.status_code}")
                    
            except requests.exceptions.ConnectionError:
                st.error("Gagal terhubung ke Backend. Pastikan 'main.py' sudah dijalankan!")
            except Exception as e:
                st.error(f"Terjadi error: {e}")