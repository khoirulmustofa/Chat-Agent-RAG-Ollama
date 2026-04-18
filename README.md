# AI Chat Agent

Chat agent dengan RAG (Retrieval Augmented Generation) menggunakan LangChain, Ollama, dan PostgreSQL.

## Struktur File

- **agent.py** - Logika AI agent (LLM, embeddings, vector store, chat function)
- **api.py** - FastAPI endpoints

## Prerequisites

1. **Ollama** harus berjalan di `http://192.168.99.251:11434`
   - Model yang diperlukan: `llama3.1:8b` dan `nomic-embed-text`
   
2. **PostgreSQL** dengan ekstensi `pgvector` di `localhost:5432`

3. **Dependencies Python**:
   ```bash
   pip install fastapi uvicorn langchain-community langchain-core langchain-postgres langchain-text-splitters pydantic
   ```

## Cara Menjalankan

### 1. Start Server

```bash

source ai_env/bin/activate

deactivate

uvicorn api:app --reload --host 0.0.0.0 --port 8000

```

Server akan berjalan di: `http://localhost:8000`

### 2. API Endpoints

#### Chat dengan AI
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"pesan": "Pertanyaan kamu di sini"}'
```

#### Upload Dokumen
```bash
curl -X POST http://localhost:8000/api/upload \
  -F "file=@/path/to/your/file.txt"
```

### 3. API Documentation

Setelah server berjalan, akses dokumentasi interaktif di:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Konfigurasi

Edit variabel di `agent.py` sesuai kebutuhan:

```python
OLLAMA_URL = "http://192.168.99.251:11434"
LLM_MODEL = "llama3.1:8b"
DB_CONNECTION = "postgresql+psycopg://postgres:postgres@localhost:5432/postgres"
COLLECTION_NAME = "dokumen_vektor"

```

```sql
TRUNCATE TABLE langchain_pg_embedding CASCADE;
```
