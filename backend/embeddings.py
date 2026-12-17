
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise RuntimeError("GEMINI_API_KEY is missing from the .env file.")

client = genai.Client(api_key=api_key)

MODEL_NAME = "gemini-embedding-001"


def generate_embeddings(chunks):
    embeddings = []

    for chunk in chunks:
        response = client.models.embed_content(
            model=MODEL_NAME,
            contents=chunk["text"],
            config={
                "output_dimensionality": 768,
                "task_type": "RETRIEVAL_DOCUMENT"
            }
        )

        embeddings.append(response.embeddings[0].values)

    return embeddings


if __name__ == "__main__":
    sample_chunks = [
        {"chunk_id": 1, "page": 1, "text": "Python is a programming language."},
        {"chunk_id": 2, "page": 1, "text": "Ollama runs AI models locally."},
        {"chunk_id": 3, "page": 2, "text": "Embeddings convert text into numbers."}
    ]

    embeddings = generate_embeddings(sample_chunks)

    print(f"Number of embeddings: {len(embeddings)}")
    print(f"First embedding: {embeddings[0]}")
    print(f"Vector length: {len(embeddings[0])}")
