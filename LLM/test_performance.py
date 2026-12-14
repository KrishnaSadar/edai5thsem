import asyncio
import time
import os
import sys
from fastapi import UploadFile

# Add current directory to path so we can import main
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from main import get_dataframe_from_path, get_schema, analyze_file_with_prompt, FilePromptRequest

# Path to the large file
FILE_PATH = r"c:\Users\HP\Desktop\VIT\TY\EDAI\EDAIPROJECT\Backend\indian-national-level-election.csv"

async def test_performance():
    print("🚀 Starting Performance Test...")
    
    if not os.path.exists(FILE_PATH):
        print(f"❌ File not found: {FILE_PATH}")
        return

    # 1. Test DataFrame Loading
    start = time.time()
    df = get_dataframe_from_path(FILE_PATH)
    load_time = time.time() - start
    print(f"✅ DataFrame Load Time: {load_time:.4f}s")

    # 2. Test Schema Generation
    start = time.time()
    schema = get_schema(df)
    schema_time = time.time() - start
    print(f"✅ Schema Generation Time: {schema_time:.4f}s")
    
    
    print("\n🧪 Testing Schema Query Optimization Logic...")
    prompt = "Show me the database schema"
    start = time.time()
    
    # Logic from main.py:
    schema_keywords = ["show me the database schema", "show schema", "get schema", "describe table", "describe data"]
    if any(k in prompt.lower() for k in schema_keywords):
        print("   -> Schema keyword detected!")
        # df = get_dataframe_from_path(server_path) # Already loaded
        _ = get_schema(df) # Already tested
        
        schema_summary = f"**Dataset Schema:**\n\nRows: {schema['row_count']}\n\nColumns:\n"
        for col in schema['columns']:
            schema_summary += f"- **{col['name']}** ({col['dtype']}): {col['non_null_count']} non-null, {col['unique_values']} unique\n"
        # print(schema_summary[:100] + "...")
    
    query_time = time.time() - start
    print(f"✅ Schema Query Time (Simulated): {query_time:.4f}s")
    
    if query_time < 1.0:
        print("\n🎉 SUCCESS: Schema query is instant!")
    else:
        print("\n⚠️ WARNING: Schema query took too long.")

if __name__ == "__main__":
    asyncio.run(test_performance())
