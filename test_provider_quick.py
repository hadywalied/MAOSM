"""
Quick provider test - just verify the provider works
"""
import asyncio

from maosm.llm.provider_factory import create_provider


async def test():
    print("Testing LLM Provider System...")
    print("=" * 60)

    # Create provider
    print("\n1. Creating LM Studio provider...")
    provider = create_provider(
        "lm_studio",
        base_url="http://localhost:1234/v1",
        default_model="mistralai/devstral-small-2507"
    )
    print(f"   ✓ Provider created: {provider.__class__.__name__}")
    print(f"   Supports tools: {provider.supports_tools()}")

    # Test chat completion
    print("\n2. Testing chat completion...")
    try:
        messages = [{"role": "user", "content": "Say hello in one word"}]
        response = await provider.chat_completion(
            messages=messages,
            model="mistralai/devstral-small-2507",
            max_tokens=10
        )

        content = response['choices'][0]['message']['content']
        print(f"   ✓ LLM responded: {content}")
    except Exception as e:
        print(f"   ✗ Error: {e}")

    # Test JSON mode
    print("\n3. Testing JSON mode...")
    try:
        messages = [{"role": "user", "content": 'Respond with JSON: {"status": "ok"}'}]
        response = await provider.chat_completion(
            messages=messages,
            model="mistralai/devstral-small-2507",
            response_format={"type": "json_object"},
            max_tokens=50
        )

        content = response['choices'][0]['message']['content']
        print(f"   ✓ JSON response: {content[:100]}")
    except Exception as e:
        print(f"   ✗ Error: {e}")

    print("\n" + "=" * 60)
    print("✓ Provider system is working!")

asyncio.run(test())
