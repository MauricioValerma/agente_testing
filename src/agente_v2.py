# !/usr/bin/env python3
# src/agente_v2.py - Version simplificada y funcional

import requests
import time
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_DIR = BASE_DIR / "config"
INPUT_DIR = BASE_DIR / "input"
OUTPUT_DIR = BASE_DIR / "output"
OLLAMA_URL = "http://localhost:11434/api/generate"
MODELO = "qwen2.5:7b"
PROMPT_FILE = CONFIG_DIR / "testing_agent_prompt.txt"


def consultar_ollama(prompt, temperatura=0.2):
    """Consulta simple a Ollama"""
    payload = {
        "model": MODELO,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": temperatura, "num_predict": 2000}
    }
    print("   Enviando consulta a Ollama...")
    inicio = time.time()
    resp = requests.post(OLLAMA_URL, json=payload, timeout=120)
    fin = time.time()
    print(f"   Respuesta recibida en {fin - inicio:.1f} segundos")
    return resp.json()["response"]


def main():
    print("=" * 60)
    print("🤖 TESTING ASSISTANT - Version Simple")
    print("=" * 60)

    # Crear directorios
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Verificar prompt
    if not PROMPT_FILE.exists():
        print(f"❌ No existe {PROMPT_FILE}")
        print("   Crea el archivo config/testing_agent_prompt.txt")
        return

    system_prompt = PROMPT_FILE.read_text(encoding="utf-8")
    print(f"✅ Prompt cargado ({len(system_prompt)} caracteres)")

    # Obtener historia
    historia = None
    input_file = INPUT_DIR / "historia.txt"
    if input_file.exists():
        print(f"\n📁 Historia encontrada en {input_file}")
        historia = input_file.read_text(encoding="utf-8")
        print(f"\n{historia}\n")
        usar = input("¿Usar esta historia? (S/n): ").strip().lower()
        if usar == 'n':
            historia = None

    if not historia:
        historia = input("\n📝 Escribe la historia de usuario:\n> ")

    if not historia:
        print("❌ No hay historia para procesar")
        return

    print("\n🔄 Procesando con IA...\n")

    # Construir prompt completo
    prompt_completo = f"""{system_prompt}

HISTORIA DE USUARIO:
{historia}

Instruccion: Genera la especificacion de pruebas completa incluyendo:
- Historia enriquecida
- Supuestos (lista numerada)
- Escenarios Gherkin
- Casos de prueba
- Mockup ASCII
"""

    try:
        respuesta = consultar_ollama(prompt_completo)

        # Guardar resultado
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        archivo = OUTPUT_DIR / f"test_spec_{timestamp}.md"
        archivo.write_text(respuesta, encoding="utf-8")

        print("\n" + "=" * 80)
        print(respuesta)
        print("=" * 80)
        print(f"\n✅ Especificacion guardada en: {archivo}")

    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    main()