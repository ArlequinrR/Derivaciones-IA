# Derivaciones IA

**[Entrega · salida.csv](salida.csv)** · [Resultados del híbrido](reports/prioridad.md) · [Comparación con palabras clave](reports/baseline.md) · [Enunciado](PROBLEM.MD)

El componente propone especialidad, prioridad, evidencia y confianza. La gestora decide y el médico revisa alarmas o dudas. Los [120 registros son ficticios](Data/Raw/LEEME.txt). La guía del concurso no tiene validez clínica.

**Resultado principal.** En las 40 referencias, el híbrido identificó las 8 urgencias sin falsas alarmas. Ningún caso urgente o preferente pasó a Regular. Dejó 8 decisiones de prioridad en revisión humana.

## Cómo funciona

![Flujo de las 120 derivaciones desde la anonimización hasta la decisión humana](docs/general.svg)

El CSV incluye especialidad, prioridad, evidencia y confianza. [Ver cuándo interviene Qwen y cómo se valida la prioridad](docs/diagramas.md).

## Reproducción desde cero

Se necesita Docker con contenedores Linux y Compose v2 reciente. Los comandos usan CPU por defecto. No se requieren claves de API, Python local ni una GPU. La primera ejecución descarga las imágenes y el modelo de 2,5 GB. Para clonar se requiere acceso al repositorio privado. Si se usa el ZIP, abrir la carpeta extraída y comenzar por el primer comando de Docker.

```sh
git clone https://github.com/ArlequinrR/derivaciones-ia.git
cd derivaciones-ia
docker compose up -d --wait ollama
docker compose exec -T ollama ollama pull qwen3:4b-instruct-2507-q4_K_M
docker compose exec -T ollama ollama list
docker compose run --rm --build app
```

La ejecución genera **`Data/Output/hibrido/salida.csv`**. El archivo de la raíz conserva las predicciones entregadas y su SHA-256 figura en el [informe](reports/prioridad.md). El programa no lee esa copia. En la ejecución de referencia hubo 99 filas por reglas, 20 respuestas aceptadas de Qwen y 1 respaldo. Si Qwen no aporta ninguna respuesta, verificar el modelo con `ollama list` dentro del contenedor y revisar la disponibilidad del servicio.

Para usar una GPU NVIDIA compatible, con Compose 2.30 o posterior, sustituir `docker compose` por `docker compose -f compose.yaml -f compose.gpu.yaml` durante toda la ejecución.

**Qué resultados esperar.** La entrega se generó con GPU. Al repetir el flujo en un clon limpio, coinciden las 40 prioridades oficiales y el F1 de urgencia (90,62 %). El CSV puede variar incluso con la misma semilla.

| Ejecución | Diferencias frente al archivo entregado |
|---|---|
| [CPU, volumen inicial vacío](reports/reproduccion-cpu.md) | Solo cambió la especialidad en DER-018 y DER-056. El F1 de especialidad fue 97,37 %. |
| [GPU, segunda ejecución](reports/reproduccion-gpu.md) | Se reprodujeron ambos F1. DER-049 se mantuvo en revisión sin usar respaldo. DER-056 pasó de revisión a Preferente. Ninguno tiene etiqueta oficial. |

Para recalcular exactamente las métricas publicadas sin inferencia, en un clon nuevo crear `Data/Output/hibrido/`, copiar allí el `salida.csv` de la raíz y ejecutar `docker compose run --rm --no-deps --build app python -m src.evaluation.metrics --hibrido`.

### Verificar y comparar

Desde la raíz, con la imagen anterior ya construida. Los primeros dos comandos ejecutan las pruebas y comprueban el CSV recién generado. Los siguientes calculan las métricas del híbrido y reproducen el baseline sin sobrescribir el híbrido.

```sh
docker compose run --rm --no-deps app python -m unittest discover -s tests
docker compose run --rm --no-deps app python -m tests.test_acceptance
docker compose run --rm --no-deps app python -m src.evaluation.metrics --hibrido
docker compose run --rm --no-deps app python main.py
docker compose run --rm --no-deps app python -m src.evaluation.metrics
```

Los informes se guardan en `Data/Output/hibrido/evaluacion.md` y `Data/Output/evaluacion.md`, respectivamente. Las dos pruebas complementarias consultan Ollama y guardan `robustez.md` y `validacion.md` junto al CSV híbrido. Al terminar, detener el proyecto conserva el modelo en el volumen de Docker.

```sh
docker compose run --rm --no-deps app python -m src.evaluation.robustness --hibrido
docker compose run --rm --no-deps app python -m src.evaluation.validation
docker compose down
```

El [script de ejecución](main.py) y el [evaluador](src/evaluation/metrics.py) son independientes. Solo el segundo necesita las etiquetas para calcular métricas. El [contrato de salida](Data/Raw/formato_salida.md) exige cinco columnas. Se verificaron 120 identificadores únicos, evidencia textual en las 120 explicaciones y un máximo de 19 palabras por explicación en la entrega. En una simulación de indisponibilidad, las 21 consultas previstas devolvieron respaldo marcado.

## Resultados del concurso

| Método sobre 40 referencias | Recall urgente | Recall preferente | Preferente → Regular | Revisión | F1 macro urgencia | F1 macro especialidad |
|---|---:|---:|---:|---:|---:|---:|
| [Palabras clave](reports/baseline.md) | 8/8 | 11/14 | 1 | 7/40 | 89,75 % | 97,37 % |
| [Híbrido anterior](reports/hibrido.md) | 8/8 | 11/14 | 3 | 0/40 | 93,44 % | 94,24 % |
| [Híbrido entregado](reports/prioridad.md) | 8/8 | 11/14 | 0 | 8/40 | 90,62 % | 94,24 % |

Se priorizan la sensibilidad de urgentes y las rebajas de prioridad. Una revisión es segura según el concurso y cuenta como abstención, no como detección. El F1 macro pondera por igual cada clase y penaliza las abstenciones como falsos negativos. Entre las 32 prioridades resueltas hubo 32 aciertos. Las 8 revisiones corresponden a 3 preferentes y 5 regulares. En el lote completo hubo 23 revisiones de 120. Las otras 80 filas carecen de etiquetas oficiales.

### Tres errores o limitaciones de la entrega

| Caso | Resultado y explicación |
|---|---|
| DER-018 | La nota pide inmunología, que corresponde a Otra. Qwen propuso Dermatología pese a citar el destino explícito. La prioridad quedó en revisión. |
| DER-106 | La solicitud de certificado deportivo no identifica especialista. El modelo propuso Salud mental con confianza alta. La referencia indica Cardiología. |
| DER-119 | La regla temporal activó revisión por dos semanas de evolución pese a la mejoría descrita. La referencia es Regular. Esto ilustra el costo de la política conservadora. |

## Diseño y límites

- **Seguridad.** El [motor](src/hybrid/safety.py) aplica las siete familias de la [guía ficticia](Data/Raw/guia_urgencia.md). Una alarma confirmada se conserva como Urgente con indicación de revisión médica. Los indicios incompletos o contradictorios detectados pasan a revisión.
- **Consulta selectiva.** El [flujo](src/hybrid/decision.py) consulta a Qwen cuando el [baseline](src/baseline/classifier.py) se abstiene y las reglas permiten continuar. Consultar a [Qwen en todas las filas](reports/qwen-directo.md) rebajó 10 de 14 preferentes. El [control de prioridad](src/hybrid/priority.py) exige evidencia para aceptar Regular del modelo. La confianza es cualitativa.
- **Privacidad.** El [anonimizador](src/preprocessing/anonymizer.py) oculta nombres, teléfonos, correos y RUT antes de clasificar. Ollama recibe solo el texto protegido, sin puertos publicados y con nube desactivada. Los patrones cubren los 10 casos de prueba. Otros formatos pueden escapar al filtro. No usar con datos reales.
- **Respaldo.** Si Ollama falla o la propuesta incumple el [contrato](Data/Raw/formato_salida.md), la explicación comienza con «Respaldo.» y se conserva la regla simple protegida. Se valida la presencia de evidencia textual. Una cita puede ser insuficiente para justificar la clasificación.
- **Costo y versiones.** US$0 de API por derivación. Electricidad y equipo quedan fuera del cálculo. Python 3.13.12, Ollama 0.15.6 y Qwen3 4B Instruct 2507 Q4_K_M, ID observado `0edcdef34593`. Temperatura 0 y semilla 42 reducen la variación. CPU y GPU pueden producir salidas distintas.
- **Generalización.** El [prompt](config/prompt.txt) no contiene ejemplos etiquetados. Se observaron resultados durante el desarrollo. De los 80 casos sin referencia, 63 repiten un motivo ya etiquetado. El desempeño sobre ocho urgencias no basta para demostrar seguridad clínica.

## Pruebas complementarias

| Conjunto independiente de las 40 referencias | Urgentes detectadas | Urgentes en revisión | Dudas revisadas |
|---|---:|---:|---:|
| [Robustez conocida, 18 casos](reports/prioridad-robustez.md) | 3/4 | 1/4 | 5/6 |
| [Validación reservada, 16 casos](reports/validacion-v2.md) | 2/5 | 3/5 | 1/2 |

Las 18 pruebas de robustez orientaron el desarrollo. Los 16 casos adicionales se reservaron antes de evaluar la última versión. El informe guardado incluye la comparación histórica con `380bdcd`. Un clon limpio calcula solo la versión actual. En los casos reservados no mejoró el recall de urgencias. El sistema puede omitir señales expresadas de formas distintas y derivar casos estables a revisión.
