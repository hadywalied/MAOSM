import asyncio
import os

import httpx


async def test_tools():
    base_url = "http://localhost:8000/tools/execute"

    print("=" * 50)
    print("Testing Execution Tools")
    print("=" * 50)

    async with httpx.AsyncClient(timeout=30.0) as client:

        # 1. Test FileEditTool
        print("\n[1/3] Testing FileEditTool...")
        test_file = "test_edit.txt"
        with open(test_file, "w") as f:
            f.write("Line 1\nLine 2\nLine 3\n")

        # Replace string
        res = await client.post(f"{base_url}/file_edit", json={
            "command": "replace_string",
            "args": {"file_path": test_file, "old_string": "Line 2", "new_string": "Line Two"}
        })
        print(f"Replace: {res.json()}")

        # Insert line
        res = await client.post(f"{base_url}/file_edit", json={
            "command": "insert_line",
            "args": {"file_path": test_file, "line_number": 2, "content": "Inserted Line"}
        })
        print(f"Insert: {res.json()}")

        # Read back
        with open(test_file, "r") as f:
            print(f"File Content:\n{f.read()}")

        os.remove(test_file)

        # 2. Test GitTool (Status only to avoid messing up repo)
        print("\n[2/3] Testing GitTool...")
        res = await client.post(f"{base_url}/git", json={
            "command": "status",
            "args": {"cwd": "."}
        })
        print(f"Git Status: {res.json().get('status')}")
        # print(f"Output: {res.json().get('output')[:100]}...")

        # 3. Test DockerTool (List only)
        print("\n[3/3] Testing DockerTool...")
        res = await client.post(f"{base_url}/docker", json={
            "command": "list",
            "args": {"all": True}
        })
        print(f"Docker List: {res.json().get('status')}")
        if res.json().get("status") == "error":
            print(f"Note: Docker might not be running. Error: {res.json().get('error')}")

if __name__ == "__main__":
    asyncio.run(test_tools())
