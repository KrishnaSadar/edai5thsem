import time
import pandas as pd
import os

# Path to the large file
FILE_PATH = r"c:\Users\HP\Desktop\VIT\TY\EDAI\EDAIPROJECT\indian-national-level-election.csv"

def get_schema(df: pd.DataFrame) -> dict:
    """Generate schema from DataFrame"""
    schema = {"row_count": int(len(df)), "columns": []}
    for col in df.columns:
        try:
            nunique = df[col].nunique()
        except:
            nunique = 0
        schema["columns"].append({
            "name": col,
            "dtype": str(df[col].dtype),
            "non_null_count": int(df[col].count()),
            "unique_values": int(nunique)
        })
    return schema

print("🚀 Starting Performance Test...")

if not os.path.exists(FILE_PATH):
    print(f"❌ File not found: {FILE_PATH}")
    exit(1)

# 1. Test DataFrame Loading
start = time.time()
df = pd.read_csv(FILE_PATH)
load_time = time.time() - start
print(f"✅ DataFrame Load Time: {load_time:.4f}s")
print(f"   Rows: {len(df)}, Columns: {len(df.columns)}")

# 2. Test Schema Generation
start = time.time()
schema = get_schema(df)
schema_time = time.time() - start
print(f"✅ Schema Generation Time: {schema_time:.4f}s")

# 3. Display schema summary
print(f"\n📊 Dataset Schema:")
print(f"   Total Rows: {schema['row_count']}")
print(f"   Total Columns: {len(schema['columns'])}")
print(f"\n   Sample columns:")
for col in schema['columns'][:5]:
    print(f"   - {col['name']} ({col['dtype']}): {col['non_null_count']} non-null, {col['unique_values']} unique")

# 4. Test schema keyword detection (simulating the optimization)
prompt = "Show me the database schema"
schema_keywords = ["show me the database schema", "show schema", "get schema", "describe table", "describe data"]
if any(k in prompt.lower() for k in schema_keywords):
    print(f"\n✅ Schema keyword detected! Direct schema path would be used.")
    print(f"   Total time for schema query: ~{schema_time:.4f}s (instead of LLM timeout)")

if schema_time < 1.0:
    print("\n🎉 SUCCESS: Schema generation is fast enough for instant responses!")
else:
    print(f"\n⚠️ WARNING: Schema generation took {schema_time:.4f}s")

print(f"\n📈 Performance Summary:")
print(f"   - File loading: {load_time:.4f}s")
print(f"   - Schema generation: {schema_time:.4f}s") 
print(f"   - Total: {load_time + schema_time:.4f}s")
