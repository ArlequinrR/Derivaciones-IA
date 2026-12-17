"""Indicios de prioridad no urgente de la guía ficticia. No sustituye las alarmas."""

import re

from src.preprocessing import normalize


def _pattern(expression):
    return re.compile(rf"\b(?:{expression})\b")


_DOUBT = _pattern(
    r"inciert[oa]s?|dudos[oa]s?|posibles?|sospecha de|por confirmar|"
    r"no (?:se )?(?:puede )?descartar?|informacion insuficiente|sin datos suficientes|"
    r"(?:datos|motivo|informacion|antecedentes) (?:pendientes?|incomplet[oa]s?)|"
    r"sin (?:motivo|antecedentes disponibles)|contradictori[oa]s?"
)
_PREFER = _pattern(
    r"progresiv[oa]s?|en progresion|cada vez (?:mas|peor)|empeora(?:ndo)? rapidamente|"
    r"(?:cambio|crecimiento|deterioro) rapid[oa]|lunar que (?:cambia|cambio|crece|crecio)|"
    r"(?:baja|perdida) de peso (?:sin (?:causa|explicacion)|involuntaria|inexplicada)|"
    r"(?:hipertension|presion arterial) (?:arterial )?(?:sin control|(?:mal|no) controlada|descontrolada|que no baja)|"
    r"sin (?:mejoria|respuesta al tratamiento)|no (?:mejora|responde al tratamiento)|"
    r"(?:limita|impide|afecta|dificulta) (?:el |la |las |su |sus )?"
    r"(?:trabajo|marcha|actividad(?:es)?|vida diaria|caminar|dormir|trabajar)|"
    r"limitacion funcional|dificultad para (?:trabajar|caminar|dormir|vestirse)"
)
_EVOLUTION = _pattern(
    r"nuev[oa]s?|de reciente aparicion|de inicio reciente|cambios? recientes?|"
    r"empeora(?:miento|ndo)?|aumento|crecio|en aumento|persistente[s]?|persiste[n]?|"
    r"recurrente[s]?|frecuente[s]?|(?:baja|perdida) de peso|"
    r"(?:desde hace|durante|por|hace) (?:\d+|un|una|dos|tres|cuatro|cinco|seis|"
    r"siete|ocho|nueve|diez|vari[oa]s?) (?:semanas?|mes(?:es)?)"
)
_STABLE = _pattern(
    r"estable[s]?|bien controlad[oa]s?|sin (?:cambios|sintomas|molestias|signos de alarma)|"
    r"asintomatic[oa]s?|tamizaje|cribado|certificado|control (?:anual|preventivo|de rutina|posoperatorio)|"
    r"preventiv[oa]|sin variaciones|sin modificaciones|en remision|mejora(?:ndo)?|buena evolucion"
)
_BOUNDARY = re.compile(r"[,;:.!?]|\b(?:pero|aunque|sin embargo|actualmente|con)\b")
_NEGATION = re.compile(r"\b(?:sin|no|niega|ni|ausencia de|descarta)\b(?: \w+){0,3} *$")


def priority_guard(text: str) -> tuple[str, str]:
    """Conserva la cita original aunque la búsqueda ignore acentos y espacios."""
    clean = normalize(text)
    if not clean:
        return "review", "Texto vacío. Falta evidencia."
    if clean.endswith(("...", "…")):
        ending = " ".join(text.split()[-5:])
        return "review", f"Motivo incompleto «{ending}»."
    words = list(re.finditer(r"\S+", text))
    for pattern, action, reason in (
        (_DOUBT, "review", "Incertidumbre"),
        (_PREFER, "prefer", "Criterio preferente"),
        (_EVOLUTION, "review", "Revisar evolución"),
        (_STABLE, "stable", "Indicio de estabilidad o prevención"),
    ):
        for match in pattern.finditer(clean):
            before = _BOUNDARY.split(clean[:match.start()])[-1]
            if _NEGATION.search(before):
                continue
            first = clean.count(" ", 0, match.start())
            last = clean.count(" ", 0, match.end())
            quote = text[words[first].start():words[last].end()].strip(".,;:!?")
            if "?" in text or "¿" in text:
                return "review", f"Información por confirmar «{quote}»."
            return action, f"{reason} «{quote}»."
    for word in words:
        if "?" in word.group() or "¿" in word.group():
            return "review", f"Información por confirmar «{word.group()}»."
    return "none", ""
