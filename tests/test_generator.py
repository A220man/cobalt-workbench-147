import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)

def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Hello"}

def test_generate():
    response = client.post("/generate", json={"class_name": "MyWidget", "variable_name": "controller"})
    assert response.status_code == 200
    data = response.json()
    assert "generated_code" in data
    assert "class MyWidget" in data["generated_code"]
    assert "TextEditingController controller" in data["generated_code"]

def test_generate_with_initial_text():
    """Test that initial_text parameter pre-fills the TextEditingController."""
    response = client.post("/generate", json={
        "class_name": "MyWidget",
        "variable_name": "controller",
        "initial_text": "Hello world"
    })
    assert response.status_code == 200
    data = response.json()
    assert "generated_code" in data
    assert "class MyWidget" in data["generated_code"]
    assert "TextEditingController(text: 'Hello world')" in data["generated_code"]

def test_generate_without_initial_text():
    """Test backward compatibility: without initial_text, default controller is used."""
    response = client.post("/generate", json={"class_name": "MyWidget", "variable_name": "controller"})
    assert response.status_code == 200
    data = response.json()
    assert "generated_code" in data
    assert "class MyWidget" in data["generated_code"]
    assert "TextEditingController();" in data["generated_code"]
    assert "TextEditingController(text:" not in data["generated_code"]

def test_generate_with_read_only():
    """Test that read_only parameter makes the TextField read-only."""
    response = client.post("/generate", json={
        "class_name": "MyWidget",
        "variable_name": "controller",
        "read_only": True
    })
    assert response.status_code == 200
    data = response.json()
    assert "generated_code" in data
    assert "class MyWidget" in data["generated_code"]
    assert "readOnly: true" in data["generated_code"]
    assert "readOnly: false" not in data["generated_code"]
