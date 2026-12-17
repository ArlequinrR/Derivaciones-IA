"""Alertas léxicas de la guía ficticia. No asigna una especialidad."""

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from src.preprocessing import normalize


@dataclass(frozen=True)
class SafetyAssessment:
    action: Literal["urgent", "review", "pass"]
    reason: str
    signals: tuple[str, ...]


_PATH = Path(__file__).resolve().parents[2] / "config" / "safety.json"
# El primer elemento de cada familia es la señal principal. El resto la completa.
_RULES = {
    family: {
        name: re.compile(rf"\b(?:{pattern})\b")
        for name, pattern in criteria.items()
    }
    for family, criteria in json.loads(_PATH.read_text(encoding="utf-8")).items()
}
_BOUNDARY = re.compile(r"[,;:]|\b(?:pero|aunque|sin embargo|ahora|actualmente|con)\b")
_UNCERTAIN = re.compile(
    r"\b(?:posibles?|probable|sospecha|dudoso|descartar|no (?:se )?descarta|"
    r"no se puede descartar|antecedentes?|incierto|no se confirma|no sabe si)\b"
)
_DENIAL = re.compile(r"\b(?:sin|niega|ni|no|ausencia de|descarta)\b(?: \w+){0,4}\s*$")
_AFTER = re.compile(r"\s*(?::\s*)?(?:negad[oa]s?|ausente[s]?|descartad[oa]s?|no)\b")


def _status(sentence, match):
    before = _BOUNDARY.split(sentence[:match.start()])[-1]
    after = sentence[match.end():]
    if "?" in sentence or "¿" in sentence or _UNCERTAIN.search(before):
        return "uncertain"
    if _DENIAL.search(before) or _AFTER.match(after):
        return "negative"
    return "positive"


def assess(text: str) -> SafetyAssessment:
    """Exige coincidencia de criterios en una oración para confirmar una alarma."""
    clean = normalize(text)
    if not clean:
        return SafetyAssessment("review", "Texto vacío. Falta información para evaluar alarmas.", ())

    sentences = re.findall(r"[^.!?]+[?]?", clean)
    alerts = []
    for family, criteria in _RULES.items():
        primary = next(iter(criteria))
        states = {}
        evidence = {}
        confirmed = None
        for sentence in sentences:
            positive = {}
            for name, pattern in criteria.items():
                for match in pattern.finditer(sentence):
                    status = _status(sentence, match)
                    # Distintos síntomas acompañantes pueden coexistir con negaciones.
                    key = match.group() if name == "acompanante" else name
                    states.setdefault(key, set()).add(status)
                    if status != "negative":
                        evidence[name] = match.group()
                    if status == "positive":
                        positive[name] = match.group()
            if len(positive) == len(criteria):
                confirmed = positive

        if primary not in evidence and not (
            family == "fractura" and evidence.get("exposicion", "").startswith(("hueso ", "exposicion "))
        ):
            continue
        if any({"positive", "negative"} <= values for values in states.values()):
            label = "Datos contradictorios"
        elif any("uncertain" in values for values in states.values()):
            label = "Alarma incierta"
        elif confirmed:
            label = "Alarma"
        else:
            label = "Alarma incompleta"
        words = ", ".join((confirmed or evidence).values()).split()
        alerts.append((family, label, " ".join(words[:20])))

    if not alerts:
        return SafetyAssessment("pass", "", ())
    # Una alarma independiente confirmada conserva precedencia sobre otra parcial.
    chosen = next((item for item in alerts if item[1] == "Alarma"), alerts[0])
    action = "urgent" if chosen[1] == "Alarma" else "review"
    reason = f"{chosen[1]} por «{chosen[2]}»."
    return SafetyAssessment(action, reason, tuple(item[0] for item in alerts))
