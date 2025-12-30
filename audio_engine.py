import whisper

# Load model sekali saja di awal (biar gak berat loading ulang terus)
# Gunakan 'base' untuk cepat, atau 'small' untuk lebih akurat (tapi lebih lambat)
print("Loading Whisper model...")
model = whisper.load_model("base")

def transcribe_audio(file_path):
    """
    Menerima path file audio, mengembalikan teks transkrip dan durasi.
    """
    try:
        # Proses transkripsi
        result = model.transcribe(file_path)
        
        text = result['text']
        
        # Whisper tidak otomatis kasih durasi file total secara eksplisit di output root,
        # tapi kita bisa estimasi dari segmen terakhir atau pakai library audio lain.
        # Untuk simpelnya, kita ambil timestamp akhir dari segmen terakhir.
        if result['segments']:
            duration = result['segments'][-1]['end']
        else:
            duration = 0.0
            
        return text, duration
        
    except Exception as e:
        print(f"Error di audio engine: {e}")
        return "", 0.0

# # --- TESTING AREA ---
# if __name__ == "__main__":
#     # Ganti dengan nama file audiomu kalau mau tes
#     print(transcribe_audio("contoh_suara.wav"))