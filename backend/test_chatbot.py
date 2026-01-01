"""
Test script to diagnose chatbot issues
"""
import asyncio
import sys
from core.config import settings
from services.llm_client import llm_client
from services.rag_pipeline import process_query, analyze_query
from core.database import SessionLocal

async def test_ollama_connection():
    """Test if Ollama is running and accessible"""
    print("\n🔍 Testing Ollama Connection...")
    print(f"   Base URL: {settings.OLLAMA_BASE_URL}")
    print(f"   Model: {settings.LLM_MODEL}")
    
    is_healthy = await llm_client.check_health()
    if is_healthy:
        print("   ✅ Ollama is running and model is available!")
        return True
    else:
        print("   ❌ Ollama is NOT running or model is not available")
        print("   💡 Make sure Ollama is running: ollama serve")
        print(f"   💡 Make sure model is pulled: ollama pull {settings.LLM_MODEL}")
        return False

async def test_llm_generation():
    """Test basic LLM text generation"""
    print("\n🤖 Testing LLM Generation...")
    
    test_prompt = "Say 'Hello from FloatChat' in one sentence."
    print(f"   Prompt: {test_prompt}")
    
    response = await llm_client.generate(test_prompt, temperature=0.7)
    if response and response.strip():
        print(f"   ✅ Response: {response[:100]}...")
        return True
    else:
        print("   ❌ No response from LLM")
        return False

async def test_query_analysis():
    """Test query analysis"""
    print("\n📊 Testing Query Analysis...")
    
    test_query = "Show me temperature profiles in the Arabian Sea"
    print(f"   Query: {test_query}")
    
    analysis = await analyze_query(test_query)
    print(f"   ✅ Analysis: {analysis}")
    return True

async def test_database_connection():
    """Test database connection"""
    print("\n💾 Testing Database Connection...")
    print(f"   Database URL: {settings.DATABASE_URL}")
    
    try:
        db = SessionLocal()
        db.execute("SELECT 1")
        db.close()
        print("   ✅ Database connection successful!")
        return True
    except Exception as e:
        print(f"   ❌ Database connection failed: {e}")
        print("   💡 Make sure PostgreSQL is running and database exists")
        return False

async def test_full_query():
    """Test full query processing"""
    print("\n🔄 Testing Full Query Processing...")
    
    test_query = "List active ARGO floats"
    print(f"   Query: {test_query}")
    
    try:
        db = SessionLocal()
        result = await process_query(test_query, db, max_results=5)
        db.close()
        
        print(f"   ✅ Query processed successfully!")
        print(f"   Answer: {result.get('answer', 'N/A')[:100]}...")
        print(f"   Data points: {len(result.get('data', []))}")
        return True
    except Exception as e:
        print(f"   ❌ Query processing failed: {e}")
        return False

async def main():
    """Run all tests"""
    print("=" * 60)
    print("FloatChat Chatbot Diagnostics")
    print("=" * 60)
    
    results = {}
    
    # Test 1: Ollama Connection
    results["Ollama Connection"] = await test_ollama_connection()
    
    if results["Ollama Connection"]:
        # Test 2: LLM Generation
        results["LLM Generation"] = await test_llm_generation()
        
        # Test 3: Query Analysis
        results["Query Analysis"] = await test_query_analysis()
    
    # Test 4: Database Connection
    results["Database Connection"] = await test_database_connection()
    
    if results["Database Connection"] and results.get("Ollama Connection", False):
        # Test 5: Full Query
        results["Full Query Processing"] = await test_full_query()
    
    # Summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{test_name}: {status}")
    
    all_passed = all(results.values())
    
    if all_passed:
        print("\n🎉 All tests passed! The chatbot should work properly.")
    else:
        print("\n⚠️  Some tests failed. Please fix the issues above.")
        print("\nCommon fixes:")
        print("1. Start Ollama: ollama serve")
        print("2. Pull the model: ollama pull qwen2.5:7b")
        print("3. Check PostgreSQL is running")
        print("4. Ensure database credentials in .env are correct")
    
    return all_passed

if __name__ == "__main__":
    all_passed = asyncio.run(main())
    sys.exit(0 if all_passed else 1)
