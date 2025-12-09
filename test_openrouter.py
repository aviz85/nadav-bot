#!/usr/bin/env python3
"""
Simple test script to verify OpenRouter API integration
"""
import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv('OPENROUTER_API_KEY')
MODEL = os.getenv('MODEL_NAME', 'x-ai/grok-beta')

def test_openrouter_connection():
    """Test basic OpenRouter API connection"""
    print("Testing OpenRouter API Connection...")
    print(f"Model: {MODEL}")
    print(f"API Key: {API_KEY[:20]}..." if API_KEY else "No API key found!")
    print()

    url = "https://openrouter.ai/api/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "model": MODEL,
        "messages": [
            {
                "role": "system",
                "content": "You are a helpful assistant. Respond in JSON format with: {\"message\": \"your response\"}"
            },
            {
                "role": "user",
                "content": "Say hello in a friendly way."
            }
        ]
    }

    try:
        print("Sending request to OpenRouter...")
        response = requests.post(url, headers=headers, json=data, timeout=30)

        print(f"Status Code: {response.status_code}")

        if response.status_code == 200:
            result = response.json()
            ai_response = result['choices'][0]['message']['content']
            print(f"✅ SUCCESS!")
            print(f"AI Response: {ai_response}")
            print()
            return True
        else:
            print(f"❌ ERROR: {response.status_code}")
            print(f"Response: {response.text}")
            return False

    except requests.exceptions.Timeout:
        print("❌ ERROR: Request timed out")
        return False
    except requests.exceptions.ConnectionError:
        print("❌ ERROR: Connection failed")
        return False
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        return False

def test_validation_prompt():
    """Test validation-style prompt"""
    print("\nTesting Validation Prompt...")

    url = "https://openrouter.ai/api/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "model": MODEL,
        "messages": [
            {
                "role": "system",
                "content": """You are validating an email address.
Respond ONLY with JSON in this exact format:
{"valid": true, "message": "..."} OR
{"valid": false, "message": "..."}"""
            },
            {
                "role": "user",
                "content": "test@example.com"
            }
        ]
    }

    try:
        print("Testing email validation...")
        response = requests.post(url, headers=headers, json=data, timeout=30)

        if response.status_code == 200:
            result = response.json()
            ai_response = result['choices'][0]['message']['content']
            print(f"✅ Validation Response: {ai_response}")
            return True
        else:
            print(f"❌ ERROR: {response.status_code}")
            return False

    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        return False

def test_conversational_response():
    """Test conversational response generation"""
    print("\nTesting Conversational Response...")

    url = "https://openrouter.ai/api/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "model": MODEL,
        "messages": [
            {
                "role": "system",
                "content": """You are a friendly registration chatbot.
Based on the context, generate a natural, conversational response.
Keep responses concise (2-3 sentences max).

Context: User just started the conversation. Greet them warmly and ask for their phone number to check if they're registered."""
            },
            {
                "role": "user",
                "content": "Hello!"
            }
        ]
    }

    try:
        print("Testing conversational greeting...")
        response = requests.post(url, headers=headers, json=data, timeout=30)

        if response.status_code == 200:
            result = response.json()
            ai_response = result['choices'][0]['message']['content']
            print(f"✅ Greeting Response: {ai_response}")
            return True
        else:
            print(f"❌ ERROR: {response.status_code}")
            return False

    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        return False

if __name__ == "__main__":
    print("="*60)
    print("OpenRouter API Integration Test")
    print("="*60)
    print()

    results = []

    results.append(("Basic Connection", test_openrouter_connection()))
    results.append(("Validation Prompt", test_validation_prompt()))
    results.append(("Conversational Response", test_conversational_response()))

    print("\n" + "="*60)
    print("Test Summary")
    print("="*60)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name}: {status}")

    print(f"\nTotal: {passed}/{total} tests passed")

    if passed == total:
        print("\n🎉 All tests passed! OpenRouter integration is working!")
    else:
        print("\n⚠️ Some tests failed. Check your API key and network connection.")
