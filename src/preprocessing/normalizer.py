"""Normalización para comparar palabras clave con el texto ya protegido."""

import unicodedata


def normalize(text: str) -> str:
    """Conserva puntuación y negaciones para distinguir el alcance de síntomas."""
    decomposed = unicodedata.normalize("NFD", text.lower())
    plain = "".join(char for char in decomposed if not unicodedata.combining(char))
    return " ".join(plain.split())
