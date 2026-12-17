import sys
from pathlib import Path

# Add backend directory to sys.path so modules can be imported
backend_dir = Path(__file__).resolve().parent / "backend"
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from backend.pdf_processor import extract_text
from backend.chunking import split_chunks
from backend.embeddings import generate_embeddings
from backend.database import create_index, add_embeddings, save_index
from backend.retriever import (
    generate_query_embedding,
    search,
    get_relevant_chunks
)
try:
    from backend.llm import generate_answer
except ImportError:
    generate_answer = None


VECTOR_DB_PATH = "vector_db/pdf_index.faiss"


def process_document(pdf_path: Path):
    """
    Process a PDF and store its embeddings in FAISS.

    Input:
        pdf_path: Path to the PDF file

    Output:
        index: FAISS index
        metadata_mapping: Mapping between vector index and PDF chunks
    """

    # 1. Extract text from PDF
    pages = extract_text(pdf_path)

    # 2. Split PDF text into chunks
    chunks = split_chunks(pages)

    # 3. Generate embeddings for each chunk
    embeddings = generate_embeddings(chunks)

    # 4. Create FAISS index
    embedding_dimension = len(embeddings[0])
    index = create_index(embedding_dimension)

    # 5. Add embeddings to FAISS
    add_embeddings(index, embeddings)

    # 6. Create mapping between FAISS index and original chunks
    metadata_mapping = {
        i: chunk for i, chunk in enumerate(chunks)
    }

    # 7. Save FAISS index
    save_index(index, VECTOR_DB_PATH)

    return index, metadata_mapping


def build_context(relevant_chunks):
    """
    Combine retrieved chunks into context for the LLM.

    Input:
        relevant_chunks: List of chunks returned by retriever.py

    Output:
        context: Combined text
    """

    context = ""

    for chunk in relevant_chunks:
        context += (
            f"Page {chunk['page']}:\n"
            f"{chunk['text']}\n\n"
        )

    return context


def retrieve_context(query, index, metadata_mapping, top_k=5):
    """
    Retrieve relevant PDF chunks for a user question.

    Input:
        query: User question
        index: FAISS index
        metadata_mapping: Chunk metadata
        top_k: Number of chunks to retrieve

    Output:
        relevant_chunks: List of relevant PDF chunks
    """

    # Generate embedding for user's question
    query_embedding = generate_query_embedding(query)

    # Search FAISS
    indices, distances = search(
        index,
        query_embedding,
        top_k
    )

    # Get original PDF chunks
    relevant_chunks = get_relevant_chunks(
        indices,
        metadata_mapping
    )

    return relevant_chunks


def ask_question(query, index, metadata_mapping, top_k=5, model_name=None):
    """
    Retrieve relevant chunks, construct context, and generate an answer using the LLM.

    Output:
        result: Dictionary containing query, answer, context, and retrieved chunks
    """
    relevant_chunks = retrieve_context(query, index, metadata_mapping, top_k=top_k)
    context = build_context(relevant_chunks)

    if generate_answer:
        answer = generate_answer(query, context, model_name=model_name)
    else:
        answer = "LLM module not available."

    return {
        "query": query,
        "answer": answer,
        "context": context,
        "chunks": relevant_chunks
    }


def select_pdf_document(provided_path: Path = None) -> Path:
    """
    Prompt the user to select or provide a PDF file at the start of the session.
    """
    if provided_path:
        path = Path(provided_path).expanduser().resolve()
        if path.is_file() and path.suffix.lower() == ".pdf":
            return path
        print(f"[Warning] Provided path '{provided_path}' is not a valid PDF file.")

    # Search for available PDFs in common local folders
    discovered = []
    seen = set()

    search_dirs = [Path("documents"), Path(".")]
    for sdir in search_dirs:
        if sdir.exists():
            for f in sorted(sdir.glob("*.pdf")):
                resolved = f.resolve()
                if resolved not in seen and f.is_file():
                    seen.add(resolved)
                    discovered.append(f)

    print("=" * 65)
    print(" Agentic RAG PDF QA Assistant - Interactive Terminal Chat")
    print("=" * 65)

    if discovered:
        print("Discovered PDF documents in workspace:")
        for idx, pdf in enumerate(discovered, start=1):
            print(f"  [{idx}] {pdf.name}")
        print("  [0] Enter a custom file path or drag-and-drop a PDF")
        print("-" * 65)

    while True:
        try:
            prompt_text = "Select a PDF [number or file path]: " if discovered else "Enter path to PDF file: "
            user_input = input(prompt_text).strip().strip("'\"")

            if not user_input:
                continue

            if user_input.lower() in ["exit", "quit", "q"]:
                return None

            # Choice from numbered list
            if discovered and user_input.isdigit():
                choice = int(user_input)
                if 1 <= choice <= len(discovered):
                    return discovered[choice - 1].resolve()
                elif choice == 0:
                    custom_path = input("Enter full path or drag-and-drop PDF: ").strip().strip("'\"")
                    path = Path(custom_path).expanduser().resolve()
                    if path.is_file() and path.suffix.lower() == ".pdf":
                        return path
                    print(f"[Error] File not found or not a PDF: '{custom_path}'\n")
                    continue
                else:
                    print(f"[Error] Please enter a number between 1 and {len(discovered)} (or 0).\n")
                    continue

            # Direct file path entry or drag-and-drop
            path = Path(user_input).expanduser().resolve()
            if path.is_file() and path.suffix.lower() == ".pdf":
                return path
            else:
                print(f"[Error] File not found or not a PDF: '{user_input}'. Please try again.\n")

        except (KeyboardInterrupt, EOFError):
            print("\nSession aborted.")
            return None


def start_interactive_chat(pdf_path: Path = None):
    """
    Start an interactive terminal chat loop for Q&A with a PDF document.
    """
    if pdf_path is None and len(sys.argv) > 1:
        pdf_path = Path(sys.argv[1])

    selected_pdf = select_pdf_document(pdf_path)
    if not selected_pdf:
        return

    print("\n" + "=" * 65)
    print(f"Document: {selected_pdf.name}")
    print(f"Path: {selected_pdf}")
    print("Processing and indexing document...")

    index, metadata_mapping = process_document(selected_pdf)

    print(f"Indexed {index.ntotal} chunks into vector database successfully.")
    print("-" * 65)
    print("Commands:")
    print("   - Type your question and press [Enter]")
    print("   - Type 'sources' or 'context' to view chunks from the last query")
    print("   - Type 'exit', 'quit', or 'q' to exit")
    print("=" * 65)

    last_result = None

    while True:
        try:
            query = input("\nYou: ").strip()
            if not query:
                continue

            if query.lower() in ["exit", "quit", "q"]:
                print("\nGoodbye! Thanks for using Agentic RAG QA Assistant.\n")
                break

            if query.lower() in ["sources", "context"]:
                if last_result and last_result.get("context"):
                    print("\n" + "-" * 50)
                    print("Source Chunks Used for Last Answer:")
                    print("-" * 50)
                    print(last_result["context"].strip())
                    print("-" * 50)
                else:
                    print("\n[Notice] No previous question has been asked yet.")
                continue

            print("\nSearching and generating answer...")
            last_result = ask_question(query, index, metadata_mapping, top_k=3)

            print("\nAssistant:")
            print(last_result["answer"])

        except (KeyboardInterrupt, EOFError):
            print("\n\nSession ended. Goodbye!\n")
            break
        except Exception as e:
            print(f"\n[Error] Failed to process query: {e}")


if __name__ == "__main__":
    start_interactive_chat()

