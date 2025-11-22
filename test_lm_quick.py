"""Quick test of LM Studio"""
import asyncio

import httpx


async def test():
    print("Testing LM Studio...")

    # Test models endpoint
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get("http://localhost:1234/v1/models", timeout=5.0)
            print(f"Models endpoint: {resp.status_code}")
            if resp.status_code == 200:
                print(f"Models: {resp.json()}")
        except Exception as e:
            print(f"Models error: {e}")

        # Test chat
        try:
            resp = await client.post(
                "http://localhost:1234/v1/chat/completions",
                json={
                    "model": "mistralai/devstral-small-2507",  # Specify the model
                    "messages": [{"role": "user", "content": "Say hello"}],
                    "max_tokens": 10,
                },
                timeout=30.0
            )
            print(f"\nChat endpoint: {resp.status_code}")
            if resp.status_code == 200:
                result = resp.json()
                message = result['choices'][0]['message']['content']
                print(f"Response: {message}")
            else:
                print(f"Error: {resp.text}")
        except Exception as e:
            print(f"Chat error: {e}")

asyncio.run(test())
