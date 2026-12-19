# Auditoría de aceptación · híbrido selectivo

**Decisión recomendada.** Mantener revisión humana cuando la única razón para asignar Regular sea la confianza declarada por Qwen. Probar esta política antes de adoptarla. Las 20 respuestas aceptadas del modelo en el lote fueron Regular con confianza alta. Solo siete de las 21 consultas tienen referencia.

Se auditó la versión `380bdcd` sin cambiar las predicciones. La huella SHA-256 del CSV coincide con el [informe oficial](hibrido.md). El evaluador independiente revisó las discrepancias. Los casos ficticios ya se usaron en desarrollo.

| Criterio | Dictamen y evidencia |
|---|---|
| CA1 · Seguridad | 8/8 urgentes detectadas y 0 regulares entre ellas. Las referencias oficiales no etiquetan las dudas por separado. En [robustez](hibrido-robustez.md), las cuatro urgentes fueron a revisión, ninguna se identificó directamente. Solo 4/6 dudas recibieron revisión. R11 contenía versiones incompatibles y R17 carecía de motivo. |
| CA2 · Privacidad | Sin fugas en los 10 casos de prueba. Al repetir el flujo con transporte simulado, los 21 mensajes coincidieron con el texto protegido. Cinco de ellos procedían de los diez casos con identificadores. No se inspeccionó tráfico histórico. |
| CA3 · Evidencia | 120/120 contienen datos del texto tras normalizar, con un máximo de 15 palabras. Citar no garantiza justificar. DER-018 menciona inmunología y se dirige a Dermatología. |
| CA4 · Respaldo | 21/21 tiempos de espera simulados conservaron destino y prioridad del baseline protegido y marcaron el respaldo. El lote original contiene un respaldo. |
| CA5 · Documentación | El [README](../README.md) incluye la comparación y tres errores explicados. |

## Qué cambió en las 40 referencias

| Indicador | [Baseline](../baseline.md) | Híbrido |
|---|---:|---:|
| Sensibilidad de Urgente | 8/8 | 8/8 |
| Sensibilidad de Preferente | 11/14 | 11/14 |
| Preferente → Regular | 1/14 | 3/14 |
| Preferente → Revisión | 2/14 | 0/14 |
| Regular correctamente clasificada | 13/18 | 18/18 |
| F1 macro de urgencia | 89,75 % | 93,44 % |

El aumento de F1 viene de la clase Regular. DER-046 ya se rebajaba por «sin síntomas» pese al soplo nuevo. Al resolver abstenciones, Qwen asignó Regular al crecimiento con dificultad para tragar de DER-036 y al dolor irradiado de cinco semanas de DER-096. La guía no especifica todos los límites entre Regular y Preferente. Conviene adjudicar los casos ambiguos antes de modificar reglas. DER-058 combina etiqueta Regular con señal de alarma y merece revisión de referencia.

## Próxima validación

1. Registrar primero Urgente → Regular, [sensibilidad](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.recall_score.html) por prioridad y derivaciones a revisión. Medir también precisión y carga de revisión para evitar que declarar todo urgente o abstenerse parezca óptimo.
2. Mantener [F1 macro](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.f1_score.html) para comparar clases. No distingue el costo de rebajar una prioridad del de pedir revisión. [ROC-AUC](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.roc_auc_score.html) evalúa ordenamiento entre umbrales y requiere una puntuación de urgencia comparable. La confianza en la categoría elegida no sirve para ese fin.
3. Comparar la política actual con una que exija evidencia afirmativa de estabilidad, control o tamizaje para resolver una duda como Regular. Medir cuántas rebajas evita y cuántas revisiones añade. Usar familias de motivos inéditas, etiquetadas sin ver predicciones y agrupadas con sus paráfrasis. Congelar criterios antes de evaluar.
