import asyncio
import httpx
import uuid
from datetime import datetime

BASE_URL = "http://localhost:8000"

async def verify_manual_execution():
    print("--- Verifying Manual Execution Feature ---")
    
    async with httpx.AsyncClient(timeout=300.0) as client:
        # 1. Create a Plan
        print("1. Creating a new plan...")
        plan_payload = {
            "goal": "Test Manual Execution",
            "constraints": ["Test constraint"],
            "working_directory": "./test_dir"
        }
        response = await client.post(f"{BASE_URL}/plans/blank", json=plan_payload)
        if response.status_code != 201:
            print(f"FAIL: Create plan failed: {response.text}")
            return
        plan = response.json()
        plan_id = plan['id']
        print(f"PASS: Plan created with ID {plan_id}. Status: {plan['status']}")
        
        if plan['status'] != 'created':
            print(f"FAIL: Expected status 'created', got '{plan['status']}'")
        
        # 2. Add a Task Manually
        print("2. Adding a task manually...")
        task_payload = {
            "plan_id": plan_id,
            "title": "Manual Task 1",
            "description": "This is a manually added task",
            "est_hours": 1.0,
            "risk": "Low"
        }
        response = await client.post(f"{BASE_URL}/tasks/", json=task_payload)
        if response.status_code != 200:
            print(f"FAIL: Create task failed: {response.text}")
            return
        task = response.json()
        task_id = task['id']
        print(f"PASS: Task created with ID {task_id}")

        # 3. Update the Task
        print("3. Updating the task...")
        update_payload = {"title": "Updated Manual Task 1"}
        response = await client.put(f"{BASE_URL}/tasks/{task_id}", json=update_payload)
        if response.status_code != 200:
            print(f"FAIL: Update task failed: {response.text}")
            return
        updated_task = response.json()
        if updated_task['title'] == "Updated Manual Task 1":
            print("PASS: Task updated successfully")
        else:
            print(f"FAIL: Task title mismatch: {updated_task['title']}")

        # 4. Start the Plan
        print("4. Starting the plan...")
        response = await client.post(f"{BASE_URL}/plans/{plan_id}/start")
        if response.status_code != 200:
            print(f"FAIL: Start plan failed: {response.text}")
            return
        print("PASS: Plan started.")
        
        # Verify status is running
        response = await client.get(f"{BASE_URL}/plans/{plan_id}")
        plan = response.json()
        if plan['status'] == 'running':
            print("PASS: Plan status is 'running'")
        else:
            print(f"FAIL: Expected status 'running', got '{plan['status']}'")

        # 5. Pause the Plan
        print("5. Pausing the plan...")
        response = await client.post(f"{BASE_URL}/plans/{plan_id}/pause")
        if response.status_code != 200:
            print(f"FAIL: Pause plan failed: {response.text}")
            return
        print("PASS: Plan paused.")
        
        # Verify status is paused
        response = await client.get(f"{BASE_URL}/plans/{plan_id}")
        plan = response.json()
        if plan['status'] == 'paused':
            print("PASS: Plan status is 'paused'")
        else:
            print(f"FAIL: Expected status 'paused', got '{plan['status']}'")

        # 6. Delete the Task
        print("6. Deleting the task...")
        response = await client.delete(f"{BASE_URL}/tasks/{task_id}")
        if response.status_code != 200:
            print(f"FAIL: Delete task failed: {response.text}")
            return
        print("PASS: Task deleted.")

if __name__ == "__main__":
    asyncio.run(verify_manual_execution())
