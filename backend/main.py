
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path

from backend.upload import upload_pdf
from rag import process_document, ask_question
from backend.chat_history import (
    initialize_database,
    create_conversation,
    save_message,
    get_all_conversations,
    get_conversation_messages,
    get_conversation,
    delete_conversation
)

app = FastAPI(
    title="PaperMind API",
    description="Agentic RAG PDF Question Answering Assistant",
    version="1.0.0"
)


@app.on_event("startup")
def startup_event():
    initialize_database()


app.state.index = None
app.state.metadata_mapping = None
app.state.conversation_id = None


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    "http://localhost:5173",
    "https://papermind-frontend-r6xo.onrender.com"
],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "message": "Welcome to PaperMind API!"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    file_path = await upload_pdf(file)

    index, metadata_mapping = process_document(file_path)

    app.state.index = index
    app.state.metadata_mapping = metadata_mapping

    conversation_id = create_conversation(
        title=file.filename,
        document_path=str(file_path)
    )

    app.state.conversation_id = conversation_id

    return {
        "message": "PDF uploaded and processed successfully!",
        "filename": file.filename,
        "chunks_indexed": index.ntotal,
        "conversation_id": conversation_id
    }


@app.post("/ask")
async def ask_document(question: str):
    if app.state.index is None:
        return {
            "error": "Please upload a PDF first."
        }

    conversation_id = app.state.conversation_id

    if conversation_id is None:
        return {
            "error": "No active conversation found."
        }

    result = ask_question(
        question,
        app.state.index,
        app.state.metadata_mapping,
        top_k=3
    )

    save_message(
        conversation_id,
        "user",
        question
    )

    save_message(
        conversation_id,
        "assistant",
        result["answer"],
        sources=result["chunks"]
    )

    return {
        "conversation_id": conversation_id,
        "question": result["query"],
        "answer": result["answer"],
        "sources": result["chunks"]
    }


@app.get("/conversations")
def list_conversations():
    return {
        "conversations": get_all_conversations()
    }


@app.get("/conversations/{conversation_id}")
def open_conversation(conversation_id: int):
    conversation = get_conversation(conversation_id)

    if conversation is None:
        return {"error": "Conversation not found."}

    messages = get_conversation_messages(conversation_id)

    pdf_path = conversation["document_path"]

    if not pdf_path or not Path(pdf_path).is_file():
        return {"error": "Original PDF file not found."}

    index, metadata_mapping = process_document(Path(pdf_path))

    app.state.index = index
    app.state.metadata_mapping = metadata_mapping
    app.state.conversation_id = conversation_id

    return {
        "conversation": conversation,
        "messages": messages
    }


# Delete conversation
@app.delete("/conversations/{conversation_id}")
def remove_conversation(conversation_id: int):
    conversation = get_conversation(conversation_id)

    if conversation is None:
        return {"error": "Conversation not found."}

    delete_conversation(conversation_id)

    # Clear active chat if the deleted conversation was open
    if app.state.conversation_id == conversation_id:
        app.state.index = None
        app.state.metadata_mapping = None
        app.state.conversation_id = None

    return {
        "message": "Conversation deleted successfully!",
        "conversation_id": conversation_id
    }
