"""
Tests básicos para el Organization Bot Backend
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
import json
from main import app

client = TestClient(app)

def test_root_endpoint():
    """Test del endpoint raíz"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Organization Bot API está funcionando"
    assert data["version"] == "1.0.0"
    assert data["status"] == "active"

def test_health_endpoint():
    """Test del endpoint de salud"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "timestamp" in data
    assert "openai_configured" in data

def test_chat_endpoint_missing_message():
    """Test del endpoint chat con mensaje faltante"""
    response = client.post("/chat", json={})
    assert response.status_code == 422  # Validation error

def test_chat_endpoint_empty_message():
    """Test del endpoint chat con mensaje vacío"""
    response = client.post("/chat", json={"message": ""})
    assert response.status_code == 400
    data = response.json()
    assert "error" in data

@patch('main.requests.post')
def test_chat_endpoint_success(mock_post):
    """Test del endpoint chat con respuesta exitosa"""
    # Mock de la respuesta de OpenAI
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "choices": [{"message": {"content": "Respuesta del bot"}}],
        "usage": {"total_tokens": 50}
    }
    mock_response.raise_for_status.return_value = None
    mock_post.return_value = mock_response
    
    response = client.post("/chat", json={"message": "Hola"})
    assert response.status_code == 200
    data = response.json()
    assert "reply" in data
    assert "model_used" in data
    assert "processing_time" in data

@patch('main.requests.post')
def test_chat_endpoint_openai_error(mock_post):
    """Test del endpoint chat con error de OpenAI"""
    # Mock de error de OpenAI
    mock_post.side_effect = Exception("OpenAI API Error")
    
    response = client.post("/chat", json={"message": "Hola"})
    assert response.status_code == 500
    data = response.json()
    assert "error" in data

def test_chat_request_validation():
    """Test de validación del modelo ChatRequest"""
    from main import ChatRequest
    
    # Test con mensaje válido
    request = ChatRequest(message="Mensaje válido")
    assert request.message == "Mensaje válido"
    assert request.temperature == 0.7  # valor por defecto
    
    # Test con temperatura personalizada
    request = ChatRequest(message="Mensaje válido", temperature=0.5)
    assert request.temperature == 0.5

def test_chat_response_model():
    """Test del modelo ChatResponse"""
    from main import ChatResponse
    
    response = ChatResponse(
        reply="Respuesta del bot",
        model_used="gpt-4o-mini",
        tokens_used=50,
        processing_time=1.5
    )
    
    assert response.reply == "Respuesta del bot"
    assert response.model_used == "gpt-4o-mini"
    assert response.tokens_used == 50
    assert response.processing_time == 1.5

if __name__ == "__main__":
    pytest.main([__file__])
