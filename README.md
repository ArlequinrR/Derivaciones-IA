# Derivaciones IA

Propone especialidad, urgencia, evidencia y confianza para la gestora de derivaciones. Las alarmas y dudas requieren revisión médica. La decisión final es humana. [Desafío](PROBLEM.MD) con [120 registros ficticios](Data/Raw/LEEME.txt). Sin validación clínica.

## Resultados sobre las 40 referencias

| Método | F1 macro especialidad | F1 macro urgencia | Urgentes detectadas | Preferente → Regular |
|---|---:|---:|---:|---:|
| [Baseline](reports/baseline.md) | 97,37 % | 89,75 % | 8/8 | 1 |
| [Qwen en todas las filas con reglas](reports/qwen-directo.md) | 83,07 % | 74,24 % | 8/8 | 10 |
| [Híbrido anterior](reports/hibrido.md) | 94,24 % | 93,44 % | 8/8 | 3 |
| [Híbrido actual](reports/prioridad.md) | 94,24 % | 90,62 % | 8/8 | 0 |

**Criterio de decisión.** Primero medimos la sensibilidad de urgentes y los descensos de prioridad. Una revisión no cuenta como detección. Después comparamos falsas alarmas, carga de revisión y F1 macro. El motor amplía las variantes lingüísticas de las señales de la guía. El [control de prioridad](src/hybrid/priority.py) exige indicios de estabilidad o prevención para aceptar una propuesta Regular del modelo. Ante evolución incierta solicita revisión, incluso si la regla simple proponía Regular.

En las 40 referencias se mantienen 8/8 urgentes sin falsas alarmas y 11/14 preferentes. Las tres preferentes antes rebajadas pasan a revisión. El costo son cinco revisiones adicionales de casos regulares. Hay 8/40 revisiones y 32/32 aciertos de prioridad entre decisiones automáticas. En las 120 filas la revisión aumenta de 1 a 23. Se consultó Qwen 21 veces y se usó el respaldo una vez.

**Errores y límites.** En DER-036, el crecimiento se interpretó antes como compatible con prioridad regular. En DER-046, «sin síntomas» ocultó un hallazgo nuevo. En DER-096, el modelo omitió la duración del dolor. La nueva política conserva estos tres casos para revisión. Persisten dos errores de destino, DER-018 y DER-106. La [auditoría previa](reports/auditoria.md) documenta el diagnóstico original.

| Evaluación separada | Recall urgente anterior → actual | Preferente → Regular anterior → actual | Revisiones anterior → actual |
|---|---|---|---|
| [Robustez conocida, 18 casos](reports/prioridad-robustez.md) | 0/4 → 3/4 | 1 → 1 | 10 → 10 |
| [Validación reservada, 16 casos](reports/validacion-v2.md) | 2/5 → 2/5 | 1 → 0 | 5 → 7 |

Las reglas se diseñaron con conocimiento de los fallos de la primera batería. Por eso se reservaron [16 notas nuevas](tests/fixtures/validacion_v2.json) con referencias sintéticas independientes antes de evaluar ambas versiones con el mismo modelo y prompt. En esta segunda batería tres urgentes pasaron a revisión y una duda se marcó como urgente. No hay evidencia de mejora general del recall. No se ajustaron reglas tras observar esas predicciones.

## Reproducir con Docker Compose

Desde la raíz del repositorio, con Docker en modo Linux y Compose v2 reciente. La configuración predeterminada usa CPU. Solo la descarga inicial de imágenes y pesos requiere Internet. No se necesitan claves, Python local ni bibliotecas adicionales.

```sh
docker compose up -d --wait ollama
docker compose exec -T ollama ollama pull qwen3:4b-instruct-2507-q4_K_M
docker compose run --rm --build app
```

El archivo para el evaluador es **`Data/Output/hibrido/salida.csv`**. El resumen separa las decisiones por reglas, las respuestas aceptadas de Qwen y los respaldos. Si ninguna respuesta de Qwen fue aceptada, revisar que `docker compose exec ollama ollama list` muestre el modelo.

Para acelerar con NVIDIA compatible y Compose 2.30 o posterior, sustituir `docker compose` por `docker compose -f compose.yaml -f compose.gpu.yaml` en los tres comandos. El archivo adicional solo activa la GPU.

### Verificar y evaluar

```sh
docker compose run --rm --no-deps app python -m unittest discover -s tests
docker compose run --rm --no-deps app python -m tests.test_acceptance
docker compose run --rm --no-deps app python -m src.evaluation.metrics --hibrido
docker compose run --rm --no-deps app python -m src.evaluation.robustness --hibrido
docker compose run --rm --no-deps app python -m src.evaluation.validation
docker compose down
```

La primera orden ejecuta pruebas sin red. La segunda valida el CSV generado. La tercera crea `evaluacion.md` sobre 40 referencias. La cuarta vuelve a consultar a Ollama para generar `robustez.md` sobre 18 casos separados. La quinta evalúa los 16 casos reservados y escribe validacion.md. Los informes quedan junto al CSV. El volumen de modelos se conserva al detener los servicios.

## Diseño del híbrido

- **Consulta selectiva.** El motor de seguridad conserva las alarmas y las revisiones obligatorias. Las prioridades del baseline pasan por el control de prioridad antes de aceptarse. Estas filas llevan «Reglas.» en la explicación. Solo se consulta Qwen cuando el baseline se abstiene y el motor permite continuar. Esto reduce el tiempo de CPU y evita que el modelo rebaje prioridades ya detectadas. También conserva posibles errores del baseline.
- **Privacidad.** La aplicación anonimiza antes de enviar solo el texto a Ollama. El contenedor de inferencia no monta los datos, no publica puertos y desactiva las funciones de nube. Los datos ficticios se montan en modo lectura. Los pesos se guardan fuera de Git.
- **Portabilidad.** Python 3.13.12 y Ollama 0.15.6. Qwen3 4B Instruct 2507 Q4_K_M de 2,5 GB, ID observado `0edcdef34593`. Temperatura 0 y semilla 42 reducen variabilidad. La cuantización y el hardware pueden afectar resultados. Costo de API por derivación de US$0, sin incluir infraestructura ni electricidad.
- **Generalización.** El [prompt](config/prompt.txt) usa la guía ficticia sin ejemplos de evaluación, etiquetas, ajuste de pesos ni excepciones por ID. La confianza es cualitativa. Una confianza baja requiere revisión.
- **Seguridad.** Las reglas prevalecen sobre Qwen. Una urgencia propuesta solo por el modelo pasa a revisión. Si falla la conexión o el JSON no respeta las categorías y la cita literal de hasta 30 palabras, se aplica el baseline con reglas y se marca «Respaldo.» en la explicación. Una cita literal evita invenciones, pero no garantiza pertinencia.
- **Alcance.** Se usa el CSV del concurso sin servidor adicional. Qwen y el baseline comparten el mismo preprocesamiento. Solo la evaluación consulta etiquetas.

## Cómo interpretar la comparación

La primera ejecución (`e4c92ba`) restringía las categorías en el esquema JSON, pero solo mencionaba «Otra» en la instrucción de especialidad. Asignó esa categoría a 83 de 120 casos. Obtuvo F1 macro de 0,3627 en especialidad y 0,8704 en urgencia, con 15 respaldos. Se hizo una revisión general del prompt para definir los seis destinos y explicar cuándo abstenerse. El resultado final es una evaluación de desarrollo, porque se observaron métricas previas de los mismos casos. En esa comparación inicial se mantuvieron fijos el baseline y los 18 casos.

## Motor de seguridad

```sh
python main.py --seguridad
python -m src.evaluation.safety
```

El primer comando escribe `Data/Output/seguridad.csv`. El segundo compara ambas versiones en el [informe de seguridad](reports/seguridad.md), con secciones independientes para las 40 referencias y las 18 pruebas dirigidas. Ambos conservan la salida original del baseline.

Tras ocultar identificadores, el [motor](src/hybrid/safety.py) busca las [siete familias de la guía](config/safety.json). El primer patrón de cada familia indica el síntoma principal. Los demás son requisitos asociados. Se exige que coincidan en una oración para reducir asociaciones entre episodios distintos. Esto puede enviar a revisión señales descritas en varias frases. Las negaciones tienen alcance limitado.

| Evidencia | Decisión y motivo |
|---|---|
| Alarma completa | Urgente con indicación de revisión médica prioritaria. La propuesta del clasificador no puede rebajarla. |
| Señal parcial, incierta, contradictoria o texto vacío | Revisión humana para que la gestora no acepte una prioridad sin fundamento. Una alarma independiente completa conserva prioridad. |
| Sin alerta | Conservar la propuesta, salvo urgencias del baseline sin confirmar. Estas pasan a revisión para evitar descartar el riesgo. |

La decisión final corresponde a una persona. La salida indica la revisión y no gestiona una cola clínica. En esta variante de referencia, la especialidad sigue a cargo del baseline.

Se fijaron las reglas a partir de la guía, sin agregar excepciones por caso después de evaluar. En las 40 referencias se mantuvieron las prioridades. En robustez se solicitaron las seis revisiones esperadas, pero también las doce de prioridad definida. La capa evita decidir ante conflictos a costa de más trabajo manual. El híbrido añade interpretación contextual bajo estas mismas restricciones.

## Ejecución del baseline

Desde la raíz con Python 3.10 o posterior, sin dependencias externas. Probado con Python 3.13.

```sh
python -m unittest discover -s tests
python main.py
python -m src.evaluation.metrics
```

El segundo comando reemplaza `Data/Output/salida.csv` al completar el lote. Procesa cada texto en memoria para evitar copias intermedias. No usa servicios externos ni genera costos de API.

El ocultamiento por patrones aprovecha los formatos conocidos del desafío. Se aplica antes de normalizar porque las mayúsculas ayudan a identificar nombres. Las pruebas verifican 5 teléfonos, 3 correos, 2 RUT y 2 nombres en 10 filas. Los nombres sin introductor o con otra capitalización pueden escapar al filtro. No usar con datos reales.

El [vocabulario](config/keywords.json) permite auditar la referencia sin entrenar con las 40 etiquetas. Gana la mayor urgencia detectada. Solo se reconocen negaciones inmediatas. Si falta prioridad o la especialidad no es única, se pide revisión. La confianza es heurística, media al proponer y baja al derivar a revisión.

## Evaluación formal del baseline

El tercer comando genera `Data/Output/evaluacion.md`. El [informe inicial con ambas matrices](reports/baseline.md) conserva la huella del CSV para comparar versiones. El evaluador independiente y el cálculo en Python coincidieron.

| Tarea | F1 macro | Aciertos |
|---|---:|---:|
| Especialidad | 0,9737 | 39/40 |
| Urgencia | 0,8975 | 32/40 |

El F1 macro pondera por igual cada clase, incluidas las poco frecuentes. Cada abstención reduce la sensibilidad de la clase real. La cobertura de prioridad es 33/40 y hubo 32 aciertos entre esas 33 decisiones.

Se mantuvieron fijos el vocabulario, el clasificador y las predicciones durante la evaluación. Las 40 referencias tienen motivos textualmente distintos tras excluir frases administrativas y datos de contacto. De los 80 casos restantes, 63 repiten uno de esos motivos. Las etiquetas ya habían sido inspeccionadas. Estos resultados describen el ejercicio sintético. Para medir generalización, reservar casos nuevos por familia de motivos y mantener sus paráfrasis en un mismo grupo.

De 120 casos, 21 requieren revisión (17,5 %). En las 40 referencias, la especialidad coincide en 39 y la urgencia en 32. Hay 7 revisiones y una prioridad incorrecta. Se detectaron los 8 urgentes. No se observaron filtraciones de los identificadores de prueba.

| Caso | Limitación observada |
|---|---|
| DER-046 | «Sin síntomas» activó Regular y la regla omitió que el soplo era nuevo. La referencia es Preferente. |
| DER-106 | El certificado de aptitud no da especialidad explícita. La regla propuso Otra y revisión frente a Cardiología Regular. |
| DER-014 | Reconoció verrugas, pero faltó una expresión de prioridad. Solicitó revisión frente a Regular. |
| DER-018, DER-074, DER-114 | La especialidad se identificó, pero faltó una palabra clave de prioridad en consultas regulares. |
| DER-036 | «Tragar» y la derivación a endocrinología activaron dos destinos. La revisión sustituyó una propuesta Preferente. |
| DER-096 | La duración de cinco semanas quedó fuera de las reglas de prioridad. Se pidió revisión frente a Preferente. |

## Robustez complementaria del baseline

Ejecutar `python -m src.evaluation.robustness` para regenerar el [informe separado](reports/robustez.md). Los [18 casos sintéticos](tests/fixtures/robustez.json) se fijaron antes de la ejecución mediante SHA-256. El evaluador conocía resultados anteriores. Esta prueba dirigida explora fallos y no estima su frecuencia real. No se usó para modificar las reglas.

Tres ejemplos por grupo permiten localizar debilidades. En los 12 casos con prioridad definida hubo 11 abstenciones y una falsa alarma por negación distante (R07). Los cuatro urgentes pasaron a revisión. En los seis casos de incertidumbre se pidió revisión cinco veces. En R12 la regla tomó «desmayo» como confirmado pese a la contradicción. Los aciertos en R10 y R11 tampoco prueban comprensión de la contradicción, pues el baseline declaró que faltaban indicios.

Las 16 revisiones sobre 18 muestran el costo operativo de la abstención. Los resultados anteriores del híbrido se conservan en [robustez inicial](reports/hibrido-robustez.md).
