# Agentic RAG PDF QA Assistant

A fast, fully local, privacy-first Retrieval-Augmented Generation (RAG) assistant for querying and analyzing PDF documents using Ollama and FAISS.

---

## Architecture & Pipeline

```mermaid
flowchart TD
    A[PDF Document] --> B[PDF Processor\npymupdf]
    B --> C[Text Chunker\nSliding Window & Overlap]
    C --> D[Embeddings Generator\nOllama nomic-embed-text]
    D --> E[(FAISS Vector DB\nIndexFlatL2)]
    
    F[User Query] --> G[Query Embedding]
    G --> H[Vector Similarity Search\nTop-k Retrieval]
    E --> H
    H --> I[Relevant Chunks & Page Metadata]
    I --> J[Context Builder]
    F --> K[LLM Generator\nOllama llama3]
    J --> K
    K --> L[Answer & Source Citations]
```

---

## Features

- **100% Local & Private**: No third-party API keys or cloud dependencies. Embeddings and generative inference execute entirely on your machine via Ollama.
- **Interactive Terminal Chat**: Conversational CLI loop with automatic PDF discovery, dynamic file selection, query answering, and source inspection.
- **Fast Similarity Search**: Facebook AI Similarity Search (FAISS) vector database for sub-millisecond retrieval.
- **Semantic Source Citations**: Inspect exact text chunks and page numbers retrieved from the source document (`sources` command).
- **Modular Pipeline**: Clean, decoupled modules for PDF extraction, chunking, embedding generation, vector storage, retrieval, and LLM reasoning.

---

## Project Structure

```text
Agentic-RAG-PDF-QA-Assistant/
├── backend/
│   ├── __init__.py           # Package marker
│   ├── pdf_processor.py      # PDF text & metadata extraction (PyMuPDF)
│   ├── chunking.py           # Text cleaning & sliding window chunking
│   ├── embeddings.py         # 768-dim embeddings via nomic-embed-text
│   ├── database.py           # FAISS index creation, storage, and loading
│   ├── retriever.py          # Query embedding & top-k semantic search
│   ├── llm.py                # Grounded response synthesis via llama3
│   └── upload.py             # FastAPI upload validation & handler
├── vector_db/
│   └── pdf_index.faiss       # Local vector index storage
├── rag.py                    # Main pipeline orchestrator & interactive CLI
├── requirements.txt          # Python dependencies
├── .gitignore                # Git ignore rules
└── README.md                 # Project documentation
```

---

## Prerequisites

### 1. Ollama
Install [Ollama](https://ollama.com/) on your system and download the required models:

```bash
# Pull embedding model (768 dimensions)
ollama pull nomic-embed-text

# Pull LLM generation model
ollama pull llama3
```

Ensure Ollama is running in the background:
```bash
ollama list
```

### 2. Python Environment
Python 3.10 or 3.11 is recommended.

```bash
# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install required dependencies
pip install -r requirements.txt
```

---

## Quick Start

Launch the interactive assistant:

```bash
python rag.py
```

### Passing a Custom PDF
You can also specify a PDF document directly via command-line argument:

```bash
python rag.py /path/to/your_document.pdf
```

---

## Interactive Chat Commands

Once the assistant indexes your document, you can ask any question in plain English:

| Command | Action |
|---|---|
| `<Any Question>` | Query document and generate grounded answer |
| `sources` or `context` | Display exact chunks & page numbers used for last answer |
| `exit`, `quit`, or `q` | Exit the assistant |

### Example Session

```text
=================================================================
 Agentic RAG PDF QA Assistant - Interactive Terminal Chat
=================================================================
Enter path to PDF file: sample.pdf
=================================================================
Document: sample.pdf
Processing and indexing document...
Indexed 12 chunks into vector database successfully.
-----------------------------------------------------------------
Commands:
   - Type your question and press [Enter]
   - Type 'sources' or 'context' to view chunks from the last query
   - Type 'exit', 'quit', or 'q' to exit
=================================================================

You: What are the main findings in Section 3?

Searching and generating answer...

Assistant:
Section 3 highlights that the proposed model achieved an 88.5% mIoU...

You: sources

--------------------------------------------------
Source Chunks Used for Last Answer:
--------------------------------------------------
Page 3:
Experimental results demonstrate an 88.5% mIoU across aerial classes...
--------------------------------------------------

You: exit

Goodbye! Thanks for using Agentic RAG QA Assistant.
```

---

## Backend Modules

### `backend/pdf_processor.py`
Extracts raw text and metadata per page using `pymupdf` (`fitz`), preserving page numbers for citation tracking.

### `backend/chunking.py`
Splits normalized document text into overlapping token windows (`CHUNK_SIZE = 500`, `CHUNK_OVERLAP = 100`) to preserve context across chunk boundaries.

### `backend/embeddings.py`
Interfaces with Ollama's `nomic-embed-text` to generate dense 768-dimensional embeddings for each text chunk.

### `backend/database.py`
Manages vector storage using FAISS `IndexFlatL2` Euclidean distance index, saving index files to `vector_db/pdf_index.faiss`.

### `backend/retriever.py`
Encodes user queries into embedding space and retrieves the top-$k$ nearest neighbors from the FAISS index.

### `backend/llm.py`
Formats a strict grounded system prompt containing retrieved context and prompts Ollama's `llama3` to synthesize accurate answers.

---

## Configuration

You can customize parameters directly in the code:
- **Chunk Size / Overlap**: Configurable in [`backend/chunking.py`](file:///Users/aaronr/Desktop/PDF1/Agentic-RAG-PDF-QA-Assistant/backend/chunking.py) via `CHUNK_SIZE` and `CHUNK_OVERLAP`.
- **Top-K Chunks**: Configurable in [`rag.py`](file:///Users/aaronr/Desktop/PDF1/Agentic-RAG-PDF-QA-Assistant/rag.py) via `top_k=3` in `retrieve_context`.
- **LLM Model**: Configurable in [`backend/llm.py`](file:///Users/aaronr/Desktop/PDF1/Agentic-RAG-PDF-QA-Assistant/backend/llm.py) via `DEFAULT_LLM = "llama3"`.
