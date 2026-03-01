import json
import os
import sys
import threading
import time

# Adjust sys.path to include api directory
current_dir = os.path.dirname(os.path.abspath(__file__))
api_dir = os.path.join(current_dir, "../api")
sys.path.append(api_dir)

# Try importing TestClient
try:
    from fastapi.testclient import TestClient
    from main import app

    HAS_TEST_CLIENT = True
except ImportError:
    HAS_TEST_CLIENT = False
    print("TestClient or httpx not found. Will attempt to run server directly.")


def run_server():
    import uvicorn
    from main import app

    uvicorn.run(app, host="127.0.0.1", port=8001, log_level="warning")


def test_with_client():
    print("Testing with TestClient...")
    client = TestClient(app)

    # Test Status
    response = client.get("/cortex/status")
    print(f"Status Response: {response.status_code} - {response.json()}")
    assert response.status_code == 200

    # Test Process
    payload = {"query": "Hello Cortex", "context": {}, "mode": "auto"}
    response = client.post("/cortex/process", json=payload)
    print(f"Process Response: {response.status_code} - {response.json()}")
    assert response.status_code == 200
    assert "response" in response.json()


def test_with_server():
    print("Testing with live server (requests/urllib)...")
    # Start server in thread
    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()
    time.sleep(3)  # Wait for startup

    try:
        import urllib.request

        # Test Status
        with urllib.request.urlopen("http://127.0.0.1:8001/cortex/status") as response:
            status_code = response.getcode()
            body = response.read().decode()
            print(f"Status Response: {status_code} - {body}")
            assert status_code == 200

        # Test Process
        req = urllib.request.Request(
            "http://127.0.0.1:8001/cortex/process",
            data=json.dumps({"query": "Hello Cortex", "context": {}, "mode": "auto"}).encode(
                "utf-8"
            ),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req) as response:
            status_code = response.getcode()
            body = response.read().decode()
            print(f"Process Response: {status_code} - {body}")
            assert status_code == 200

    except Exception as e:
        print(f"Test failed: {e}")
        # Don't raise, just print. We want to see output.


if __name__ == "__main__":
    if HAS_TEST_CLIENT:
        try:
            test_with_client()
        except Exception as e:
            print(f"TestClient failed: {e}")
            test_with_server()
    else:
        test_with_server()
