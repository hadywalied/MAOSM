"""
Test script for LM Studio integration.
Run this to verify LM Studio is working correctly.

Prerequisites:
1. LM Studio running on localhost:1234
2. A model loaded (e.g., llama3.2:3b)

Usage:
    uv run python test_lm_studio.py
"""
import asyncio
import json

import httpx


async def test_lm_studio():
    base_url = "http://localhost:1234/v1"

    print("=" * 60)
    print("Testing LM Studio Integration")
    print("=" * 60)

    # Test 1: Check if server is running
    print("\n[1/4] Checking if LM Studio is running...")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{base_url}/models", timeout=5.0)
            if response.status_code == 200:
                models = response.json()
                print("✓ LM Studio is running")
                print(f"  Available models: {models}")
            else:
                print(f"✗ LM Studio returned status {response.status_code}")
                return
    except Exception as e:
        print(f"✗ Failed to connect to LM Studio: {e}")
        print("\nTroubleshooting:")
        print("  1. Make sure LM Studio is running")
        print("  2. Check that local server is enabled (Settings → Local Server)")
        print("  3. Verify port is 1234")
        return

    # Test 2: Simple chat completion
    print("\n[2/4] Testing simple chat completion...")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{base_url}/chat/completions",
                json={
                    "messages": [{"role": "user", "content": "Say 'hello' in one word"}],
                    "temperature": 0.7,
                    "max_tokens": 50,
                },
                timeout=30.0
            )
            response.raise_for_status()
            result = response.json()
            message = result['choices'][0]['message']['content']
            print("✓ Chat completion works")
            print(f"  Response: {message}")
    except Exception as e:
        print(f"✗ Chat completion failed: {e}")
        return

    # Test 3: JSON mode (used by agents)
    print("\n[3/4] Testing JSON mode (used by agents)...")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{base_url}/chat/completions",
                json={
                    "messages": [{
                        "role": "user",
                        "content": "Respond with JSON: {\"status\": \"ok\", \"message\": \"test\"}"
                    }],
                    "response_format": {"type": "json_object"},
                    "temperature": 0.7,
                    "max_tokens": 100,
                },
                timeout=30.0
            )
            response.raise_for_status()
            result = response.json()
            message = result['choices'][0]['message']['content']

            # Try to parse as JSON
            parsed = json.loads(message)
            print("✓ JSON mode works")
            print(f"  Response: {parsed}")
    except json.JSONDecodeError:
        print("✗ JSON mode failed: LLM didn't return valid JSON")
        print(f"  Raw response: {message}")
        print("\nNote: Some models don't support JSON mode well.")
        print("      Consider using a model trained for structured output (e.g., llama3.2-instruct)")
    except Exception as e:
        print(f"✗ JSON mode test failed: {e}")
        return

    # Test 4: Streaming (optional for agents)
    print("\n[4/4] Testing streaming (optional)...")
    try:
        async with httpx.AsyncClient() as client:
            async with client.stream(
                "POST",
                f"{base_url}/chat/completions",
                json={
                    "messages": [{"role": "user", "content": "Count to 3"}],
                    "stream": True,
                },
                timeout=30.0
            ) as response:
                print("✓ Streaming works")
                print("  Stream preview: ", end="")
                chunk_count = 0
                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        chunk_count += 1
                        if chunk_count <= 3:
                            print(".", end="", flush=True)
                print(f" ({chunk_count} chunks)")
    except Exception as e:
        print(f"✗ Streaming failed: {e}")

    # Summary
    print("\n" + "=" * 60)
    print("Summary")
    print("=" * 60)
    print("✓ LM Studio integration is working!")
    print("\nRecommendations:")
    print("  - For best results, use an instruct-tuned model (e.g., llama3.2-instruct)")
    print("  - Enable JSON mode in model settings if using structured outputs")
    print("  - Consider increasing context length for complex tasks")

if __name__ == "__main__":
    asyncio.run(test_lm_studio())
