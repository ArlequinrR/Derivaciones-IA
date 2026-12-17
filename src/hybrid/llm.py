"""Cliente Ollama con destino restringido y evidencia extractiva."""

import json
import math
import os
import re
from http.client import HTTPConnection, HTTPException
from pathlib import Path

from src.preprocessing import anonymize


MODEL = "qwen3:4b-instruct-2507-q4_K_M"
_PROMPT = Path(__file__).resolve().parents[2] / "config" / "prompt.txt"
_HOSTS = {f"http://{host}:11434": host for host in ("localhost", "127.0.0.1", "ollama")}
_CHOICES = {
    "especialidad": ["Cardiología", "Traumatología", "Dermatología",
                     "Gastroenterología", "Salud mental", "Otra"],
    "urgencia": ["Urgente", "Preferente", "Regular", "Revisión humana"],
    "confianza": ["alta", "media", "baja"],
}
_SCHEMA = {
    "type": "object",
    "properties": {
        **{key: {"type": "string", "enum": values} for key, values in _CHOICES.items()},
        "explicacion": {"type": "string", "minLength": 1},
    },
    "required": [*_CHOICES, "explicacion"],
    "additionalProperties": False,
}
_IDENTIFIER = re.compile(r"[\[\]@]|\b(?:NOMBRE|TELEFONO|EMAIL|RUT|DER-\d+)\b|\d{7,}", re.I)


class ModelError(Exception):
    """Fallo de configuración, transporte o respuesta sin datos de la derivación."""


def _unique_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ModelError("Respuesta con claves repetidas.")
    return obj


def validate_proposal(result: object, text: str) -> dict[str, str]:
    """Verifica el contrato y la evidencia de cualquier proveedor local."""
    if not isinstance(text, str) or not text.strip() or anonymize(text) != text:
        raise ModelError("Entrada vacía o sin anonimizar.")
    if not isinstance(result, dict) or result.keys() != _SCHEMA["properties"].keys():
        raise ModelError("Campos de respuesta inválidos.")
    if any(result[k] not in choices for k, choices in _CHOICES.items()):
        raise ModelError("Categorías fuera del contrato.")
    evidence = result["explicacion"]
    if (not isinstance(evidence, str) or not 1 <= len(evidence.split()) <= 30
            or evidence not in text or not re.search(r"[^\W\d_]", evidence)
            or _IDENTIFIER.search(evidence) or anonymize(evidence) != evidence):
        raise ModelError("Evidencia literal inválida o no protegida.")
    return result


def _local_model() -> str:
    name = os.getenv("OLLAMA_MODEL", MODEL)
    # Solo nombres simples y etiquetas locales, sin registros, rutas ni variantes cloud.
    if ("cloud" in name.lower()
            or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]*(?::[a-zA-Z0-9][a-zA-Z0-9._-]*)?", name)):
        raise ModelError("Modelo local inválido.")
    return name


def propose(text: str) -> dict[str, str]:
    """Solo acepta texto protegido. HTTPConnection no usa proxies ni sigue redirecciones."""
    if not isinstance(text, str) or not text.strip() or anonymize(text) != text:
        raise ModelError("Entrada vacía o sin anonimizar.")
    try:
        host = _HOSTS[os.getenv("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")]
        timeout = float(os.getenv("OLLAMA_TIMEOUT", "120"))
        if not math.isfinite(timeout) or timeout <= 0:
            raise ModelError("Tiempo de espera inválido.")
        payload = {
            "model": _local_model(),
            "stream": False,
            "format": _SCHEMA,
            "messages": [
                {"role": "system", "content": _PROMPT.read_text(encoding="utf-8")},
                {"role": "user", "content": text},
            ],
            "options": {"temperature": 0, "seed": 42, "num_ctx": 4096, "num_predict": 256},
        }
        client = HTTPConnection(host, 11434, timeout=timeout)
        try:
            client.request("POST", "/api/chat", json.dumps(payload).encode(),
                           {"Content-Type": "application/json"})
            response = client.getresponse()
            if response.status != 200:
                raise ModelError("Ollama no devolvió una respuesta satisfactoria.")
            raw = response.read(65537)
            if len(raw) > 65536:
                raise ModelError("Respuesta demasiado extensa.")
            envelope = json.loads(raw, object_pairs_hook=_unique_object)
        finally:
            client.close()
        if envelope["done"] is not True or envelope.get("done_reason") == "length":
            raise ModelError("Respuesta incompleta.")
        result = json.loads(envelope["message"]["content"], object_pairs_hook=_unique_object)
        return validate_proposal(result, text)
    except (OSError, HTTPException, ValueError, KeyError, TypeError, OverflowError, RecursionError):
        raise ModelError("Configuración, conexión o respuesta de Ollama inválida.") from None
