# University RAG Assistant

A retrieval-augmented Q&A app for the Horizon University 2026–2027 Academic
Policies & Student Handbook.

## Architecture

1. **PDF extraction and chunking** — `extract_text.py` calls
   `src/extract_text.py` to extract text page by page with `pypdf` and split it
   into overlapping chunks. The default input is
   `data/raw/university_handbook.pdf`; the output is
   `data/processed/chunks.json`.
2. **Semantic vector search** — `src/vector_search.py` embeds chunks and
   questions through Ollama's OpenAI-compatible API using
   `nomic-embed-text`. It stores embeddings in
   `data/processed/vector_index.json` and ranks chunks by cosine similarity.
   The index is built automatically on the first search if it does not exist.
3. **RAG Q&A** — `src/rag_assistant.py` retrieves relevant handbook chunks and
   includes them as context for answer generation. By default, generation uses
   Ollama's `qwen2.5:3b`. It can instead use OpenAI's `gpt-4o-mini` when
   `USE_OPENAI=true` and `OPENAI_API_KEY` are set.
4. **Evaluation** — `tests/eval_rag.py` runs five example questions, checking
   retrieved pages and answer keywords (or that an unsupported question is
   refused).
5. **Streamlit UI** — `app.py` provides a chat interface with sample questions
   and expandable retrieved-source excerpts.

## Setup

Install Python dependencies:

```powershell
python -m pip install -r requirements.txt
```

Install [Ollama](https://ollama.com/) and make sure its service is running at
`http://localhost:11434`. Download the embedding model and the default local
answer model:

```powershell
ollama pull nomic-embed-text
ollama pull qwen2.5:3b
```

To use OpenAI for answer generation, create a `.env` file in the project root:

```dotenv
USE_OPENAI=true
OPENAI_API_KEY=your-api-key
```

Ollama is still required for embeddings and semantic search when using OpenAI.
Do not commit `.env` or real API keys.

## Run

Extract the PDF and create the chunk file:

```powershell
python extract_text.py
```

Optional input, output, and chunking settings:

```powershell
python extract_text.py --input data/raw/university_handbook.pdf --output data/processed/chunks.json --chunk-size 500 --overlap 80
```

Start the chat UI:

```powershell
streamlit run app.py
```

Run the evaluation script from the project root:

```powershell
$env:PYTHONPATH = (Get-Location).Path
python tests/eval_rag.py
```

Evaluation makes live embedding and chat requests, so Ollama must be running;
if OpenAI is configured, its API key and network access are also required.

## Known limitations

- `pypdf` extracts embedded/selectable text only; scanned PDFs require OCR,
  which this project does not provide.
- The PDF, chunks, and vector index are local files. The search module uses
  paths relative to the current working directory, so run commands from the
  project root.
- Embeddings always use the local Ollama `nomic-embed-text` model. OpenAI is
  currently an answer-generation option only.
- The vector index is reused when present. If the handbook, chunks, or embedding
  model changes, delete `data/processed/vector_index.json` and search again to
  rebuild it.
- Retrieval uses a fixed top-four result limit and similarity threshold; poor
  PDF extraction or a low-similarity query may lead to missing context or an
  answer refusal.
- The evaluation set contains only five fixed cases and checks expected pages
  and keywords, so it is a smoke check rather than a comprehensive quality
  benchmark.
