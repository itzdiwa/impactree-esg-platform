
import requests


OLLAMA_BASE_URL = "http://localhost:11434"
EMBEDDING_MODEL = "nomic-embed-text"


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    """
    Generate embeddings locally using Ollama.
    Returns one vector for each input text.
    """

    if not texts:
        return []

    if any(not isinstance(text, str) or not text.strip() for text in texts):
        raise ValueError("All input texts must be non-empty strings")

    url = f"{OLLAMA_BASE_URL}/api/embed"

    try:
        response = requests.post(
            url,
            json={
                "model": EMBEDDING_MODEL,
                "input": texts,
            },
            timeout=120,
        )

        response.raise_for_status()
        data = response.json()

    except requests.RequestException as error:
        raise RuntimeError(
            f"Could not generate embeddings using Ollama: {error}"
        ) from error

    embeddings = data.get("embeddings")

    if not embeddings or len(embeddings) != len(texts):
        raise RuntimeError("Ollama returned an invalid embedding response")

    return embeddings


def generate_embedding(text: str) -> list[float]:
    """Generate an embedding for one text."""

    return generate_embeddings([text])[0]
