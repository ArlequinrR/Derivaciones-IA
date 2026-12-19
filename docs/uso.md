# Uso y evaluación

[Volver al README](../README.md) · [Flujo de decisión](diagramas.md)

## Procesar otros lotes

Cada CSV generado tiene una vista de solo lectura al lado. La gestora abre `lote.gestora.html` para consultar `lote.csv`. Los contadores muestran el total del lote. Dentro de cada prioridad se conserva el orden original. «Limpiar filtros» recupera todas las propuestas. Para regenerar la vista sin ejecutar el modelo, el evaluador usa `python -m src.gestora Data/Output/lote.csv` con el CSV de resultados.

El evaluador puede clonar el repositorio público o extraer el ZIP. La [ejecución local](../README.md#ejecución-local) utiliza Docker con contenedores Linux y Compose v2 reciente.

| Archivo CSV UTF-8 | Columnas requeridas |
|---|---|
| Entrada | `derivacion_id,texto` |
| Etiquetas opcionales | `derivacion_id,especialidad,urgencia` |
| [Salida](../Data/Raw/formato_salida.md) | `derivacion_id,especialidad,urgencia,explicacion,confianza` |

Cada ID debe ser único, sin datos personales. Se admiten columnas adicionales y lotes no vacíos de distintos tamaños. La entrada no requiere edad ni etiquetas. El formato requiere comillas dobles alrededor de textos que contengan comas. Un texto vacío se envía a revisión. Los identificadores duplicados interrumpen el lote sin reemplazar el resultado previo.

En Docker, el evaluador coloca las entradas en `Data/Entrada/` (solo lectura) y escribe en `Data/Output/`. Ambas carpetas quedan fuera de Git salvo los marcadores de directorio. El CSV entregado en la raíz permanece intacto.

```sh
docker compose run --rm app python main.py --entrada Data/Entrada/lote.csv --salida Data/Output/lote.csv
docker compose run --rm --no-deps app python -m src.evaluation.metrics --etiquetas Data/Entrada/etiquetas.csv --predicciones Data/Output/lote.csv --informe Data/Output/lote.md
```

El segundo comando requiere al menos una referencia y acepta un subconjunto de los IDs procesados. Si falta una predicción para un ID etiquetado, falla. Una clase sin referencias tiene sensibilidad N/D. El F1 macro incluye las clases observadas en referencias o predicciones evaluadas. Una revisión cuenta como falso negativo para la urgencia real. Las referencias usan Urgente, Preferente o Regular.

## Cambiar de modelo o proveedor

El modo predeterminado usa Ollama local, Qwen3 4B Instruct 2507 Q4_K_M, temperatura 0 y semilla 42. Para probar otro modelo instalado que admita JSON estructurado, el evaluador sustituye `MODELO` por su nombre y etiqueta locales.

```sh
docker compose exec -T ollama ollama pull MODELO
docker compose run --rm -e OLLAMA_MODEL=MODELO app python main.py --entrada Data/Entrada/lote.csv --salida Data/Output/alternativo.csv
```

Para integrar otro proveedor desde Python, el desarrollador pasa una función a `run` de [src.pipeline](../src/pipeline.py) mediante `provider=mi_funcion`. Recibe únicamente el texto protegido y devuelve un diccionario con `especialidad`, `urgencia`, `confianza` (alta, media o baja) y `explicacion` (cita literal de hasta 30 palabras). El adaptador debe comunicar fallos mediante `ModelError` u `OSError`. La [validación](../src/hybrid/llm.py) y el control de prioridad se aplican también a sus respuestas. No se incluye ningún servicio externo.

Sin Docker, el proyecto requiere Python 3.10 o posterior y los mismos comandos desde `python`. Para clasificar con Qwen, Ollama debe escuchar en el puerto local 11434. Para ejecutar sin IA, el evaluador usa `python main.py --seguridad` o `python main.py --baseline`. El segundo sirve como comparación de palabras clave.

## Verificar la entrega sin Docker

Desde la raíz del proyecto, el evaluador puede usar Python 3.10 o posterior sin instalar dependencias ni descargar Qwen.

```sh
python -m tests.test_acceptance --entrega
python -m unittest discover -s tests
python -m src.evaluation.metrics --predicciones salida.csv --informe Data/Output/entrega.md
```

El primer comando comprueba el CSV de la raíz. Sin `--entrega`, la prueba usa `Data/Output/hibrido/salida.csv` si existe y, en su ausencia, el CSV de la raíz. La consola indica qué archivo evaluó. El segundo comando ejecuta la suite local y el tercero recalcula las métricas sin generar predicciones.

## Reproducir la evaluación del desafío

Tras la ejecución local con Docker, el evaluador ejecuta las pruebas y evalúa el lote original. Solo las pruebas de aceptación del desafío exigen los tamaños concretos del enunciado.

```sh
docker compose run --rm --no-deps app python -m unittest discover -s tests
docker compose run --rm --no-deps app python -m tests.test_acceptance
docker compose run --rm --no-deps app python -m src.evaluation.metrics
docker compose run --rm --no-deps app python main.py --baseline
docker compose run --rm --no-deps app python -m src.evaluation.metrics --baseline
```

La evaluación genera `Data/Output/hibrido/evaluacion.md` y `Data/Output/evaluacion.md`.

Las pruebas adicionales generan `robustez.md` y `validacion.md` junto al CSV híbrido. Al detener los servicios se conserva el modelo.

```sh
docker compose run --rm --no-deps app python -m src.evaluation.robustness --hibrido
docker compose run --rm --no-deps app python -m src.evaluation.validation
docker compose down
```

Con NVIDIA compatible y Compose 2.30 o posterior, el evaluador sustituye `docker compose` por `docker compose -f compose.yaml -f compose.gpu.yaml` en todos los comandos.

## Comparar las mismas reglas con y sin Qwen

La comparación aísla el aporte del modelo mediante el mismo flujo híbrido con un proveedor que siempre activa el respaldo. El modo `--seguridad` omite el control adicional de prioridad y cambiaría dos cosas a la vez. El evaluador puede ejecutar la comparación con Python local desde la raíz, sin descargar el modelo.

```sh
python -B -c "from unittest.mock import Mock; from src.pipeline import run,DATA; from src.hybrid.llm import ModelError; run(provider=Mock(side_effect=ModelError),output=DATA/'Output/sin-qwen.csv')"
python -B -m src.evaluation.metrics --predicciones Data/Output/sin-qwen.csv --informe Data/Output/sin-qwen.md
python -B -m src.evaluation.metrics --predicciones salida.csv --informe Data/Output/con-qwen.md
```

En las 120 filas, las 99 propuestas resueltas por reglas se mantuvieron. De 21 consultas, 20 tuvieron respuesta aceptada y una usó respaldo. Cambiaron siete especialidades y cuatro prioridades. Tres pasaron de revisión a Regular y una a Preferente. No se midió tiempo de trabajo.

En las 40 referencias, la cobertura de prioridad subió del 77,5 % al 80 %. DER-106 ganó un acierto de prioridad y mantuvo una especialidad incorrecta. DER-018 perdió un acierto de especialidad. Ambas versiones acertaron especialidad y prioridad a la vez en 31 de 40 casos.

## Interpretación y límites

- Si todas las consultas del modo predeterminado usan respaldo, el evaluador comprueba el servicio y el modelo con `docker compose exec ollama ollama list`.
- Entorno de referencia con Python 3.13.12, Ollama 0.15.6 y modelo `0edcdef34593`. En la [repetición CPU](../reports/reproduccion-cpu.md) variaron dos especialidades. En la [repetición GPU](../reports/reproduccion-gpu.md) cambió una prioridad sin etiqueta. Las 40 prioridades oficiales se mantuvieron.
- Se observaron las 40 etiquetas y los [18 casos de robustez](../reports/prioridad-robustez.md) durante el desarrollo. De los 80 textos sin etiqueta, 63 repiten un motivo etiquetado. Los [16 casos reservados](../reports/validacion-v2.md) se separaron antes de la última revisión de reglas. El [índice de informes](../reports/README.md) distingue la entrega de las versiones anteriores.
- Ollama local recibe solo el texto protegido. Docker desactiva la nube y no publica puertos. El filtro por patrones no garantiza anonimización de formatos desconocidos. La decisión final corresponde a una persona.
