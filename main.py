from fastapi import FastAPI, UploadFile, File
import shutil
import os

# Import modul buatanmu sendiri
import audio_engine
import nlp_engine

app = FastAPI()

@app.post("/analyze-speech")
async def analyze_speech(file: UploadFile = File(...)):
    # 1. Simpan file upload sementara
    temp_filename = f"temp_{file.filename}"
    with open(temp_filename, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    try:
        # 2. Panggil Audio Engine (Transkripsi)
        transcript, duration = audio_engine.transcribe_audio(temp_filename)
        
        # 3. Panggil NLP Engine (Analisis)
        # Pastikan nlp_engine.py ada di folder yang sama
        analysis_result = nlp_engine.analyze_text(transcript, duration)
        
        # 4. Gabungkan hasil
        response = {
            "filename": file.filename,
            "transcript": transcript,
            "duration": duration,
            "analysis": analysis_result
        }
        
        return response
        
    finally:
        # Bersihkan file temp biar harddisk gak penuh
        if os.path.exists(temp_filename):
            os.remove(temp_filename)

# Cara jalanin server nanti di terminal:
# uvicorn main:app --reload