# Evaluación del baseline

Se evaluaron 40 de 120 predicciones por ID. Las filas son referencias y las columnas son propuestas.

El F1 macro da el mismo peso a cada clase. Una revisión cuenta como falso negativo para la prioridad real y queda fuera del promedio como clase propia.

## Especialidad

**F1 macro 0.9737** · 39/40 aciertos

| Real ↓ | Cardiología | Traumatología | Dermatología | Gastroenterología | Salud mental | Otra | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Cardiología | 7 | 0 | 0 | 0 | 0 | 1 | 0.9333 |
| Traumatología | 0 | 9 | 0 | 0 | 0 | 0 | 1.0000 |
| Dermatología | 0 | 0 | 6 | 0 | 0 | 0 | 1.0000 |
| Gastroenterología | 0 | 0 | 0 | 7 | 0 | 0 | 1.0000 |
| Salud mental | 0 | 0 | 0 | 0 | 5 | 0 | 1.0000 |
| Otra | 0 | 0 | 0 | 0 | 0 | 5 | 0.9091 |

## Urgencia

**F1 macro 0.8975** · 32/40 aciertos

| Real ↓ | Urgente | Preferente | Regular | Revisión humana | F1 |
|---|---:|---:|---:|---:|---:|
| Urgente | 8 | 0 | 0 | 0 | 1.0000 |
| Preferente | 0 | 11 | 1 | 2 | 0.8800 |
| Regular | 0 | 0 | 13 | 5 | 0.8125 |

- Urgentes detectadas 8/8. Urgentes clasificadas como regulares 0.
- Revisiones 7/40. Cobertura 82.5 %.
- Aciertos de prioridad entre casos con propuesta 32/33.

## Discrepancias y abstenciones

| ID | Especialidad real | Propuesta | Urgencia real | Propuesta |
|---|---|---|---|---|
| DER-014 | Dermatología | Dermatología | Regular | Revisión humana |
| DER-018 | Otra | Otra | Regular | Revisión humana |
| DER-036 | Otra | Otra | Preferente | Revisión humana |
| DER-046 | Cardiología | Cardiología | Preferente | Regular |
| DER-074 | Traumatología | Traumatología | Regular | Revisión humana |
| DER-096 | Traumatología | Traumatología | Preferente | Revisión humana |
| DER-106 | Cardiología | Otra | Regular | Revisión humana |
| DER-114 | Otra | Otra | Regular | Revisión humana |

SHA-256 del CSV evaluado `a68acf3950a7091a60a99aefa3797d68f4da8fb590977895d7e240c3c2d824cc`
