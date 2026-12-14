import json
import re
from pathlib import Path

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "in", "on", "at",
    "to", "for", "of", "and", "or", "how", "what", "when", "where",
    "can", "i", "do", "does", "my", "about", "with", "from", "by",
}


def tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [w for w in words if w not in STOPWORDS]


def load_chunks(path: str = "data/processed/chunks.json") -> list[dict]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def search_chunks(query: str, chunks: list[dict], top_k: int = 3) -> list[dict]:
    query_terms = set(tokenize(query))
    if not query_terms:
        return []

    scored = []
    for chunk in chunks:
        chunk_words = tokenize(chunk["text"])
        if not chunk_words:
            continue
        unique_hits = sum(1 for term in query_terms if term in chunk_words)
        total_hits = sum(chunk_words.count(term) for term in query_terms)
        score = (unique_hits * 3) + total_hits

        if score > 0:
            scored.append({
                "score": score,
                "page": chunk["page"],
                "chunk_id": chunk["chunk_id"],
                "source": chunk["source"],
                "text": chunk["text"],
            })

    scored.sort(key=lambda item: item["score"], reverse=True)
    return scored[:top_k]


if __name__ == "__main__":
    chunks = load_chunks()
    question = input("Ask a question about the handbook: ")
    results = search_chunks(question, chunks, top_k=3)

    if not results:
        print("No matching chunks found.")
    else:
        for i, item in enumerate(results, start=1):
            print(f"\n[{i}] Page {item['page']} | Score: {item['score']} | ({item['chunk_id']})")
            print(item["text"][:220] + "...")