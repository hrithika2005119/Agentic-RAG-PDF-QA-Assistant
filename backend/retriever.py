
import numpy as np
from google import genai
from dotenv import load_dotenv
import os

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise RuntimeError("GEMINI_API_KEY is missing from the .env file.")

client = genai.Client(api_key=api_key)

MODEL_NAME = "gemini-embedding-001"


def generate_query_embedding(query: str):
    response = client.models.embed_content(
        model=MODEL_NAME,
        contents=query,
        config={
            "output_dimensionality": 768,
            "task_type": "RETRIEVAL_QUERY"
        }
    )

    embedding = response.embeddings[0].values

    embedding = np.array(
        embedding,
        dtype=np.float32
    )

    return embedding


def search(index, query_embedding, top_k=5):
    query_embedding = np.array(
        [query_embedding],
        dtype=np.float32
    )

    distances, indices = index.search(
        query_embedding,
        top_k
    )

    return indices[0], distances[0]


def get_relevant_chunks(indices, metadata_mapping):
    relevant_chunks = []

    for index in indices:
        if index == -1:
            continue

        chunk = metadata_mapping[int(index)]
        relevant_chunks.append(chunk)

    return relevant_chunks


if __name__ == "__main__":
    query = "What is the refund policy?"

    query_embedding = generate_query_embedding(query)

    print("Query embedding shape:", query_embedding.shape)
    print("Vector length:", len(query_embedding))
