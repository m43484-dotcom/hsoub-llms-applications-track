import os
from dotenv import load_dotenv
from openai import OpenAI
from src.vector_search import semantic_search

load_dotenv()


def get_client_and_model() -> tuple[OpenAI, str]:
    if os.getenv("USE_OPENAI", "false").lower() == "true" and os.getenv("OPENAI_API_KEY"):
        return OpenAI(api_key=os.getenv("OPENAI_API_KEY")), "gpt-4o-mini"

    return OpenAI(base_url="http://localhost:11434/v1", api_key="ollama"), "qwen2.5:3b"


def build_context(results: list[dict]) -> str:
    return "\n\n---\n\n".join(
        f"[Page {item['page']}]\n{item['text']}" for item in results
    )


def ask_assistant(question: str, min_score: float = 0.45) -> dict:
    results = semantic_search(question, top_k=4, min_score=min_score)
    if not results:
        return {
            "answer": "I do not have enough information in the handbook to answer this question.",
            "sources": [],
        }

    context = build_context(results)
    client, model_name = get_client_and_model()

    response = client.chat.completions.create(
        model=model_name,
        temperature=0.2,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a helpful university assistant. Answer ONLY using the provided handbook excerpts. "
                    "Always cite the exact Page number(s). If the answer is not clearly stated in the excerpts, "
                    "say: 'I do not have enough information in the handbook to answer this question. Read all table rows and rules carefully to match the exact condition asked, and treat ChatGPT as generative AI.'"
                ),
            },
            {
                "role": "user",
                "content": f"Handbook excerpts:\n{context}\n\nStudent question: {question}",
            },
        ],
    )
    return {
        "answer": response.choices[0].message.content,
        "sources": results,
    }


if __name__ == "__main__":
    question = input("Ask the University RAG Assistant: ")
    output = ask_assistant(question)
    print("\n--- Answer ---")
    print(output["answer"])