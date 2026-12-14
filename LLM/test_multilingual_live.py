"""
Multilingual Live Test Script
------------------------------
Tests the same query in 10 different languages on the Indian Election dataset.
Query: "Show me top 10 parties who got most votes"
"""

import requests
import json
import time
from datetime import datetime

# Configuration
LLM_SERVICE_URL = "http://localhost:8000/analyze-file-with-prompt/"
TEST_FILE_PATH = ".\\files\\1764395069111-indian-national-level-election.csv"

# Test queries in 10 different languages
TEST_QUERIES = [
    {
        "language": "English",
        "query": "Show me top 10 parties who got most votes",
        "code": "en"
    },
    {
        "language": "Hindi",
        "query": "मुझे सबसे अधिक वोट पाने वाली शीर्ष 10 पार्टियाँ दिखाएँ",
        "code": "hi"
    },
    {
        "language": "Spanish",
        "query": "Muéstrame los 10 partidos que obtuvieron más votos",
        "code": "es"
    },
    {
        "language": "French",
        "query": "Montrez-moi les 10 partis qui ont obtenu le plus de votes",
        "code": "fr"
    },
    {
        "language": "German",
        "query": "Zeigen Sie mir die 10 Parteien mit den meisten Stimmen",
        "code": "de"
    },
    {
        "language": "Italian",
        "query": "Mostrami i 10 partiti che hanno ottenuto più voti",
        "code": "it"
    },
    {
        "language": "Portuguese",
        "query": "Mostre-me os 10 partidos que obtiveram mais votos",
        "code": "pt"
    },
    {
        "language": "Russian",
        "query": "Покажите мне 10 партий, получивших больше всего голосов",
        "code": "ru"
    },
    {
        "language": "Japanese",
        "query": "最も多くの票を獲得した上位10政党を見せてください",
        "code": "ja"
    },
    {
        "language": "Chinese",
        "query": "向我展示获得最多选票的前10个政党",
        "code": "zh"
    }
]

def test_query(language, query, code):
    """Test a single query and return results"""
    print(f"\n{'='*70}")
    print(f"🌍 Testing: {language}")
    print(f"📝 Query: {query}")
    print(f"{'='*70}")
    
    payload = {
        "file_path": TEST_FILE_PATH,
        "prompt": query
    }
    
    start_time = time.time()
    
    try:
        response = requests.post(LLM_SERVICE_URL, json=payload, timeout=120)
        elapsed_time = time.time() - start_time
        
        if response.status_code == 200:
            result = response.json()
            
            print(f"⏱️  Response Time: {elapsed_time:.2f}s")
            print(f"\n📊 SQL Generated:")
            print(result.get("Generate_SQL", "N/A")[:200])
            
            print(f"\n📄 Key Insight (first 300 chars):")
            insight = result.get("Key_insight", "")
            print(insight[:300])
            
            if len(insight) > 300:
                print("... (truncated)")
            
            print(f"\n✅ Status: SUCCESS")
            
            return {
                "language": language,
                "code": code,
                "success": True,
                "time": elapsed_time,
                "sql": result.get("Generate_SQL", ""),
                "insight": insight,
                "result_csv": result.get("Result_in_csv", "")
            }
        else:
            print(f"❌ Error: {response.status_code}")
            print(response.text[:200])
            return {
                "language": language,
                "code": code,
                "success": False,
                "time": elapsed_time,
                "error": f"HTTP {response.status_code}"
            }
            
    except Exception as e:
        elapsed_time = time.time() - start_time
        print(f"❌ Exception: {str(e)}")
        return {
            "language": language,
            "code": code,
            "success": False,
            "time": elapsed_time,
            "error": str(e)
        }

def generate_report(results):
    """Generate a comprehensive test report"""
    print(f"\n\n{'='*70}")
    print("📊 MULTILINGUAL TEST REPORT")
    print(f"{'='*70}")
    print(f"Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Total Tests: {len(results)}")
    
    successful = [r for r in results if r.get("success")]
    failed = [r for r in results if not r.get("success")]
    
    print(f"✅ Successful: {len(successful)}")
    print(f"❌ Failed: {len(failed)}")
    
    if successful:
        avg_time = sum(r["time"] for r in successful) / len(successful)
        min_time = min(r["time"] for r in successful)
        max_time = max(r["time"] for r in successful)
        
        print(f"\n⏱️  Performance Metrics:")
        print(f"   Average Response Time: {avg_time:.2f}s")
        print(f"   Fastest Response: {min_time:.2f}s")
        print(f"   Slowest Response: {max_time:.2f}s")
    
    print(f"\n📋 Detailed Results:")
    print(f"{'Language':<15} {'Status':<10} {'Time (s)':<12} {'Note'}")
    print("-" * 70)
    
    for r in results:
        status = "✅ PASS" if r.get("success") else "❌ FAIL"
        time_str = f"{r['time']:.2f}s"
        note = r.get("error", "OK") if not r.get("success") else "OK"
        print(f"{r['language']:<15} {status:<10} {time_str:<12} {note}")
    
    print(f"\n{'='*70}")
    
    # Check if first and second queries show performance improvement
    if len(successful) >= 2:
        first_time = successful[0]["time"]
        second_time = successful[1]["time"]
        
        if second_time < first_time:
            improvement = ((first_time - second_time) / first_time) * 100
            print(f"\n🚀 Performance Improvement Detected!")
            print(f"   First query:  {first_time:.2f}s")
            print(f"   Second query: {second_time:.2f}s")
            print(f"   Improvement:  {improvement:.1f}%")
            print(f"   ✅ RAG optimization working!")
        else:
            print(f"\n⚠️  No performance improvement between first and second query")
            print(f"   This might indicate re-ingestion is still happening")

def main():
    print("=" * 70)
    print("🚀 MULTILINGUAL LIVE TEST - Indian Election Dataset")
    print("=" * 70)
    print(f"\nQuery: 'Show me top 10 parties who got most votes'")
    print(f"Testing in {len(TEST_QUERIES)} languages")
    print(f"\nℹ️  Make sure the LLM service is running at: {LLM_SERVICE_URL}")
    print(f"ℹ️  File path: {TEST_FILE_PATH}")
    
    input("\n▶️  Press Enter to start the test...")
    
    results = []
    
    for test in TEST_QUERIES:
        result = test_query(test["language"], test["query"], test["code"])
        results.append(result)
        
        # Small delay between requests
        time.sleep(1)
    
    # Generate report
    generate_report(results)
    
    # Save results to JSON
    output_file = f"multilingual_test_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\n💾 Results saved to: {output_file}")

if __name__ == "__main__":
    main()
