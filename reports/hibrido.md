# Evaluación del híbrido

Se evaluaron 40 de 120 predicciones por ID. Las filas son referencias y las columnas son propuestas.

El F1 macro da el mismo peso a cada clase. Una revisión cuenta como falso negativo para la prioridad real y queda fuera del promedio como clase propia.

## Especialidad

**F1 macro 0.9424** · 38/40 aciertos

| Real ↓ | Cardiología | Traumatología | Dermatología | Gastroenterología | Salud mental | Otra | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Cardiología | 7 | 0 | 0 | 0 | 1 | 0 | 0.9333 |
| Traumatología | 0 | 9 | 0 | 0 | 0 | 0 | 1.0000 |
| Dermatología | 0 | 0 | 6 | 0 | 0 | 0 | 0.9231 |
| Gastroenterología | 0 | 0 | 0 | 7 | 0 | 0 | 1.0000 |
| Salud mental | 0 | 0 | 0 | 0 | 5 | 0 | 0.9091 |
| Otra | 0 | 0 | 1 | 0 | 0 | 4 | 0.8889 |

## Urgencia

**F1 macro 0.9344** · 37/40 aciertos

| Real ↓ | Urgente | Preferente | Regular | Revisión humana | F1 |
|---|---:|---:|---:|---:|---:|
| Urgente | 8 | 0 | 0 | 0 | 1.0000 |
| Preferente | 0 | 11 | 3 | 0 | 0.8800 |
| Regular | 0 | 0 | 18 | 0 | 0.9231 |

- Urgentes detectadas 8/8. Urgentes clasificadas como regulares 0.
- Revisiones 0/40. Cobertura 100.0 %.
- Aciertos de prioridad entre casos con propuesta 37/40.

## Discrepancias y abstenciones

| ID | Especialidad real | Propuesta | Urgencia real | Propuesta |
|---|---|---|---|---|
| DER-018 | Otra | Dermatología | Regular | Regular |
| DER-036 | Otra | Otra | Preferente | Regular |
| DER-046 | Cardiología | Cardiología | Preferente | Regular |
| DER-096 | Traumatología | Traumatología | Preferente | Regular |
| DER-106 | Cardiología | Salud mental | Regular | Regular |

Respaldo en 1/120 derivaciones del lote completo.

SHA-256 del CSV evaluado `1d6e900a908bec724c591536169fe714e8938e2fc25fe3a59df89010c45cf5e3`
