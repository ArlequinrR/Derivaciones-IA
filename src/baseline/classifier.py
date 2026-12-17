"""Reglas léxicas sin inferencia clínica ni acceso a etiquetas."""

import json
import re
import unicodedata
from pathlib import Path

from src.preprocessing import normalize


def _load_patterns():
    path = Path(__file__).resolve().parents[2] / "config" / "keywords.json"
    rules = json.loads(path.read_text(encoding="utf-8"))
    return {
        field: {
            label: re.compile(r"\b(?:" + "|".join(re.escape(normalize(w)) for w in words) + r")\b")
            for label, words in categories.items()
        }
        for field, categories in rules.items()
    }


_PATTERNS = _load_patterns()
_NEGATION = re.compile(r"\b(?:sin|niega|ni|no presenta|no refiere) $")
_REVIEW = "Revisión humana"


def classify(text: str) -> dict[str, str]:
    """Recibe únicamente texto ya anonimizado. La confianza es heurística."""
    original = " ".join(unicodedata.normalize("NFC", text).lower().split())
    clean = normalize(original)

    def quote(match):
        # En español las vocales acentuadas en NFC ocupan una posición.
        source = original if len(original) == len(clean) else clean
        negation = _NEGATION.search(clean[:match.start()])
        start = negation.start() if negation else match.start()
        return source[start:match.end()]
    # Una mención negada puede indicar el área de consulta, pero no una alarma.
    areas = {
        label: quote(match)
        for label, pattern in _PATTERNS["especialidad"].items()
        if (match := pattern.search(clean))
    }
    specialty = next(iter(areas)) if len(areas) == 1 else "Otra"
    priority = _REVIEW
    evidence = ""
    for level in ("Urgente", "Preferente", "Regular"):
        for match in _PATTERNS["urgencia"][level].finditer(clean):
            if not _NEGATION.search(clean[:match.start()]):
                priority, evidence = level, quote(match)
                break
        if evidence:
            break

    if len(areas) != 1:
        priority = _REVIEW
        reason = "Especialidad ambigua" if areas else "Especialidad sin identificar"
        evidence = evidence or ", ".join(list(areas.values())[:2]) or " ".join(original.split()[:10])
        explanation = f"{reason}. Indicio «{evidence}»." if evidence else "Texto vacío. Se requiere revisión."
    elif priority == _REVIEW:
        explanation = f"«{areas[specialty]}» orienta a {specialty}. Prioridad incierta."
    else:
        explanation = f"{specialty}. El texto menciona «{areas[specialty]}». Prioridad por «{evidence}»."

    return {
        "especialidad": specialty,
        "urgencia": priority,
        "explicacion": explanation,
        "confianza": "baja" if priority == _REVIEW else "media",
    }
