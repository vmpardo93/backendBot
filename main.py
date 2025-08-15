from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import requests
import os
import logging
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import time
from config import settings
from ollama_integration import get_ollama_response

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Cargar variables de entorno
load_dotenv()

# Validar configuración
try:
    settings.validate_config()
except ValueError as e:
    logger.error(f"Error de configuración: {e}")
    raise

# Inicializar FastAPI
app = FastAPI(
    title="Organization Bot API",
    description=f"API para un bot organizacional inteligente usando {settings.AI_PROVIDER.upper()}",
    version="1.0.0"
)

# Permitir CORS (para que el widget en React pueda llamar a la API)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # en producción limitar a tu dominio
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Modelos Pydantic
class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000, description="Mensaje del usuario")
    temperature: Optional[float] = Field(0.7, ge=0.0, le=2.0, description="Temperatura para la generación de respuesta")

class ChatResponse(BaseModel):
    reply: str
    model_used: str
    tokens_used: Optional[int] = None
    processing_time: float

class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None

@app.get("/")
async def root():
    """Endpoint raíz para verificar que la API está funcionando"""
    return {
        "message": "Organization Bot API está funcionando",
        "version": "1.0.0",
        "status": "active"
    }

@app.get("/health")
async def health_check():
    """Endpoint de salud para monitoreo"""
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "ai_provider": settings.AI_PROVIDER,
        "openai_configured": bool(settings.OPENAI_API_KEY) if settings.AI_PROVIDER == "openai" else None,
        "ollama_configured": settings.AI_PROVIDER == "ollama"
    }

@app.post("/chat", response_model=ChatResponse, responses={
    400: {"model": ErrorResponse},
    500: {"model": ErrorResponse}
})
async def chat_endpoint(req: ChatRequest):
    """
    Procesa un mensaje del usuario y devuelve una respuesta del bot organizacional.
    
    Args:
        req: ChatRequest con el mensaje del usuario
        
    Returns:
        ChatResponse con la respuesta del bot
        
    Raises:
        HTTPException: Si hay errores en el procesamiento
    """
    start_time = time.time()
    
    try:
        logger.info(f"Procesando mensaje: {req.message[:50]}...")
        
        # Validar que el mensaje no esté vacío
        if not req.message.strip():
            raise HTTPException(status_code=400, detail="El mensaje no puede estar vacío")
        
        # Preparar el prompt para el bot organizacional
        system_prompt = settings.SYSTEM_PROMPT
        
        # Preparar mensajes
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": req.message}
        ]
        
        # Procesar según el proveedor configurado
        if settings.AI_PROVIDER == "openai":
            data = await _process_with_openai(messages, req.temperature)
        elif settings.AI_PROVIDER == "ollama":
            data = await _process_with_ollama(messages, req.temperature)
        else:
            raise HTTPException(status_code=500, detail=f"Proveedor no soportado: {settings.AI_PROVIDER}")
        
        if not data:
            raise HTTPException(status_code=500, detail="Error al procesar el mensaje")
        
        # Extraer la respuesta
        if not data.get("choices") or not data["choices"][0].get("message"):
            raise HTTPException(status_code=500, detail="Respuesta inesperada del modelo")
        
        reply = data["choices"][0]["message"]["content"]
        tokens_used = data.get("usage", {}).get("total_tokens")
        
        processing_time = time.time() - start_time
        
        logger.info(f"Mensaje procesado exitosamente en {processing_time:.2f}s")
        
        return ChatResponse(
            reply=reply,
            model_used=settings.OPENAI_MODEL if settings.AI_PROVIDER == "openai" else settings.OLLAMA_MODEL,
            tokens_used=tokens_used,
            processing_time=processing_time
        )
        
    except requests.exceptions.Timeout:
        logger.error("Timeout en la llamada a OpenAI API")
        raise HTTPException(status_code=500, detail="Timeout en el procesamiento del mensaje")
        
    except requests.exceptions.RequestException as e:
        logger.error(f"Error en la llamada a OpenAI API: {str(e)}")
        raise HTTPException(status_code=500, detail="Error al comunicarse con OpenAI")
        
    except Exception as e:
        logger.error(f"Error inesperado: {str(e)}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Manejador personalizado para excepciones HTTP"""
    logger.error(f"HTTP Exception: {exc.status_code} - {exc.detail}")
    return {"error": f"Error {exc.status_code}", "detail": exc.detail}

async def _process_with_openai(messages: list, temperature: float):
    """Procesa mensajes usando OpenAI"""
    try:
        response = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": settings.OPENAI_MODEL,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": settings.OPENAI_MAX_TOKENS
            },
            timeout=settings.OPENAI_TIMEOUT
        )
        
        response.raise_for_status()
        return response.json()
        
    except requests.exceptions.Timeout:
        logger.error("Timeout en la llamada a OpenAI API")
        raise HTTPException(status_code=500, detail="Timeout en el procesamiento del mensaje")
        
    except requests.exceptions.RequestException as e:
        logger.error(f"Error en la llamada a OpenAI API: {str(e)}")
        raise HTTPException(status_code=500, detail="Error al comunicarse con OpenAI")

async def _process_with_ollama(messages: list, temperature: float):
    """Procesa mensajes usando Ollama"""
    try:
        return get_ollama_response(
            messages=messages,
            model=settings.OLLAMA_MODEL
        )
    except Exception as e:
        logger.error(f"Error en la llamada a Ollama: {str(e)}")
        raise HTTPException(status_code=500, detail="Error al comunicarse con Ollama")

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Manejador para excepciones generales"""
    logger.error(f"Exception no manejada: {str(exc)}")
    return {"error": "Error interno del servidor", "detail": "Ha ocurrido un error inesperado"}
