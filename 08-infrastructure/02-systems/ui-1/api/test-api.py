from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_read_main():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to UI-1 API Gateway"}


def test_status():
    response = client.get("/status/")
    assert response.status_code == 200
    assert "status" in response.json()
    assert "components" in response.json()


def test_tasks():
    response = client.get("/tasks/")
    if response.status_code == 200:
        assert "content" in response.json()
    else:
        assert response.status_code == 404


if __name__ == "__main__":
    test_read_main()
    test_status()
    test_tasks()
    print("All tests passed!")
