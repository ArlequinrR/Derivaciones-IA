"""Cascada de reglas, clasificación léxica y consulta semántica selectiva."""

from src.baseline import classify
from src.hybrid.llm import ModelError, propose, validate_proposal
from src.hybrid.priority import priority_guard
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


def protect_priority(result, text, *, from_model=False):
    """Prevenir rebajas. Una señal de evolución aislada no fija prioridad."""
    if result["urgencia"] in ("Urgente", "Revisión humana"):
        return result
    action, evidence = priority_guard(text)
    if result["urgencia"] == "Regular" and action == "prefer":
        return {**result, "urgencia": "Preferente", "explicacion": evidence, "confianza": "media"}
    if result["urgencia"] == "Regular" and (action == "review" or (from_model and action != "stable")):
        if not evidence:
            fragment = " ".join(result["explicacion"].split()[:21])
            evidence = f"Falta confirmar estabilidad o control preventivo. «{fragment}»"
        return {**result, "urgencia": "Revisión humana", "confianza": "baja", "explicacion": evidence}
    return result


def predict_hybrid(derivacion_id: str, texto: str, *, provider=None) -> dict[str, str]:
    clean = anonymize(texto or "")
    safety = assess(clean)
    base = classify(clean)
    # No delegar una prioridad ya resuelta ni una revisión obligatoria al LLM.
    if base["urgencia"] != "Revisión humana" or safety.action != "pass":
        result = protect_priority(enforce(base, safety), clean)
        result["explicacion"] = "Reglas. " + " ".join(result["explicacion"].split()[:29])
        return {"derivacion_id": derivacion_id, **result}
    try:
        if provider is None:
            proposal = propose(clean)
        else:
            # El adaptador solo recibe el texto protegido, nunca el ID ni las etiquetas.
            proposal = validate_proposal(provider(clean), clean).copy()
    except (ModelError, OSError):
        result = enforce(base, safety)
        result["explicacion"] = "Respaldo. " + " ".join(result["explicacion"].split()[:29])
    else:
        if proposal["confianza"] == "baja":
            proposal["urgencia"] = "Revisión humana"
        if proposal["urgencia"] == "Revisión humana":
            proposal["confianza"] = "baja"
        result = protect_priority(enforce(proposal, safety), clean, from_model=True)
    return {"derivacion_id": derivacion_id, **result}
