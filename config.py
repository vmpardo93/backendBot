"""
Configuración centralizada para el Organization Bot Backend
"""
import os
import sys
from typing import List
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

class Settings:
    """Configuraciones de la aplicación"""
    
    # API Configuration
    API_TITLE: str = "Organization Bot API"
    API_DESCRIPTION: str = "API para un bot organizacional inteligente usando OpenAI"
    API_VERSION: str = "1.0.0"
    
    # AI Model Configuration
    AI_PROVIDER: str = os.getenv("AI_PROVIDER", "openai")  # "openai", "ollama", "huggingface"
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = "gpt-4o-mini"
    OPENAI_MAX_TOKENS: int = 500
    OPENAI_DEFAULT_TEMPERATURE: float = 0.7
    OPENAI_TIMEOUT: int = 30  # segundos
    
    # Ollama Configuration (for free local models)
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama2")  # llama2, mistral, phi, etc.
    OLLAMA_MAX_TOKENS: int = 500
    OLLAMA_TIMEOUT: int = 60  # segundos
    
    # CORS Configuration
    CORS_ORIGINS: List[str] = ["*"]  # En producción, especificar dominios específicos
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_ALLOW_METHODS: List[str] = ["*"]
    CORS_ALLOW_HEADERS: List[str] = ["*"]
    
    # Logging Configuration
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE: str = "app.log"
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Server Configuration
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    RELOAD: bool = os.getenv("RELOAD", "True").lower() == "true"
    
    # Validation Configuration
    MAX_MESSAGE_LENGTH: int = 1000
    MIN_MESSAGE_LENGTH: int = 1
    MAX_TEMPERATURE: float = 2.0
    MIN_TEMPERATURE: float = 0.0
    
    # System Prompt for Organization Bot
    SYSTEM_PROMPT: str = """Eres un asistente organizacional inteligente y útil. Tu objetivo es ayudar a los usuarios a organizar sus tareas, proyectos y tiempo de manera efectiva. 

Puedes ayudar con:
- Planificación de tareas y proyectos
- Gestión del tiempo
- Organización de información
- Consejos de productividad
- Creación de listas de tareas
- Priorización de actividades
- Gestión de calendarios
- Organización de archivos y documentos
- Técnicas de productividad (Pomodoro, GTD, etc.)
- Balance trabajo-vida personal

Responde de manera clara, concisa y práctica. Si el usuario no especifica un contexto organizacional, pregunta por más detalles para poder ayudarle mejor. Siempre proporciona consejos específicos y accionables."""

    @classmethod
    def validate_config(cls) -> bool:
        """Valida que la configuración sea correcta"""
        if cls.AI_PROVIDER == "openai" and not cls.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY es requerida cuando AI_PROVIDER=openai")
        
        if cls.PORT < 1 or cls.PORT > 65535:
            raise ValueError("PORT debe estar entre 1 y 65535")
        
        if cls.MAX_MESSAGE_LENGTH < cls.MIN_MESSAGE_LENGTH:
            raise ValueError("MAX_MESSAGE_LENGTH debe ser mayor que MIN_MESSAGE_LENGTH")
        
        return True

# Instancia global de configuración
settings = Settings()

# Validar configuración al importar el módulo (solo si no es setup_ollama.py)
if not any('setup_ollama' in arg for arg in sys.argv):
    try:
        settings.validate_config()
    except ValueError as e:
        print(f"Error de configuración: {e}")
        raise
