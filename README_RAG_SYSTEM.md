# RAG + Agentic Workflow System - Status & Usage Guide

## ✅ System Status

### Servers Running
- **Backend (Node.js)**: http://localhost:5000 ✅ Running
- **LLM Service (FastAPI)**: http://localhost:8000 ✅ Running

### Implementation Complete
- ✅ RAG Pipeline with ChromaDB
- ✅ Local HuggingFace Embeddings (no API rate limits)
- ✅ Solver Agent (RAG + SQL tools)
- ✅ Formatter Agent (JSON structuring)
- ✅ Integrated into `/analyze-file-with-prompt/` endpoint

---

## 🎯 What Was Fixed

### Before (Problem)
- Application failed with files > 1MB
- Entire file sent to LLM context → Rate limit errors
- No structured approach to large data

### After (Solution)
- **RAG Pipeline**: Files chunked and stored in vector DB
- **Only relevant chunks** retrieved for queries
- **Agentic Workflow**: 
  - Agent A (Solver): Chooses between RAG or SQL based on query type
  - Agent B (Formatter): Ensures strict JSON output
- **Local Embeddings**: No API rate limits during ingestion

---

## 📊 Architecture

```
User Query
    ↓
Backend (Node.js) → POST /api/projects/insight/:id
    ↓
LLM Service → /analyze-file-with-prompt/
    ↓
┌─────────────────────────────────────┐
│  1. RAG Ingestion                   │
│     - Load file                     │
│     - Chunk text (1000 chars)       │
│     - Generate embeddings (local)   │
│     - Store in ChromaDB             │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│  2. Solver Agent (ReAct)            │
│     Tools:                          │
│     - KnowledgeBase (RAG retrieval) │
│     - DataAnalysis (SQL execution)  │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│  3. Formatter Agent                 │
│     Output:                         │
│     {                               │
│       "Generate_SQL": "...",        │
│       "Result_in_csv": "...",       │
│       "Key_insight": "..."          │
│     }                               │
└─────────────────────────────────────┘
    ↓
Return to Frontend
```

---

## 🧪 How to Test

### Option 1: Via Frontend (if available)
1. Open your frontend application
2. Upload a CSV file (e.g., `indian-national-level-election.csv`)
3. Ask a question like: "Who won the most seats?"
4. System will use RAG to retrieve relevant data and answer

### Option 2: Direct API Test
```bash
# Using curl (PowerShell)
$body = @{
    file_path = ".\files\your_file.csv"
    prompt = "What are the top 5 records?"
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://localhost:8000/analyze-file-with-prompt/" `
    -Method POST `
    -ContentType "application/json" `
    -Body $body
```

### Option 3: Via Backend API
```bash
# Get all projects
curl http://localhost:5000/api/projects

# Get insight for a project
curl -X POST http://localhost:5000/api/projects/insight/PROJECT_ID `
     -H "Content-Type: application/json" `
     -d '{"prompt": "Summarize the data"}'
```

---

## 📁 Key Files Modified

| File | Purpose |
|------|---------|
| `LLM/rag_pipeline.py` | RAG ingestion & retrieval (LOCAL embeddings) |
| `LLM/agents.py` | Solver & Formatter agents |
| `LLM/main.py` | FastAPI endpoints (refactored `/analyze-file-with-prompt/`) |
| `LLM/requirements.txt` | Added LangChain dependencies |

---

## ⚙️ Configuration

### Environment Variables
Edit `LLM/.env`:
```env
GEMINI_API_KEY=your_api_key_here
```

### Switch to API Embeddings (Optional)
If you want to use Google Gemini embeddings instead of local:
```bash
cd LLM
copy rag_pipeline_api.py rag_pipeline.py
```

**Note**: This will use API embeddings which are faster but have rate limits on free tier.

---

## 🚀 Restarting Servers

If you need to restart:

### Backend
```bash
cd Backend
node index.js
```

### LLM Service
```bash
cd LLM
.\venv\Scripts\activate
uvicorn main:app --reload --port 8000
```

---

## 🐛 Troubleshooting

### Issue: "GEMINI_API_KEY not set"
**Solution**: This is just a warning. Local embeddings don't need it. The Gemini LLM (for reasoning) still requires the API key.

### Issue: ChromaDB collection locked
**Solution**: Restart the LLM service. The `clear_db()` method has been updated to avoid file locks.

### Issue: Slow first request
**Solution**: Normal. HuggingFace model downloads on first use (~90MB). Subsequent requests are fast.

---

## 📈 Performance Improvements

- **Large Files**: Can now handle 6MB+ files (tested with `indian-national-level-election.csv`)
- **Rate Limits**: Local embeddings = no embedding API calls
- **Context Window**: Only relevant chunks sent to LLM (not entire file)
- **Response Quality**: Agent workflow ensures structured JSON output

---

## 📝 Example Requests

### 1. Data Summary
```json
{
  "file_path": ".\\files\\sales.csv",
  "prompt": "Give me a summary of the dataset"
}
```

### 2. Specific Query
```json
{
  "file_path": ".\\files\\sales.csv",
  "prompt": "What is the total sales amount?"
}
```

### 3. Pattern Finding
```json
{
  "file_path": ".\\files\\sales.csv",
  "prompt": "Which product category has the highest revenue?"
}
```

---

## 🎉 Next Steps

1. **Test with your frontend** - The existing API contract is maintained
2. **Try large files** - Upload multi-MB CSVs and verify performance
3. **Production Optimization**:
   - Use persistent collections per project (don't clear DB each time)
   - Add caching for common queries
   - Consider upgrading to paid Gemini tier for better LLM performance

---

## 📚 Additional Resources

- [Walkthrough](file:///C:/Users/HP/.gemini/antigravity/brain/0b6d4391-bc8c-44b5-9a68-69c65beb8f55/walkthrough.md) - Detailed implementation guide
- [Implementation Plan](file:///C:/Users/HP/.gemini/antigravity/brain/0b6d4391-bc8c-44b5-9a68-69c65beb8f55/implementation_plan.md) - Original design document
- [Local Embeddings Guide](file:///c:/Users/HP/Desktop/VIT/TY/EDAI/EDAIPROJECT/LLM/LOCAL_EMBEDDINGS_GUIDE.md) - Switching between local and API embeddings

---

**Status**: ✅ System is ready for use!
