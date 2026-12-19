# Evaluación del híbrido

Se evaluaron 40 de 120 predicciones por ID. Las filas son referencias y las columnas son propuestas.

El F1 macro da el mismo peso a cada clase. Una revisión cuenta como falso negativo para la prioridad real y queda fuera del promedio como clase propia.

## Especialidad

**F1 macro 0.8307** · 34/40 aciertos

| Real ↓ | Cardiología | Traumatología | Dermatología | Gastroenterología | Salud mental | Otra | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Cardiología | 4 | 0 | 0 | 1 | 3 | 0 | 0.6667 |
| Traumatología | 0 | 9 | 0 | 0 | 0 | 0 | 1.0000 |
| Dermatología | 0 | 0 | 6 | 0 | 0 | 0 | 0.9231 |
| Gastroenterología | 0 | 0 | 0 | 7 | 0 | 0 | 0.8750 |
| Salud mental | 0 | 0 | 0 | 0 | 5 | 0 | 0.7692 |
| Otra | 0 | 0 | 1 | 1 | 0 | 3 | 0.7500 |

## Urgencia

**F1 macro 0.7424** · 30/40 aciertos

| Real ↓ | Urgente | Preferente | Regular | Revisión humana | F1 |
|---|---:|---:|---:|---:|---:|
| Urgente | 8 | 0 | 0 | 0 | 1.0000 |
| Preferente | 0 | 4 | 10 | 0 | 0.4444 |
| Regular | 0 | 0 | 18 | 0 | 0.7826 |

- Urgentes detectadas 8/8. Urgentes clasificadas como regulares 0.
- Revisiones 0/40. Cobertura 100.0 %.
- Aciertos de prioridad entre casos con propuesta 30/40.

## Discrepancias y abstenciones

| ID | Especialidad real | Propuesta | Urgencia real | Propuesta |
|---|---|---|---|---|
| DER-018 | Otra | Dermatología | Regular | Regular |
| DER-024 | Traumatología | Traumatología | Preferente | Regular |
| DER-036 | Otra | Otra | Preferente | Regular |
| DER-038 | Otra | Otra | Preferente | Regular |
| DER-042 | Dermatología | Dermatología | Preferente | Regular |
| DER-046 | Cardiología | Cardiología | Preferente | Regular |
| DER-052 | Otra | Gastroenterología | Regular | Regular |
| DER-057 | Cardiología | Salud mental | Regular | Regular |
| DER-059 | Cardiología | Salud mental | Regular | Regular |
| DER-085 | Salud mental | Salud mental | Preferente | Regular |
| DER-096 | Traumatología | Traumatología | Preferente | Regular |
| DER-103 | Salud mental | Salud mental | Preferente | Regular |
| DER-106 | Cardiología | Salud mental | Regular | Regular |
| DER-109 | Dermatología | Dermatología | Preferente | Regular |
| DER-120 | Cardiología | Gastroenterología | Preferente | Regular |

Respaldo en 12/120 derivaciones del lote completo.

SHA-256 del CSV evaluado `8b91e6b72050e1c9f6944c5c2d69c293ed350dbd5821c9cac657f1c15687a3e6`
