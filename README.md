# Universal Document RAG Assistant

A Flask application for uploading PDF and DOCX files, searching their content, and asking questions grounded in those documents. Answers include document and page citations where available.

## Features

- PDF and DOCX document extraction, chunking, and indexing.
- Semantic search using Hugging Face sentence-transformer embeddings and FAISS.
- Grounded question answering using the Groq API.
- OCR support for scanned PDFs, with optional handwriting recognition.
- Persistent document indexes and chat history stored locally.
- Web interface and JSON endpoints for document and chat management.

## Requirements

- Python 3.10 or later.
- A Groq API key for question answering.
- Windows, macOS, or Linux. OCR and machine-learning dependencies can require additional disk space and may download models on first use.

## Setup

Create and activate a virtual environment:

```powershell
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

On macOS or Linux, activate it with:

```bash
source .venv/bin/activate
```

Install the dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r req.txt
```

### Configure the Groq API key

Set `GROQ_API_KEY` in your shell before starting the application. Do not commit credentials.

PowerShell:

```powershell
$env:GROQ_API_KEY = "your_groq_api_key"
```

macOS or Linux:

```bash
export GROQ_API_KEY="your_groq_api_key"
```

The application also accepts `LLM_API_KEY`. Other settings are optional and have defaults in `app/config/config.py`. `.env.example` contains placeholders only; an actual `.env` file is local configuration and is excluded from Git.

## Run

```bash
python run.py
```

Open [http://localhost:5000](http://localhost:5000). To change the bind address or port, set `HOST` or `PORT` in the environment. The default host is `0.0.0.0` and the default port is `5000`.

## API

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/upload` | Upload a PDF or DOCX using multipart form field `file` |
| `POST` | `/chat` | Ask a question; JSON body includes `question`, and may include `chat_id` or `document_ids` |
| `GET` | `/documents` | List indexed documents |
| `DELETE` | `/documents/<document_id>` | Delete one indexed document |
| `POST` | `/reset-documents` | Remove all indexed documents |
| `GET` | `/chats` | List saved chat sessions |
| `GET` | `/chats/<chat_id>` | Get a chat and its messages |
| `DELETE` | `/chats` | Clear chat history |
| `DELETE` | `/chats/<chat_id>` | Delete one chat |

Example chat request:

```json
{
  "question": "What is the main objective of this document?"
}
```

The response includes the answer and a `sources` array with the documents and page references used to answer it. A document must be uploaded before asking questions about its contents.

## Configuration

Settings can be provided as environment variables. Common options include:

| Variable | Default | Description |
|---|---|---|
| `GROQ_API_KEY` | — | Groq API key; required for chat |
| `LLM_MODEL` | `openai/gpt-oss-120b` | Groq model name |
| `LLM_TEMPERATURE` | `0.2` | Generation temperature |
| `LLM_MAX_TOKENS` | `1000` | Maximum answer tokens |
| `EMBEDDING_MODEL` | `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` | Embedding model |
| `VECTOR_DB_PATH` | `vector_db/db_faiss` | Local FAISS index location |
| `UPLOAD_FOLDER` | `uploads` | Local uploaded document location |
| `CHUNK_SIZE` / `CHUNK_OVERLAP` | `1000` / `200` | Text chunking parameters |
| `TOP_K` | `4` | Number of chunks retrieved for a question |
| `ENABLE_OCR` | `true` | Enable OCR for scanned PDF pages |
| `ENABLE_HANDWRITING_OCR` | `false` | Enable optional handwriting OCR |
| `HOST` / `PORT` | `0.0.0.0` / `5000` | Web server address |

Uploaded files, vector indexes, chat databases, logs, and local configuration are runtime data and are not included in the repository.

## Tests

The end-to-end test script expects the application to be running locally and requires a configured Groq API key. It uploads the sample files in `test_samples/` and resets the local document index and chat history.

In one terminal, start the app:

```bash
python run.py
```

In another terminal with the virtual environment activated, run:

```bash
python test_e2e.py
```

## Project layout

```text
app/                 Flask application, document processing, retrieval, and UI
test_samples/        Small PDF and DOCX files for end-to-end testing
create_test_document.py
generate_test_pdfs.py
req.txt              Python dependencies
run.py               Application entry point
test_e2e.py          Live end-to-end test script
```
