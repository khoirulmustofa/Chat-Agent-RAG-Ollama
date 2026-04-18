import os
from dotenv import load_dotenv

# Gunakan library langchain_ollama yang baru
from langchain_ollama import OllamaLLM
from langchain_ollama import OllamaEmbeddings

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_postgres import PGVector
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Muat variabel dari file .env
load_dotenv()

# ==========================================
# KONFIGURASI (Mengambil dari .env)
# ==========================================
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://192.168.99.251:11434")
LLM_MODEL = os.getenv("LLM_MODEL", "llama3.1:8b")
DB_CONNECTION = os.getenv("DB_CONNECTION", "postgresql+psycopg://postgres:postgres@localhost:5432/rag_llm")
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "dokumen_vektor")

# Inisialisasi LLM & Embeddings menggunakan class baru
llm = OllamaLLM(model=LLM_MODEL, base_url=OLLAMA_URL)
embeddings = OllamaEmbeddings(model="nomic-embed-text", base_url=OLLAMA_URL)

# Inisialisasi koneksi Vector Store ke Postgres
vectorstore = PGVector(
    embeddings=embeddings,
    collection_name=COLLECTION_NAME,
    connection=DB_CONNECTION,
    use_jsonb=True,
)

# Ubah baris ini untuk mengambil lebih banyak data (15 teratas)
retriever = vectorstore.as_retriever(search_kwargs={"k": 15})

# Text splitter untuk memproses dokumen (Biarkan tetap seperti ini)
text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)


def chat_with_ai(pesan: str) -> str:
    """
    Fungsi untuk melakukan chat dengan AI menggunakan RAG (Retrieval Augmented Generation).
    
    Args:
        pesan: Pesan/question dari user
        
    Returns:
        str: Jawaban dari AI
    """
    system_template = (
    "Kamu adalah asisten analisis data yang cerdas. Kamu diberikan potongan data dari file CSV/Excel/PDF.\n"
    "Tugasmu: Jawab pertanyaan user dengan teliti berdasarkan konteks yang diberikan.\n"
    "Penting: Data mungkin muncul dalam format 'kolom: nilai'. Perhatikan setiap baris dengan seksama.\n"
    "Jika data ditemukan, berikan jawaban yang informatif.\n\n"
    "Konteks:\n{context}"
    )
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_template),
        ("human", "{input}"),
    ])

    # RAG Chain (LCEL)
    rag_chain = (
        {"context": retriever | (lambda docs: "\n\n".join(d.page_content for d in docs)),
         "input": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )

    # Minta jawaban AI
    jawaban = rag_chain.invoke(pesan)
    return jawaban


def process_and_store_documents(docs: list) -> list:
    """
    Memproses list of documents (dari LangChain Loaders) dan menyimpan ke vector store.
    """
    # Gunakan split_documents, BUKAN create_documents
    splits = text_splitter.split_documents(docs)
    vectorstore.add_documents(splits)
    return splits