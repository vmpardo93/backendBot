"""
Integración con Ollama para usar modelos gratuitos localmente
"""
import requests
import logging
from typing import Optional, Dict, Any
from config import settings

logger = logging.getLogger(__name__)

class OllamaClient:
    """Cliente para interactuar con Ollama"""
    
    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url
        self.available_models = [
            "llama2",           # Meta's Llama 2 (7B)
            "llama2:13b",       # Llama 2 13B
            "llama2:70b",       # Llama 2 70B
            "mistral",          # Mistral 7B
            "codellama",        # Code Llama
            "neural-chat",      # Intel's Neural Chat
            "phi",              # Microsoft Phi-2
            "qwen",             # Alibaba Qwen
            "gemma",            # Google Gemma
            "orca-mini",        # Orca Mini
        ]
    
    def list_models(self) -> list:
        """Lista los modelos disponibles en Ollama"""
        try:
            response = requests.get(f"{self.base_url}/api/tags")
            if response.status_code == 200:
                models = response.json().get("models", [])
                return [model["name"] for model in models]
            return []
        except Exception as e:
            logger.error(f"Error al listar modelos: {e}")
            return []
    
    def pull_model(self, model_name: str) -> bool:
        """Descarga un modelo específico"""
        try:
            logger.info(f"Descargando modelo: {model_name}")
            response = requests.post(
                f"{self.base_url}/api/pull",
                json={"name": model_name}
            )
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Error al descargar modelo {model_name}: {e}")
            return False
    
    def chat_completion(self, 
                       messages: list, 
                       model: str = "llama2",
                       temperature: float = 0.7,
                       max_tokens: int = 500) -> Optional[Dict[str, Any]]:
        """
        Genera una respuesta usando Ollama
        
        Args:
            messages: Lista de mensajes en formato OpenAI
            model: Nombre del modelo a usar
            temperature: Temperatura para la generación
            max_tokens: Máximo número de tokens
            
        Returns:
            Respuesta en formato similar a OpenAI
        """
        try:
            # Convertir mensajes de OpenAI a formato Ollama
            prompt = self._convert_messages_to_prompt(messages)
            
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": temperature,
                        "num_predict": max_tokens
                    }
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "choices": [{
                        "message": {
                            "content": data.get("response", ""),
                            "role": "assistant"
                        }
                    }],
                    "usage": {
                        "total_tokens": data.get("eval_count", 0),
                        "prompt_tokens": data.get("prompt_eval_count", 0),
                        "completion_tokens": data.get("eval_count", 0)
                    }
                }
            else:
                logger.error(f"Error en Ollama API: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error en chat_completion: {e}")
            return None
    
    def _convert_messages_to_prompt(self, messages: list) -> str:
        """Convierte mensajes de OpenAI a prompt de Ollama"""
        prompt = ""
        for message in messages:
            role = message.get("role", "user")
            content = message.get("content", "")
            
            if role == "system":
                prompt += f"System: {content}\n\n"
            elif role == "user":
                prompt += f"User: {content}\n"
            elif role == "assistant":
                prompt += f"Assistant: {content}\n"
        
        prompt += "Assistant: "
        return prompt

# Instancia global
ollama_client = OllamaClient()

def get_ollama_response(messages: list, model: str = "llama2") -> Optional[Dict[str, Any]]:
    """Función helper para obtener respuesta de Ollama"""
    return ollama_client.chat_completion(messages, model)
