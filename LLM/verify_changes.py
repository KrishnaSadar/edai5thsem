import os
import sys
import time
import shutil
import logging
from langchain.schema import Document

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("verification")

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Mock API Key for agents.py to load without error
os.environ["GEMINI_API_KEY"] = "dummy_key"

from rag_pipeline import RAGPipeline
from agents import get_solver_agent

def test_multilingual_prompt():
    print("\n🧪 Testing Multilingual Prompt...")
    rag = RAGPipeline(persist_directory="./chroma_db_test_multi")
    agent_executor = get_solver_agent(rag, df=None)
    
    # Access the prompt template
    prompt_template = agent_executor.agent.runnable.get_prompts()[0].template
    
    expected_instruction = "IMPORTANT: You must answer in the SAME LANGUAGE as the user's question."
    
    if expected_instruction in prompt_template:
        print("✅ Multilingual instruction found in prompt!")
    else:
        print("❌ Multilingual instruction MISSING in prompt!")
        print(f"Prompt content:\n{prompt_template}")

    # Clean up
    if os.path.exists("./chroma_db_test_multi"):
        shutil.rmtree("./chroma_db_test_multi")

def test_rag_optimization():
    print("\n🧪 Testing RAG Optimization (Ingestion & Filtering)...")
    
    # Create a dummy CSV
    test_file = "test_data.csv"
    with open(test_file, "w") as f:
        f.write("id,text\n1,This is a test document for RAG optimization.\n2,It contains some sample data.")
    
    db_dir = "./chroma_db_test_opt"
    if os.path.exists(db_dir):
        shutil.rmtree(db_dir)
        
    rag = RAGPipeline(persist_directory=db_dir)
    
    # 1. First Ingestion
    print("   -> First Ingestion...")
    start = time.time()
    rag.ingest_file(test_file)
    duration_1 = time.time() - start
    print(f"   -> Took {duration_1:.4f}s")
    
    # 2. Check if data exists
    ids = rag.vector_store.get(where={"source": test_file})["ids"]
    print(f"   -> Found {len(ids)} chunks for {test_file}")
    
    if len(ids) == 0:
        print("❌ Ingestion failed!")
        return

    # 3. Simulate Second Request (Logic from main.py)
    print("   -> Simulating Second Request (Check before ingest)...")
    start = time.time()
    
    # Logic copied from main.py optimization
    existing_docs = rag.vector_store.get(where={"source": test_file})
    if not existing_docs or len(existing_docs["ids"]) == 0:
        rag.ingest_file(test_file)
    else:
        print("   -> ✅ Skipping ingestion (File exists)")
        
    duration_2 = time.time() - start
    print(f"   -> Took {duration_2:.4f}s")
    
    if duration_2 < 1.0 and duration_2 < duration_1:
        print("✅ Optimization Verified: Re-ingestion skipped!")
    else:
        print("⚠️ Warning: Re-ingestion logic might be slow or failed.")

    # 4. Test Filtering
    print("   -> Testing Retrieval with Filter...")
    retriever = rag.get_retriever(filter={"source": test_file})
    docs = retriever.get_relevant_documents("test document")
    if len(docs) > 0:
        print(f"✅ Retrieval successful with filter! Found {len(docs)} docs.")
    else:
        print("❌ Retrieval failed with filter.")

    # Clean up
    if os.path.exists(db_dir):
        shutil.rmtree(db_dir)
    if os.path.exists(test_file):
        os.remove(test_file)

if __name__ == "__main__":
    test_multilingual_prompt()
    test_rag_optimization()
