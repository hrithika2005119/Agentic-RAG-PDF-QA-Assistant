import ollama

DEFAULT_LLM = "llama3"


def get_available_llm(preferred_model: str = DEFAULT_LLM) -> str:
    """
    Check available models in Ollama and return the preferred model or a fallback.
    """
    try:
        models_info = ollama.list()
        # Handle dict or list format across ollama versions
        models = models_info.get("models", []) if isinstance(models_info, dict) else getattr(models_info, "models", [])

        model_names = []
        for m in models:
            name = m.get("model", "") if isinstance(m, dict) else getattr(m, "model", "")
            model_names.append(name)

        # Check for preferred model first
        for name in model_names:
            if name.startswith(preferred_model):
                return preferred_model

        # Fallback to any non-embedding model
        for name in model_names:
            if not any(emb in name.lower() for emb in ["embed", "nomic", "bge"]):
                return name.split(":")[0]

    except Exception as e:
        print(f"[Warning] Error listing Ollama models: {e}")

    return preferred_model


def generate_answer(query: str, context: str, model_name: str = None) -> str:
    """
    Generate an answer to a user query using the retrieved RAG context.

    Input:
        query: User question
        context: Context text extracted from PDF chunks
        model_name: Optional model override (defaults to available LLM like llama3)

    Output:
        answer: Generated response string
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

    response = ollama.chat(
        model=model_name,
        messages=messages
    )

    return response["message"]["content"]


if __name__ == "__main__":
    sample_context = (
        "Retrieval-Augmented Generation (RAG) is a technique that combines information "
        "retrieval with large language models to generate accurate, context-aware answers."
    )
    sample_query = "What is Retrieval-Augmented Generation?"
    print(f"Testing LLM generation with query: '{sample_query}'...\n")
    ans = generate_answer(sample_query, sample_context)
    print("Answer:\n", ans)
