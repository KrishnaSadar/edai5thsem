import os
import dotenv
# Load env immediately
dotenv.load_dotenv()

import pandas as pd
from rag_pipeline import RAGPipeline
from agents import get_solver_agent, format_response

def test_pipeline():
    file_path = "LLM/sample_sales_data.csv"
    if not os.path.exists(file_path):
        print(f"File {file_path} not found.")
        return

    print("--- Initializing RAG ---")
    rag = RAGPipeline(persist_directory="./chroma_db_test")
    rag.clear_db()
    rag.ingest_file(file_path)

    print("--- Loading DF ---")
    df = pd.read_csv(file_path)

    print("--- Initializing Agent ---")
    solver = get_solver_agent(rag, df)

    query = "What is the total sales amount?"
    print(f"--- Running Query: {query} ---")
    
    try:
        result = solver.invoke({"input": query})
        raw_answer = result["output"]
        print(f"Raw Answer: {raw_answer}")

        print("--- Formatting ---")
        formatted = format_response(raw_answer, query)
        print(f"Formatted: {formatted}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_pipeline()
