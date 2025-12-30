import language_tool_python
import re

# Inisialisasi tool grammar (pilih 'en-US' untuk Inggris, atau 'id' untuk Indo)
# Note: Saat pertama run, dia akan download file java kecil.
grammar_tool = language_tool_python.LanguageTool('en-US')

def count_wpm(text, duration_seconds):
    """Menghitung Words Per Minute"""
    if duration_seconds <= 0: return 0
    
    word_count = len(text.split())
    minutes = duration_seconds / 60
    wpm = word_count / minutes
    return int(wpm)

def detect_filler_words(text):
    """Mendeteksi kata pengganggu (filler words)"""
    # List kata filler (sesuaikan dengan kebutuhan)
    fillers_list = ["umm", "uh", "hmm", "like", "basically", "you know", "anu", "eung"]
    
    found_fillers = []
    count = 0
    
    # Ubah ke huruf kecil semua biar pencarian akurat
    text_lower = text.lower()
    
    for filler in fillers_list:
        # Menggunakan Regex untuk mencari kata yang berdiri sendiri
        # \b artinya batas kata, jadi "like" tidak akan terdeteksi di dalam "likely"
        matches = re.findall(r'\b' + re.escape(filler) + r'\b', text_lower)
        count += len(matches)
        if matches:
            found_fillers.append(filler)
            
    return count, list(set(found_fillers)) # Return jumlah dan jenis kata yang ditemukan

def check_grammar(text):
    """Mengecek grammar menggunakan LanguageTool"""
    matches = grammar_tool.check(text)
    
    errors = []
    for match in matches:
        errors.append({
            "message": match.message,
            "context": match.context,
            "suggestion": match.replacements[:3] # Ambil 3 saran perbaikan teratas
        })
        
    score = max(100 - (len(errors) * 5), 0) # Logika skor sederhana: Tiap error kurangi 5 poin
    return score, errors

def generate_feedback(wpm, filler_count, grammar_score):
    """Memberikan kesimpulan/saran berdasarkan data angka"""
    feedback = []
    
    # Logika Feedback Kecepatan
    if wpm < 100:
        feedback.append("Bicara Anda terlalu lambat, coba tingkatkan tempo.")
    elif wpm > 160:
        feedback.append("Bicara Anda terlalu cepat, audiens mungkin sulit mengikuti.")
    else:
        feedback.append("Kecepatan bicara Anda sudah pas (Ideal: 100-160 WPM).")
        
    # Logika Feedback Filler
    if filler_count > 3:
        feedback.append(f"Terdeteksi {filler_count} kali penggunaan filler words. Coba ganti dengan jeda diam.")
    
    # Logika Feedback Grammar
    if grammar_score < 70:
        feedback.append("Perhatikan tata bahasa Anda, ada beberapa kesalahan struktur.")
        
    return " ".join(feedback)

# --- FUNGSI UTAMA (Ini yang akan dipanggil teman Backend) ---
def analyze_text(text, duration_seconds):
    # 1. Hitung WPM
    wpm = count_wpm(text, duration_seconds)
    
    # 2. Cek Filler
    filler_count, filler_types = detect_filler_words(text)
    
    # 3. Cek Grammar
    grammar_score, grammar_errors = check_grammar(text)
    
    # 4. Buat Kesimpulan
    feedback_summary = generate_feedback(wpm, filler_count, grammar_score)
    
    # Output Dictionary (Format JSON)
    result = {
        "wpm": wpm,
        "filler_count": filler_count,
        "filler_words_found": filler_types,
        "grammar_score": grammar_score,
        "grammar_issues": grammar_errors,
        "feedback": feedback_summary
    }
    
    return result

# --- AREA TESTING (Biar kamu bisa coba sendiri tanpa nunggu teman lain) ---
if __name__ == "__main__":
    # Contoh data pura-pura (Dummy Data)
    sample_text = "Hello everyone umm I would like to basically present about AI."
    sample_duration = 5.0 # detik
    
    print("Sedang menganalisis...")
    hasil = analyze_text(sample_text, sample_duration)
    
    import json
    print(json.dumps(hasil, indent=4))