# Quick Start Guide: Using Local Embeddings

## Why Local Embeddings?

The Gemini Embedding API has rate limits on the free tier. To avoid these limits during development and testing, you can use local HuggingFace embeddings instead.

## Setup

1. Install the required dependency:
```bash
cd LLM
.\venv\Scripts\activate
pip install sentence-transformers
```

2. Replace `rag_pipeline.py` with `rag_pipeline_local.py`:
```bash
# Backup original
copy rag_pipeline.py rag_pipeline_backup.py

# Use local version
copy rag_pipeline_local.py rag_pipeline.py
```

3. Start the server:
```bash
uvicorn main:app --reload --port 8000
```

## Trade-offs

### Local Embeddings (HuggingFace)
✅ No API rate limits
✅ No API costs
✅ Works offline
❌ Slower than API (first time load)
❌ Requires ~500MB model download (one-time)

### API Embeddings (Gemini)
✅ Faster
✅ Better quality
❌ Rate limits (free tier)
❌ Requires internet

## Testing

Run the test script:
```bash
python test_rag_local.py
```

Expected output:
```
--- Initializing RAG ---
Ingested X chunks from LLM/sample_sales_data.csv
--- Running Query: What is the total sales amount? ---
Raw Answer: ...
Formatted: {...}
```

## Switching Back to API Embeddings

When you're ready to use API embeddings (e.g., in production), restore the original:
```bash
copy rag_pipeline_backup.py rag_pipeline.py
```
