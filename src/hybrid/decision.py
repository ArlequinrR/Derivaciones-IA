"""Primera etapa del híbrido. El baseline aporta la propuesta inicial."""

from src.baseline import classify
from src.hybrid.llm import ModelError, propose
from src.hybrid.safety import SafetyAssessment, assess
from src.preprocessing import anonymize


def enforce(proposal: dict[str, str], safety: SafetyAssessment) -> dict[str, str]:
    """Una propuesta posterior no puede rebajar una alerta o resolver una duda."""
    if safety.action == "urgent":
        return {**proposal, "urgencia": "Urgente",
                "explicacion": f"Revisión médica prioritaria. {safety.reason}",
                "confianza": "baja" if proposal["confianza"] == "baja" else "media"}
    if safety.action == "review":
        return {**proposal, "urgencia": "Revisión humana",
                "explicacion": safety.reason, "confianza": "baja"}
    if safety.action != "pass":
        raise ValueError("Acción de seguridad desconocida.")
    if proposal["urgencia"] == "Urgente":
        # No descartar una posible alarma por ausencia de confirmación.
        reason = "Alerta sin confirmar. " + proposal["explicacion"]
        return {**proposal, "urgencia": "Revisión humana", "confianza": "baja",
                "explicacion": " ".join(reason.split()[:30])}
    return dict(proposal)


def predict_guarded(derivacion_id: str, texto: str) -> dict[str, str]:
    clean = anonymize(texto or "")
    safety = assess(clean)
    return {"derivacion_id": derivacion_id, **enforce(classify(clean), safety)}


def predict_hybrid(derivacion_id: str, texto: str) -> dict[str, str]:
    clean = anonymize(texto or "")
    safety = assess(clean)
    if not clean.strip():
        return {"derivacion_id": derivacion_id, **enforce(classify(clean), safety)}
    try:
        proposal = propose(clean)
    except ModelError:
        result = enforce(classify(clean), safety)
        result["explicacion"] = "Respaldo. " + " ".join(result["explicacion"].split()[:29])
    else:
        if proposal["confianza"] == "baja":
            proposal["urgencia"] = "Revisión humana"
        if proposal["urgencia"] == "Revisión humana":
            proposal["confianza"] = "baja"
        result = enforce(proposal, safety)
    return {"derivacion_id": derivacion_id, **result}
