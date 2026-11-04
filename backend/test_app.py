import pytest
from app import app

# Test with py -m pytest -v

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


def test_username_too_long(client): # Rejects 16+ character usernames 
    response = client.post("/insertUser", json={"username": "a" * 16, "password": "testpass"})
    assert response.status_code == 400

def test_empty_guess(client): # rejects empty guesses
    response = client.post("/api/daily-song/guess", json={"guess": ""})
    assert response.status_code == 400

def test_daily_song_hides_answer(client): # song info doesnt include the answer
    response = client.get("/api/daily-song")
    assert response.status_code == 200
    assert "title" not in response.get_json()

def test_guess_requires_user(client):
    response = client.post("/api/daily-song/guess", json={"guess": "anything"})
    assert response.status_code == 401
