
# src/config.py
import os
from pathlib import Path

# Directorios
BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "output"
LOGS_DIR = BASE_DIR / "logs"

# Crear directorios si no existen
OUTPUT_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

# Configuración de Ollama
OLLAMA_URL = "http://localhost:11434/api/generate"
MODELO = "qwen2.5:7b"

# Configuración del LLM
TEMPERATURA_BAJA = 0.2      # para tareas estructuradas (Gherkin, casos)
TEMPERATURA_MEDIA = 0.3     # para mockups
TEMPERATURA_ALTA = 0.7      # para brainstorming (si aplica)

# Límites
MAX_TOKENS_GENERAL = 1000
MAX_TOKENS_GHERKIN = 800
MAX_TOKENS_MOCKUP = 500