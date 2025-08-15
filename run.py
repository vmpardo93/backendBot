#!/usr/bin/env python3
"""
Script de inicio para el Organization Bot Backend
"""
import uvicorn
import sys
import os
from config import settings

def main():
    """Función principal para ejecutar el servidor"""
    try:
        print("🚀 Iniciando Organization Bot Backend...")
        print(f"📡 Servidor: http://{settings.HOST}:{settings.PORT}")
        print(f"📚 Documentación: http://{settings.HOST}:{settings.PORT}/docs")
        print(f"🔧 Modo reload: {'Activado' if settings.RELOAD else 'Desactivado'}")
        print("=" * 50)
        
        # Ejecutar el servidor
        uvicorn.run(
            "main:app",
            host=settings.HOST,
            port=settings.PORT,
            reload=settings.RELOAD,
            log_level=settings.LOG_LEVEL.lower()
        )
        
    except KeyboardInterrupt:
        print("\n🛑 Servidor detenido por el usuario")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Error al iniciar el servidor: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
