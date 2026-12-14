import json
import math
from pathlib import Path
from openai import OpenAI

EMBED_MODEL = "nomic-embed-text"
CHUNKS_PATH = Path("data/processed/chunks.json")
INDEX_PATH = Path("data/processed/vector_index.json")

client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")


def get_embedding(text: str) -> list[float]:
    response = client.embeddings.create(model=EMBED_MODEL, input=text)
    return response.data[0].embedding


def cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
    dot = sum(a * b for a, b in zip(vec_a, vec_b))
    norm_a = math.sqrt(sum(a * a for a in vec_a))
    norm_b = math.sqrt(sum(b * b for b in vec_b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def build_vector_index() -> list[dict]:
    chunks = json.loads(CHUNKS_PATH.read_text(encoding="utf-8"))
    index_data = []
    for chunk in chunks:
        index_data.append({
            "chunk_id": chunk["chunk_id"],
            "source": chunk["source"],
            "page": chunk["page"],
            "text": chunk["text"],
            "embedding": get_embedding(chunk["text"]),
        })
    INDEX_PATH.write_text(json.dumps(index_data), encoding="utf-8")
    print(f"Built vector index with {len(index_data)} chunks.")
    return index_data


def semantic_search(query: str, top_k: int = 3, min_score: float = 0.35) -> list[dict]:
    if not INDEX_PATH.exists():
        index_data = build_vector_index()
    else:
        index_data = json.loads(INDEX_PATH.read_text(encoding="utf-8"))

    query_vec = get_embedding(query)
    scored = []
    for item in index_data:
        score = cosine_similarity(query_vec, item["embedding"])
        if score >= min_score:
            scored.append({
                "score": round(score, 3),
                "page": item["page"],
                "chunk_id": item["chunk_id"],
                "text": item["text"],
            })

    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:top_k]


if __name__ == "__main__":
    question = input("Ask a semantic question: ")
    results = semantic_search(question, top_k=3)
    if not results:
        print("No relevant information found in the handbook.")
    else:
        for i, res in enumerate(results, start=1):
            print(f"\n[{i}] Page {res['page']} | Similarity: {res['score']} | ({res['chunk_id']})")
            print(res["text"][:200] + "...")