# Derivaciones IA en tres diagramas

## 1. Del texto a la decisión

![De las 120 derivaciones, 99 se procesan por reglas y 21 se consultan a Qwen](general.svg)

Las cifras corresponden al [CSV entregado](../salida.csv). La gestora decide y el médico revisa las alarmas y dudas.

## 2. ¿Cuándo interviene Qwen?

![Rutas según la presencia de alarmas y la propuesta del clasificador por palabras clave](rutas.svg)

El *baseline* clasifica por palabras clave. El [motor de seguridad](../src/hybrid/safety.py) tiene prioridad sobre cualquier propuesta.

## 3. ¿Cuándo se acepta la prioridad?

![Validación del modelo, respaldo y control de las propuestas regulares](control.svg)

**Ejemplo.** En DER-046, «sin síntomas» sugería Regular. El [control de prioridad](../src/hybrid/priority.py) detectó un hallazgo nuevo y solicitó revisión humana.

[Volver al proyecto](../README.md) · [Ver resultados](../reports/prioridad.md)
