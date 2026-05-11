# src/utils.py
from pathlib import Path


def leer_archivo(path: Path) -> str:
    """Lee un archivo y devuelve su contenido"""
    if not path.exists():
        raise FileNotFoundError(f"No existe el archivo: {path}")
    return path.read_text(encoding="utf-8")


def escribir_archivo(path: Path, contenido: str) -> None:
    """Escribe contenido a un archivo (crea directorios si no existen)"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(contenido, encoding="utf-8")


def mostrar_progreso(pregunta_actual: int, total_preguntas: int) -> str:
    """Muestra barra de progreso estilo [████░░░░] 40%"""
    porcentaje = (pregunta_actual / total_preguntas) * 100
    completados = int(pregunta_actual / total_preguntas * 10)
    barra = "█" * completados + "░" * (10 - completados)
    return f"Pregunta {pregunta_actual} de {total_preguntas} [{barra}] {porcentaje:.0f}%"