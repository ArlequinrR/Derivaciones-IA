"""Ocultamiento por patrones del desafío, sin validar el dígito del RUT."""

import re
import unicodedata


_EMAIL = re.compile(r"[\w.%+-]+@[\w-]+(?:\.[\w-]+)+")
_RUT = re.compile(r"(?<!\w)\d{1,2}\.?\d{3}\.?\d{3}\s*-\s*[\dkK]\b")
_PHONE = re.compile(r"(?<!\w)(?:\+?56[ .-]*)?[29](?:[ .-]*\d){8}\b")

# Limitar el reconocimiento a nombres introducidos explícitamente para
# evitar borrar frases clínicas como «Paciente con dolor torácico».
_WORD = r"[A-ZÁÉÍÓÚÑÜ][a-záéíóúñüA-ZÁÉÍÓÚÑÜ'-]+"
_NAME = re.compile(
    rf"(?P<label>(?i:\b(?:paciente|nombre(?: del paciente)?)\b)\s*:?\s+)"
    rf"{_WORD}(?:\s+(?:(?:de la|de|del)\s+)?{_WORD}){{1,4}}\b"
)


def anonymize(text: str) -> str:
    """Sustituye identificadores conocidos antes de normalizar o clasificar."""
    text = unicodedata.normalize("NFC", text)
    text = _EMAIL.sub("[EMAIL]", text)
    text = _RUT.sub("[RUT]", text)
    text = _PHONE.sub("[TELEFONO]", text)
    return _NAME.sub(r"\g<label>[NOMBRE]", text)
