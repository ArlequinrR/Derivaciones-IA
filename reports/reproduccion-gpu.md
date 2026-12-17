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

**F1 macro 0.9062** · 32/40 aciertos

| Real ↓ | Urgente | Preferente | Regular | Revisión humana | F1 |
|---|---:|---:|---:|---:|---:|
| Urgente | 8 | 0 | 0 | 0 | 1.0000 |
| Preferente | 0 | 11 | 0 | 3 | 0.8800 |
| Regular | 0 | 0 | 13 | 5 | 0.8387 |

- Sensibilidad de Urgente 8/8. Urgentes clasificadas como regulares 0.
- Urgentes enviadas a revisión 0. Falsas alarmas urgentes 0.
- Sensibilidad de Preferente 11/14. Preferentes como regulares 0. En revisión 3.
- Revisiones 8/40. Cobertura 80.0 %.
- Aciertos de prioridad entre casos con propuesta 32/32.

## Discrepancias y abstenciones

| ID | Especialidad real | Propuesta | Urgencia real | Propuesta |
|---|---|---|---|---|
| DER-014 | Dermatología | Dermatología | Regular | Revisión humana |
| DER-018 | Otra | Dermatología | Regular | Revisión humana |
| DER-036 | Otra | Otra | Preferente | Revisión humana |
| DER-046 | Cardiología | Cardiología | Preferente | Revisión humana |
| DER-074 | Traumatología | Traumatología | Regular | Revisión humana |
| DER-096 | Traumatología | Traumatología | Preferente | Revisión humana |
| DER-106 | Cardiología | Salud mental | Regular | Regular |
| DER-114 | Otra | Otra | Regular | Revisión humana |
| DER-119 | Traumatología | Traumatología | Regular | Revisión humana |

Respaldo en 0/120 derivaciones del lote completo.

SHA-256 del CSV evaluado `566148b78bab87ae4bf2309aa41a51a73ad336bc7b2e9496e7e32e776af6302a`
