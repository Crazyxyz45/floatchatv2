#!/usr/bin/env python3
"""
Test script for FloatChat with real ARGO data
"""

from models.chat_engine import ChatEngine

def test_chatbot():
    """Test the chatbot with various queries"""
    
    print("🌊 FloatChat Test - Real ARGO Data Integration")
    print("=" * 50)
    
    # Initialize chat engine
    chat_engine = ChatEngine()
    
    # Test queries
    test_queries = [
        "What was the temperature from float 1901730 on September 11, 2024?",
        "Show me data for float 2901801",
        "Find floats near coordinates 27.18°N, 25.98°W",
        "How many ARGO floats are in the dataset?",
        "What's the temperature range in the Indian Ocean?",
        "Show me salinity data for the Arabian Sea"
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n🔍 Test Query {i}: {query}")
        print("-" * 40)
        
        try:
            response = chat_engine.process_query(query)
            print(f"✅ Response: {response.get('text', 'No response')}")
            
            if response.get('data_results'):
                print(f"📊 Data found: {len(str(response['data_results']))} characters")
        
        except Exception as e:
            print(f"❌ Error: {e}")
        
        print()

if __name__ == "__main__":
    test_chatbot()