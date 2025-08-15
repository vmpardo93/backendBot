#!/usr/bin/env python3
"""
Script independiente para instalar Ollama y descargar modelos gratuitos
"""
import subprocess
import sys
import os
import requests
import time

def check_ollama_installed():
    """Verifica si Ollama está instalado"""
    try:
        result = subprocess.run(['ollama', '--version'], capture_output=True, text=True)
        return result.returncode == 0
    except FileNotFoundError:
        return False

def install_ollama():
    """Instala Ollama según el sistema operativo"""
    print("🔧 Instalando Ollama...")
    
    if sys.platform == "win32":
        print("📥 Descargando Ollama para Windows...")
        print("Por favor, visita: https://ollama.ai/download/windows")
        print("Descarga e instala el archivo .msi")
        print("Después de instalar, ejecuta: ollama serve")
        return False
    elif sys.platform == "darwin":
        print("📥 Instalando Ollama para macOS...")
        try:
            subprocess.run(['brew', 'install', 'ollama'], check=True)
            return True
        except subprocess.CalledProcessError:
            print("❌ Error: Homebrew no está instalado")
            print("Instala Homebrew desde: https://brew.sh")
            return False
    else:
        print("📥 Instalando Ollama para Linux...")
        try:
            subprocess.run(['curl', '-fsSL', 'https://ollama.ai/install.sh', '|', 'sh'], shell=True, check=True)
            return True
        except subprocess.CalledProcessError:
            print("❌ Error al instalar Ollama")
            return False

def start_ollama_service():
    """Inicia el servicio de Ollama"""
    print("🚀 Iniciando servicio de Ollama...")
    
    if sys.platform == "win32":
        print("En Windows, Ollama se ejecuta automáticamente después de la instalación")
        return True
    else:
        try:
            subprocess.run(['ollama', 'serve'], start_new_session=True)
            time.sleep(3)  # Esperar a que el servicio inicie
            return True
        except Exception as e:
            print(f"❌ Error al iniciar Ollama: {e}")
            return False

def check_ollama_running():
    """Verifica si Ollama está ejecutándose"""
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        return response.status_code == 200
    except:
        return False

def download_model(model_name: str):
    """Descarga un modelo específico"""
    print(f"📥 Descargando modelo: {model_name}")
    try:
        result = subprocess.run(['ollama', 'pull', model_name], check=True)
        return result.returncode == 0
    except subprocess.CalledProcessError as e:
        print(f"❌ Error al descargar {model_name}: {e}")
        return False

def create_env_file():
    """Crea el archivo .env con configuración de Ollama"""
    env_content = """# Configuration for Organization Bot Backend

# AI Provider Configuration
AI_PROVIDER=ollama

# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2

# Server Configuration
HOST=0.0.0.0
PORT=8000
RELOAD=True

# Logging Configuration
LOG_LEVEL=INFO
"""
    
    try:
        with open('.env', 'w') as f:
            f.write(env_content)
        print("✅ Archivo .env creado con configuración de Ollama")
        return True
    except Exception as e:
        print(f"❌ Error al crear .env: {e}")
        return False

def main():
    """Función principal"""
    print("🤖 Configurando Ollama para modelos gratuitos")
    print("=" * 50)
    
    # Verificar si Ollama está instalado
    if not check_ollama_installed():
        print("❌ Ollama no está instalado")
        if not install_ollama():
            print("❌ No se pudo instalar Ollama automáticamente")
            print("Por favor, instálalo manualmente desde: https://ollama.ai")
            return False
        print("✅ Ollama instalado correctamente")
    else:
        print("✅ Ollama ya está instalado")
    
    # Verificar si Ollama está ejecutándose
    if not check_ollama_running():
        print("🔄 Ollama no está ejecutándose")
        if not start_ollama_service():
            print("❌ No se pudo iniciar Ollama")
            print("Ejecuta manualmente: ollama serve")
            return False
        print("✅ Ollama iniciado correctamente")
    else:
        print("✅ Ollama ya está ejecutándose")
    
    # Modelos recomendados para pruebas
    recommended_models = [
        "llama2",      # Meta's Llama 2 (7B) - Bueno para texto general
        "mistral",     # Mistral 7B - Excelente rendimiento
        "phi",         # Microsoft Phi-2 - Pequeño pero eficiente
        "orca-mini",   # Orca Mini - Muy pequeño, rápido
    ]
    
    print("\n📋 Modelos recomendados para pruebas:")
    for i, model in enumerate(recommended_models, 1):
        print(f"  {i}. {model}")
    
    print("\n💡 Recomendación: Empieza con 'llama2' o 'mistral'")
    
    # Descargar modelo por defecto
    default_model = "llama2"
    print(f"\n📥 Descargando modelo por defecto: {default_model}")
    if download_model(default_model):
        print(f"✅ {default_model} descargado correctamente")
    else:
        print(f"❌ Error al descargar {default_model}")
        return False
    
    # Crear archivo .env
    print("\n📝 Creando archivo de configuración...")
    if create_env_file():
        print("✅ Configuración completada!")
    else:
        print("⚠️  Configuración parcial completada")
    
    print("\n🎉 ¡Ollama está listo para usar!")
    print("\n📝 Para ejecutar tu bot:")
    print("1. Activa tu entorno virtual:")
    print("   venv\\Scripts\\activate")
    print("\n2. Ejecuta tu bot:")
    print("   python run.py")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
