# Going in Rotaries

Local RAG pipeline over the Massachusetts Driver's Manual.

Built by following the [RAG From Scratch](https://github.com/langchain-ai/rag-from-scratch) tutorial by LangChain. The `notebooks/local_rag_1_to_4.ipynb` notebook mirrors the tutorial's Parts 1–4 but runs entirely on-device — no API keys required, using `all-MiniLM-L6-v2` for embeddings and `llama3.2:3b` via Ollama for generation.

`data/pages_clean.json` is the pre-processed manual produced by the ingestion scripts in `src/rag/` — front matter stripped and chapter metadata added.

## Setup

```bash
pip install -r requirements.txt
ollama pull llama3.2:3b
```

Then run the notebook from the `notebooks/` directory.
