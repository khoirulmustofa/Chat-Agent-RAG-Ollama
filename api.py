from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
import shutil
import os

# Import semua pembaca dokumen yang sudah kita bahas
from langchain_community.document_loaders import (
    PyPDFLoader, 
    Docx2txtLoader, 
    UnstructuredExcelLoader,
    CSVLoader,
    TextLoader
)

# Sesuaikan nama import fungsi dari agent.py
from agent import chat_with_ai, process_and_store_documents

app = FastAPI(title="AI Chat Agent API")

class ChatRequest(BaseModel):
    pesan: str

@app.get("/")
async def root():
    
    return {"pesan": "Selamat datang di API Chat Agent AI. Buka /docs untuk dokumentasi."}

@app.post("/api/chat")
async def chat_dengan_ai(request: ChatRequest):
    try:
        jawaban = chat_with_ai(request.pesan)
        return {"status": "sukses", "jawaban": jawaban}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==========================================
# ENDPOINT UPLOAD (SUDAH SUPPORT PDF, DOCX, XLSX, CSV, TXT)
# ==========================================
@app.post("/api/upload")
async def upload_dokumen(file: UploadFile = File(...)):
    file_location = f"./temp_{file.filename}"
    try:
        # 1. Simpan file sementara
        with open(file_location, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # 2. Deteksi ekstensi file
        ext = os.path.splitext(file.filename)[1].lower()

        # 3. Pilih Loader yang tepat berdasarkan ekstensi
        if ext == ".pdf":
            loader = PyPDFLoader(file_location)
        elif ext == ".docx":
            loader = Docx2txtLoader(file_location)
        elif ext in [".xlsx", ".xls"]:
            loader = UnstructuredExcelLoader(file_location)
        elif ext == ".csv":
            loader = CSVLoader(file_location)
        elif ext == ".txt":
            loader = TextLoader(file_location, encoding="utf-8")
        else:
            raise ValueError(f"Format file {ext} tidak didukung oleh sistem.")

        # 4. Ekstrak teks dari file menggunakan Loader
        docs = loader.load()

        # 5. Potong dan simpan ke PostgreSQL (lewat fungsi di agent.py)
        process_and_store_documents(docs)

        # 6. Hapus file sementara agar server tidak penuh
        os.remove(file_location)

        return {
            "status": "sukses", 
            "pesan": f"File {file.filename} berformat {ext} berhasil dibaca dan masuk ke otak AI!"
        }

    except Exception as e:
        # Pastikan file sementara tetap dihapus jika terjadi error
        if os.path.exists(file_location):
            os.remove(file_location)
        raise HTTPException(status_code=500, detail=str(e))