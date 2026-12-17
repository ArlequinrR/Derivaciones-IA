# Derivaciones IA en tres diagramas

## 1. Del texto a la decisión

![Protección de datos, clasificación y decisión de la gestora según la urgencia](general.svg)

La [vista de la gestora](../salida.gestora.html) ordena las propuestas por prioridad. El [CSV](../salida.csv) conserva el orden original para la evaluación.

## 2. ¿Cuándo interviene Qwen?

![Rutas según la presencia de alarmas y la propuesta del clasificador por palabras clave](rutas.svg)

El *baseline* clasifica por palabras clave. El [motor de seguridad](../src/hybrid/safety.py) tiene prioridad sobre cualquier propuesta.

## 3. ¿Cuándo se acepta la prioridad?

![Validación del modelo, respaldo y control de las propuestas regulares](control.svg)

**Ejemplo.** Si una nota de control menciona un hallazgo nuevo, el [control de prioridad](../src/hybrid/priority.py) puede pedir revisión aunque el texto diga «sin síntomas».

[Volver al proyecto](../README.md) · [Ver resultados](../reports/prioridad.md)
