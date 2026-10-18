import ollama

def load_model():
    model_name = "nomic-embed-text"

    models_info = ollama.list()
    models = models_info.get("models", []) if isinstance(models_info, dict) else getattr(models_info, "models", [])

    for m in models:
        name = m.get("model", "") if isinstance(m, dict) else getattr(m, "model", "")
        if name.startswith(model_name):
            return model_name

    raise RuntimeError(f"{model_name} is not available in Ollama.")

def generate_embeddings(chunks):
    model_name = load_model()

    embeddings = []

    for chunk in chunks:
        response = ollama.embed(
            model = model_name, 
            input = chunk["text"]
            )
        embeddings.append(response["embeddings"][0])

    return embeddings

if __name__ == "__main__":
    sample_chunks = [
        {"chunk_id": 1, "page": 1, "text":"Python is a programming language."}, 
        {"chunk_id": 2, "page": 1, "text":"Ollama runs AI models locally."} ,
        {"chunk_id": 3, "page": 2, "text": "Embeddings convert text into numbers."}
                    ]
    
    embeddings = generate_embeddings(sample_chunks)

    print(f"Number of embeddings:{len(embeddings)}")
    print(f"First embedding:{embeddings[0]}")
    print(f"Vector length:{len(embeddings[0])}")