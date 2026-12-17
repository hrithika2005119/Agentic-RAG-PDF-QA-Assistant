
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise RuntimeError("GROQ_API_KEY is missing from the .env file.")

client = Groq(api_key=api_key)

DEFAULT_LLM = "openai/gpt-oss-120b"


def get_available_llm(preferred_model: str = DEFAULT_LLM) -> str:
    """
    Return the configured Groq model.
    """
    return preferred_model


def generate_answer(query: str, context: str, model_name: str = None) -> str:
    """
    Generate an answer using retrieved RAG context.
    """

    if model_name is None:
        model_name = get_available_llm()

    system_prompt = (
        "You are an intelligent, helpful RAG QA Assistant. "
        "Answer the user's question accurately using ONLY the provided context below. "
        "If the answer cannot be found in the context, politely state that the information "
        "is not mentioned in the document.\n\n"
        f"--- CONTEXT ---\n{context}\n--- END CONTEXT ---"
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": query}
    ]

    response = client.chat.completions.create(
        model=model_name,
        messages=messages,
        temperature=0.2
    )

    return response.choices[0].message.content


if __name__ == "__main__":
    sample_context = (
        "Retrieval-Augmented Generation (RAG) is a technique that combines "
        "information retrieval with large language models to generate "
        "accurate, context-aware answers."
    )

    sample_query = "What is Retrieval-Augmented Generation?"

    print("Testing Groq LLM generation...\n")

    answer = generate_answer(sample_query, sample_context)

    print("Answer:\n", answer)
