import os
from dotenv import load_dotenv

load_dotenv()

# LLM Configuration
GROQ_API_KEY = os.environ.get("GROQ_API_KEY") or os.environ.get("LLM_API_KEY", "")
LLM_MODEL = os.environ.get("LLM_MODEL", "openai/gpt-oss-120b")
LLM_TEMPERATURE = float(os.environ.get("LLM_TEMPERATURE", "0.2"))
LLM_MAX_TOKENS = int(os.environ.get("LLM_MAX_TOKENS", "1000"))

# Query Rewriting Configuration (First LLM Stage - before Embedding Model)
ENABLE_QUERY_REWRITING = os.environ.get("ENABLE_QUERY_REWRITING", "true").lower() == "true"
QUERY_REWRITE_MODEL = os.environ.get("QUERY_REWRITE_MODEL", LLM_MODEL)
QUERY_REWRITE_TEMPERATURE = float(os.environ.get("QUERY_REWRITE_TEMPERATURE", "0.3"))
QUERY_REWRITE_MAX_TOKENS = int(os.environ.get("QUERY_REWRITE_MAX_TOKENS", "200"))

# Embeddings & Vector Store Configuration
EMBEDDING_MODEL = os.environ.get("EMBEDDING_MODEL", "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
DB_FAISS_PATH = os.environ.get("VECTOR_DB_PATH", os.environ.get("DB_FAISS_PATH", "vector_db/db_faiss"))
UPLOAD_FOLDER = os.environ.get("UPLOAD_FOLDER", "uploads")
DATA_PATH = os.environ.get("DATA_PATH", "data/")

# Chunking & Retrieval Parameters
CHUNK_SIZE = int(os.environ.get("CHUNK_SIZE", "1000"))
CHUNK_OVERLAP = int(os.environ.get("CHUNK_OVERLAP", "200"))
TOP_K = int(os.environ.get("TOP_K", "4"))

# Upload Constraints
ALLOWED_EXTENSIONS = {"pdf", "docx"}
MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50 MB limit

# OCR Configuration (PaddleOCR - CPU, multilingual, optional for scanned/image PDFs)
ENABLE_OCR = os.environ.get("ENABLE_OCR", "true").lower() == "true"
OCR_LANG = os.environ.get("OCR_LANG", "en")  # PaddleOCR lang code: en, ch, french, german, korean, japan, arabic, hindi, etc.
OCR_USE_GPU = os.environ.get("OCR_USE_GPU", "false").lower() == "true"
OCR_MODEL_TYPE = os.environ.get("OCR_MODEL_TYPE", "mobile")  # mobile (light, 8GB RAM) | server
OCR_MIN_TEXT_THRESHOLD = int(os.environ.get("OCR_MIN_TEXT_THRESHOLD", "20"))  # min chars per page to skip OCR

# Handwriting OCR Configuration (TrOCR - English only, CPU, optional fallback)
ENABLE_HANDWRITING_OCR = os.environ.get("ENABLE_HANDWRITING_OCR", "false").lower() == "true"
HANDWRITING_MODEL = os.environ.get("HANDWRITING_MODEL", "microsoft/trocr-base-handwritten")
HANDWRITING_DEVICE = os.environ.get("HANDWRITING_DEVICE", "cpu")