import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["message"] == "Welcome to User Management API"

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_get_users():
    response = client.get("/api/v1/users/")
    assert response.status_code == 200
    data = response.json()
    assert "users" in data
    assert "total" in data
    assert "page" in data
    assert "size" in data

def test_create_user():
    user_data = {
        "name": "Test User",
        "email": "test@example.com",
        "age": 25
    }
    response = client.post("/api/v1/users/", json=user_data)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == user_data["name"]
    assert data["email"] == user_data["email"]
    assert data["age"] == user_data["age"]
    return data["id"]

def test_create_user_duplicate_email():
    user_data = {
        "name": "Another User",
        "email": "alice@example.com",  # This email already exists in sample data
        "age": 30
    }
    response = client.post("/api/v1/users/", json=user_data)
    assert response.status_code == 400
    assert "already exists" in response.json()["detail"]

def test_get_user_by_id():
    # First create a user
    user_data = {
        "name": "Get User Test",
        "email": "getuser@example.com",
        "age": 28
    }
    create_response = client.post("/api/v1/users/", json=user_data)
    user_id = create_response.json()["id"]
    
    # Then get the user
    response = client.get(f"/api/v1/users/{user_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == user_id
    assert data["name"] == user_data["name"]

def test_get_nonexistent_user():
    response = client.get("/api/v1/users/99999")
    assert response.status_code == 404

def test_update_user():
    # First create a user
    user_data = {
        "name": "Update Test User",
        "email": "updatetest@example.com",
        "age": 25
    }
    create_response = client.post("/api/v1/users/", json=user_data)
    user_id = create_response.json()["id"]
    
    # Update the user
    update_data = {
        "name": "Updated Name",
        "age": 26
    }
    response = client.put(f"/api/v1/users/{user_id}", json=update_data)
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Name"
    assert data["age"] == 26
    assert data["email"] == user_data["email"]  # Should remain unchanged

def test_delete_user():
    # First create a user
    user_data = {
        "name": "Delete Test User",
        "email": "deletetest@example.com",
        "age": 30
    }
    create_response = client.post("/api/v1/users/", json=user_data)
    user_id = create_response.json()["id"]
    
    # Delete the user
    response = client.delete(f"/api/v1/users/{user_id}")
    assert response.status_code == 200
    
    # Verify user is deleted (should return 404)
    get_response = client.get(f"/api/v1/users/{user_id}")
    assert get_response.status_code == 404

def test_user_pagination():
    response = client.get("/api/v1/users/?page=1&size=2")
    assert response.status_code == 200
    data = response.json()
    assert len(data["users"]) <= 2
    assert data["page"] == 1
    assert data["size"] == 2

def test_user_search():
    response = client.get("/api/v1/users/?search=alice")
    assert response.status_code == 200
    data = response.json()
    # Should find Alice Johnson from sample data
    assert any("alice" in user["email"].lower() or "alice" in user["name"].lower() 
              for user in data["users"])