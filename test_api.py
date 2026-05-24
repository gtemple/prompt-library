import subprocess
import time
import urllib.request
import json
import sys

def run_tests():
    print("Starting Flask app in the background...")
    proc = subprocess.Popen([sys.executable, "app.py"])
    time.sleep(2.5) # Give it some time to spin up

    success = False
    try:
        # 1. Test GET /api/prompts (should return the 4 seed prompts)
        print("Testing GET /api/prompts...")
        req = urllib.request.Request("http://127.0.0.1:5001/api/prompts")
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            print(f"Status: {response.status}")
            print(f"Loaded {len(data)} prompts (expected 4 seed prompts)")
            assert len(data) == 4, "Expected 4 seed prompts"
            assert data[0]["title"] == "Refactor for Clean Code", "Expected Refactor for Clean Code first"

        # 2. Test POST /api/prompts to create a new prompt
        print("\nTesting POST /api/prompts (Create)...")
        new_prompt = {
            "title": "Bash Script Auto-tester",
            "body": "Write a bash script that runs tests in loop...",
            "tags": "bash, devops, testing"
        }
        req = urllib.request.Request(
            "http://127.0.0.1:5001/api/prompts",
            data=json.dumps(new_prompt).encode(),
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        new_id = None
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            print(f"Status: {response.status}")
            print(f"Created prompt ID: {data['id']}")
            assert response.status == 201, "Expected status 201"
            assert data["title"] == "Bash Script Auto-tester"
            new_id = data["id"]

        # 3. Test GET /api/prompts/<id> (Get the newly created prompt)
        print(f"\nTesting GET /api/prompts/{new_id}...")
        req = urllib.request.Request(f"http://127.0.0.1:5001/api/prompts/{new_id}")
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            print(f"Status: {response.status}")
            assert data["id"] == new_id
            assert data["title"] == "Bash Script Auto-tester"

        # 4. Test PUT /api/prompts/<id> to update the prompt
        print(f"\nTesting PUT /api/prompts/{new_id} (Update)...")
        updated_prompt = {
            "title": "Bash Script Auto-tester [UPDATED]",
            "body": "Updated bash script details...",
            "tags": "bash, devops, auto-test"
        }
        req = urllib.request.Request(
            f"http://127.0.0.1:5001/api/prompts/{new_id}",
            data=json.dumps(updated_prompt).encode(),
            headers={"Content-Type": "application/json"},
            method="PUT"
        )
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            print(f"Status: {response.status}")
            assert response.status == 200
            assert data["title"] == "Bash Script Auto-tester [UPDATED]"
            assert "auto-test" in data["tags"]

        # 5. Test DELETE /api/prompts/<id> to clean up
        print(f"\nTesting DELETE /api/prompts/{new_id}...")
        req = urllib.request.Request(
            f"http://127.0.0.1:5001/api/prompts/{new_id}",
            method="DELETE"
        )
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            print(f"Status: {response.status}")
            assert response.status == 200
            assert data["id"] == new_id

        # 6. Verify count is back to 4
        print("\nVerifying final count...")
        req = urllib.request.Request("http://127.0.0.1:5001/api/prompts")
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            assert len(data) == 4, f"Expected 4 prompts, got {len(data)}"
            print("\n🎉 ALL API INTEGRATION TESTS PASSED SUCCESSFULLY! 🎉")
            success = True

    except Exception as e:
        print(f"\n❌ Test failed with exception: {e}")
        import traceback
        traceback.print_exc()
        success = False
    finally:
        # Always kill the background server process
        proc.terminate()
        proc.wait()
        print("Flask app server terminated.")
        return success

if __name__ == "__main__":
    ok = run_tests()
    sys.exit(0 if ok else 1)
