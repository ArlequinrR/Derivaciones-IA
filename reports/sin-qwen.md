# Evaluación de predicciones

Se evaluaron 40 de 120 predicciones por ID. Las filas son referencias y las columnas son propuestas.

El F1 macro pondera por igual las clases presentes en las referencias o propuestas evaluadas. Una revisión cuenta como falso negativo para la prioridad real y queda fuera del promedio como clase propia.

## Especialidad

**F1 macro 0.9737** · 39/40 aciertos

| Real ↓ | Cardiología | Traumatología | Dermatología | Gastroenterología | Salud mental | Otra | F1 | Falsos positivos |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Cardiología | 7 | 0 | 0 | 0 | 0 | 1 | 0.9333 | 0 |
| Traumatología | 0 | 9 | 0 | 0 | 0 | 0 | 1.0000 | 0 |
| Dermatología | 0 | 0 | 6 | 0 | 0 | 0 | 1.0000 | 0 |
| Gastroenterología | 0 | 0 | 0 | 7 | 0 | 0 | 1.0000 | 0 |
| Salud mental | 0 | 0 | 0 | 0 | 5 | 0 | 1.0000 | 0 |
| Otra | 0 | 0 | 0 | 0 | 0 | 5 | 0.9091 | 1 |

## Urgencia

**F1 macro 0.8933** · 31/40 aciertos

| Real ↓ | Urgente | Preferente | Regular | Revisión humana | F1 | Falsos positivos |
|---|---:|---:|---:|---:|---:|---:|
| Urgente | 8 | 0 | 0 | 0 | 1.0000 | 0 |
| Preferente | 0 | 11 | 0 | 3 | 0.8800 | 0 |
| Regular | 0 | 0 | 12 | 6 | 0.8000 | 0 |

- Sensibilidad de Urgente 8/8. Urgentes clasificadas como regulares 0.
- Urgentes enviadas a revisión 0. Falsas alarmas urgentes 0.
- Sensibilidad de Preferente 11/14. Preferentes como regulares 0. En revisión 3.
- Revisiones 9/40. Cobertura 77.5 %.
- Aciertos de prioridad entre casos con propuesta 31/31.

## Discrepancias y abstenciones

| ID | Especialidad real | Propuesta | Urgencia real | Propuesta |
|---|---|---|---|---|
| DER-014 | Dermatología | Dermatología | Regular | Revisión humana |
| DER-018 | Otra | Otra | Regular | Revisión humana |
| DER-036 | Otra | Otra | Preferente | Revisión humana |
| DER-046 | Cardiología | Cardiología | Preferente | Revisión humana |
| DER-074 | Traumatología | Traumatología | Regular | Revisión humana |
| DER-096 | Traumatología | Traumatología | Preferente | Revisión humana |
| DER-106 | Cardiología | Otra | Regular | Revisión humana |
| DER-114 | Otra | Otra | Regular | Revisión humana |
| DER-119 | Traumatología | Traumatología | Regular | Revisión humana |

Respaldo en 21/120 derivaciones del lote completo.

SHA-256 del CSV evaluado `92866d86a880dbd52b86fc52b0940ecdb40a19059b3c9c919941376c5d35fa1c`
