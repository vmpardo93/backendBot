# Organization Bot Backend

Un bot organizacional inteligente desarrollado con FastAPI que utiliza la API de OpenAI para procesar mensajes y generar respuestas contextuales.

## 🚀 Características

- **API REST** con FastAPI
- **Múltiples proveedores de IA**: OpenAI y Ollama (modelos gratuitos)
- **CORS habilitado** para integración con frontend
- **Validación de datos** con Pydantic
- **Variables de entorno** para configuración segura
- **Modelos gratuitos** para desarrollo y pruebas

## 📋 Requisitos

- Python 3.8+
- **Para OpenAI**: API Key de OpenAI
- **Para Ollama (gratuito)**: Ollama instalado localmente

## 🛠️ Instalación

1. **Clonar el repositorio**
```bash
git clone <tu-repositorio>
cd organizationBot-backend
```

2. **Crear entorno virtual**
```bash
python -m venv venv
```

3. **Activar entorno virtual**
```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

4. **Instalar dependencias**
```bash
pip install -r requirements.txt
```

5. **Configurar variables de entorno**
Crear archivo `.env` en la raíz del proyecto:

**Para usar OpenAI:**
```env
AI_PROVIDER=openai
OPENAI_API_KEY=tu_api_key_de_openai_aqui
```

**Para usar Ollama (gratuito):**
```env
AI_PROVIDER=ollama
OLLAMA_MODEL=llama2
```

## 🚀 Ejecución

### Configurar Ollama (para modelos gratuitos)
```bash
# Instalar y configurar Ollama automáticamente
python setup_ollama.py

# O manualmente:
# 1. Instalar Ollama: https://ollama.ai
# 2. Ejecutar: ollama serve
# 3. Descargar modelo: ollama pull llama2
```

### Desarrollo
```bash
# Usando el script personalizado
python run.py

# O usando uvicorn directamente
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Producción
```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

## 📚 API Endpoints

### POST /chat
Procesa un mensaje del usuario y devuelve una respuesta del bot.

**Request:**
```json
{
    "message": "Hola, ¿cómo estás?"
}
```

**Response:**
```json
{
    "reply": "¡Hola! Estoy muy bien, gracias por preguntar. ¿En qué puedo ayudarte hoy?"
}
```

## 🔧 Configuración

### Variables de Entorno

**Para OpenAI:**
- `AI_PROVIDER`: "openai"
- `OPENAI_API_KEY`: Tu clave de API de OpenAI (requerida)
- `OPENAI_MODEL`: Modelo a usar (default: "gpt-4o-mini")

**Para Ollama (gratuito):**
- `AI_PROVIDER`: "ollama"
- `OLLAMA_MODEL`: Modelo a usar (default: "llama2")
- `OLLAMA_BASE_URL`: URL del servidor Ollama (default: "http://localhost:11434")

### Configuración de CORS
El servidor está configurado para permitir llamadas desde cualquier origen (`*`). En producción, deberías limitar esto a tu dominio específico.

## 📖 Documentación de la API

Una vez que el servidor esté ejecutándose, puedes acceder a:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🧪 Testing

Para probar la API, puedes usar curl:

```bash
curl -X POST "http://localhost:8000/chat" \
     -H "Content-Type: application/json" \
     -d '{"message": "Hola, ¿qué puedes hacer?"}'
```

### Modelos Gratuitos Disponibles

**Ollama (recomendado para pruebas):**
- `llama2` - Meta's Llama 2 (7B) - Bueno para texto general
- `mistral` - Mistral 7B - Excelente rendimiento
- `phi` - Microsoft Phi-2 - Pequeño pero eficiente
- `orca-mini` - Orca Mini - Muy pequeño, rápido
- `codellama` - Code Llama - Especializado en código
- `neural-chat` - Intel's Neural Chat
- `qwen` - Alibaba Qwen
- `gemma` - Google Gemma

**Para descargar un modelo:**
```bash
ollama pull llama2
```

## 🔒 Seguridad

- ✅ Variables de entorno para API keys
- ✅ Validación de datos con Pydantic
- ⚠️ CORS configurado para desarrollo (cambiar en producción)
- ⚠️ Considerar agregar rate limiting

## 📝 Próximas Mejoras

- [ ] Manejo de errores más robusto
- [ ] Logging para debugging
- [ ] Rate limiting
- [ ] Tests unitarios
- [ ] Autenticación de usuarios
- [ ] Base de datos para historial de conversaciones

## 🤝 Contribución

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.
