# !/usr/bin/env python3
# src/agente.py - Testing Assistant INTERACTIVO con IA local



import requests
import time
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_DIR = BASE_DIR / 'config'
INPUT_DIR = BASE_DIR / 'input'
OUTPUT_DIR = BASE_DIR / 'output'
OLLAMA_URL = 'http://localhost:11434/api/generate'
MODELO = 'qwen2.5:7b'
PROMPT_FILE = CONFIG_DIR / 'testing_agent_prompt.txt'


def consultar_ollama(prompt, temperatura=0.2, max_tokens=3000, timeout=600):
    """Consulta a Ollama con timeout largo"""
    payload = {
        'model': MODELO,
        'prompt': prompt,
        'stream': False,
        'options': {'temperature': temperatura, 'num_predict': max_tokens}
    }
    print('   ⏳ Enviando consulta a Ollama (puede tomar varios minutos)...')
    inicio = time.time()
    try:
        resp = requests.post(OLLAMA_URL, json=payload, timeout=timeout)
        fin = time.time()
        print(f'   ✅ Respuesta recibida en {fin - inicio:.1f} segundos')
        return resp.json()['response']
    except requests.exceptions.Timeout:
        print(f'   ❌ Timeout después de {timeout} segundos')
        return 'ERROR: Timeout en la generacion'
    except Exception as e:
        print(f'   ❌ Error: {e}')
        return f'ERROR: {str(e)}'


def generar_especificacion_final(system_prompt, historia, supuestos_aprobados):
    """Genera la especificacion completa (version mas ligera)"""
    prompt = f'''{system_prompt}

HISTORIA DE USUARIO ORIGINAL:
{historia}

SUPUESTOS APROBADOS POR EL USUESTARIO:
{supuestos_aprobados[:2000]}

INSTRUCCION IMPORTANTE:
Genera la ESPECIFICACION DE PRUEBAS. Incluye:

1. TITULO y HISTORIA ENRIQUECIDA
2. GHERKIN: Feature + 3 escenarios (feliz, error, limite)
3. CASOS DE PRUEBA: 3 casos con ID, pasos y resultados
4. MOCKUP ASCII: pantalla principal del modulo

Se breve pero completo. No hagas preguntas.
'''

    print('\n🔧 Generando especificacion (max 5 minutos)...')
    return consultar_ollama(prompt, temperatura=0.2, max_tokens=2500, timeout=360)


def conversar_con_agente(system_prompt, historia):
    """Conversacion interactiva"""

    conversation = f'''{system_prompt}

HISTORIA DE USUARIO:
{historia}

Haz preguntas una por una para clarificar supuestos.
Espera mi respuesta antes de continuar.
'''

    respuesta_ia = consultar_ollama(conversation, timeout=180)
    print('\n' + respuesta_ia)

    for turno in range(5):  # Max 5 preguntas
        if 'listo para crear la especificacion' in respuesta_ia.lower():
            break

        print('\n' + '=' * 60)
        opcion = input('👉 Tu respuesta: ').strip()
        print('=' * 60 + '\n')

        respuesta_ia = consultar_ollama(
            f'''{system_prompt}

Historia: {historia}
Agente anterior: {respuesta_ia}
Usuario respondio: {opcion}

Continua. Si ya tienes suficiente, responde EXACTAMENTE:
"Estoy listo para crear la especificacion de pruebas"
''',
            timeout=180
        )
        print('\n' + respuesta_ia)

    return respuesta_ia


def main():
    print('=' * 60)
    print('🤖 TESTING ASSISTANT - Modo Interactivo')
    print('=' * 60)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    if not PROMPT_FILE.exists():
        print(f'❌ No existe {PROMPT_FILE}')
        return

    system_prompt = PROMPT_FILE.read_text(encoding='utf-8')
    print(f'✅ Prompt cargado')

    # Obtener historia
    historia = None
    input_file = INPUT_DIR / 'historia.txt'
    if input_file.exists():
        print(f'\n📁 Historia encontrada: {input_file.name}')
        historia = input_file.read_text(encoding='utf-8')
        print(f'📖 {historia[:100]}...')
        usar = input('¿Usar esta historia? (S/n): ').strip().lower()
        if usar == 'n':
            historia = None

    if not historia:
        historia = input('\n📝 Escribe la historia de usuario:\n> ')

    if not historia:
        print('❌ No hay historia')
        return

    print('\n🔄 Iniciando conversacion...\n')

    # Conversacion
    respuesta_final = conversar_con_agente(system_prompt, historia)

    # Generar especificacion
    if 'listo' in respuesta_final.lower():
        especificacion = generar_especificacion_final(system_prompt, historia, respuesta_final)
    else:
        especificacion = 'No se pudo completar la conversacion'

    # Guardar
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    archivo = OUTPUT_DIR / f'test_spec_{timestamp}.md'

    contenido = f'''# ESPECIFICACION DE PRUEBAS

## Historia Original
{historia}

## Especificacion Generada
{especificacion}

---
*Generado con {MODELO}*
'''
    archivo.write_text(contenido, encoding='utf-8')

    print(f'\n✅ Guardado en: {archivo}')

    if especificacion and not especificacion.startswith('ERROR'):
        print('\n' + '=' * 60)
        print(especificacion[:1000])
        print('... (ver archivo completo)')
        print('=' * 60)


if __name__ == '__main__':
    main()