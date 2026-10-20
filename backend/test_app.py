import pytest
from app import app

@pytest.fixture
def client():
    app.config["TESTING"] = True
    return app.test_client()

def test_missing_password(client): # Tests the /insertUser endpoint with a missing password.
    response = client.post("/insertUser", json={"username": "testuser"}) # No password provided
    assert response.status_code == 400 # Asserts that the response status code is 400 (Bad Request).

def test_missing_username(client): # Tests the /insertUser endpoint with a missing username.   
    response = client.post("/insertUser", json={"password": "testpass"}) # No username provided
    assert response.status_code == 400 # Asserts that the response status code is 400 (Bad Request).


