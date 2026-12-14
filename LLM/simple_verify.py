import os
import sys

# Setup minimal environment
os.environ["GEMINI_API_KEY"] = "test_key"

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

print("🧪 Testing Multilingual Prompt Implementation...")

# Read agents.py file directly
with open("agents.py", "r", encoding="utf-8") as f:
    content = f.read()

# Check for multilingual instructions
checks = [
    ("SAME LANGUAGE", "Multilingual instruction in ReAct prompt"),
    ("MUST BE IN THE SAME LANGUAGE", "Multilingual instruction in format_response"),
]

all_passed = True
for keyword, description in checks:
    if keyword in content:
        print(f"✅ {description}: FOUND")
    else:
        print(f"❌ {description}: MISSING")
        all_passed = False

print("\n🧪 Testing RAG Optimization Implementation...")

# Read main.py file
with open("main.py", "r", encoding="utf-8") as f:
    main_content = f.read()

# Check for optimization logic
opt_checks = [
    ("rag.vector_store.get(where=", "Metadata filtering in ingestion check"),
    ("filter_metadata=", "Filter metadata passed to solver agent"),
    ("Do NOT clear DB", "Clear DB removed (comment)"),
]

for keyword, description in opt_checks:
    if keyword in main_content:
        print(f"✅ {description}: FOUND")
    else:
        print(f"❌ {description}: MISSING")
        all_passed = False

print("\n" + "="*50)
if all_passed:
    print("✅ ALL CHECKS PASSED!")
else:
    print("⚠️ SOME CHECKS FAILED")
