<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/cabecera-oscura.png">
  <img src="docs/cabecera-clara.png" width="100%" alt="🩺 Derivaciones IA · Python · Docker · Ollama · Qwen local">
</picture>

Derivaciones IA lee las derivaciones escritas en texto libre por médicos de atención primaria y propone **a qué especialista enviar cada caso, con qué urgencia y por qué**.

Ayuda a la gestora a identificar qué casos revisar primero, protege los datos personales y solicita revisión humana ante la incertidumbre. La decisión final siempre la toma una persona.

*Proyecto desarrollado con datos ficticios, sin validación clínica.*

[CSV de entrega](salida.csv) · [Diagramas](docs/diagramas.md) · [Guía de uso y evaluación](docs/uso.md) · [Enunciado](PROBLEM.MD)

## El problema

Una red de salud ficticia recibe cientos de derivaciones al día en texto libre. Mientras la gestora lee cada solicitud, una urgencia puede quedar detrás de un control rutinario. Además, el texto puede incluir teléfonos, correos y RUT que la red debe proteger.

## 🛡️ Enfoque de seguridad y privacidad

El sistema prioriza la seguridad del paciente. Si detecta una posible alerta y no puede confirmarla, deriva el caso a revisión humana. La gestora conserva la decisión final.

Antes de clasificar, el [filtro de privacidad](src/preprocessing/anonymizer.py) oculta teléfonos, correos y RUT reconocidos. También oculta algunos nombres tras indicaciones como «Paciente» o «Nombre». Puede omitir nombres sin etiqueta o formatos desconocidos. Qwen recibe solo el texto filtrado y funciona en el equipo local.

## 📊 Resultados y cumplimiento

**El sistema detectó las 8 urgencias conocidas.** La regla simple también las detectó, pero clasificó una preferente como regular. El control de prioridad envió ese caso a revisión.

La métrica principal es la sensibilidad de urgencias (*recall*) porque el error más grave es dejar pasar una urgencia como regular. El F1 macro da igual peso a cada categoría. La evaluación cuenta una revisión pendiente como una prioridad sin acertar.

| Método | Urgencias detectadas | Preferentes como regulares | Revisiones | F1 urgencia | F1 especialidad |
|---|---:|---:|---:|---:|---:|
| [Palabras clave](reports/baseline.md) | 8/8 | 1 | 7/40 | 89,75 % | 97,37 % |
| [Reglas sin Qwen](reports/sin-qwen.md) | 8/8 | 0 | 9/40 | 89,33 % | 97,37 % |
| [Mismas reglas con Qwen](reports/prioridad.md) | 8/8 | 0 | 8/40 | 90,62 % | 94,24 % |

**Aporte de Qwen.** En el [lote completo](docs/uso.md#comparar-las-mismas-reglas-con-y-sin-qwen), el modelo redujo de 27 a 23 los casos marcados para revisión. Solo uno de esos cuatro tenía referencia. En las 40 referencias ganó un acierto de prioridad y perdió uno de especialidad. Con y sin Qwen, el sistema acertó ambos campos en 31 casos.

**Límite principal.** El desarrollo utilizó las 40 referencias. En [16 casos sintéticos reservados](reports/validacion-v2.md), el sistema detectó directamente **2 de 5 urgencias** y envió las otras 3 a revisión.

### Criterios de aceptación

| Criterio del desafío | Evidencia |
|---|---|
| CA1 · Seguridad | El sistema detectó 8/8 urgencias y evitó clasificar como regular cualquier caso urgente o preferente etiquetado. |
| CA2 · Privacidad | La prueba verificó que el sistema ocultó los datos personales de los 10 casos previstos antes de consultar al modelo y en la salida. |
| CA3 · Explicaciones | Cada una de las 120 explicaciones contiene evidencia del texto y respeta el máximo de 30 palabras. |
| CA4 · Respaldo | Ante 21 fallos simulados, el sistema devolvió la propuesta por reglas y la marcó como respaldo en los 21 casos. |
| CA5 · Documentación | La comparación incluye la regla simple, el sistema híbrido y [tres errores explicados](#errores-y-aprendizajes). |

## Vista de la gestora

La gestora puede abrir [salida.gestora.html](salida.gestora.html) desde el proyecto descargado, sin conexión. La vista muestra primero las urgencias y los casos por revisar. Permite buscar por ID y filtrar por especialidad o prioridad.

![Vista de la gestora con 24 propuestas urgentes, 23 casos por revisar, 34 preferentes y 39 regulares.](docs/vista-gestora.png)

La vista muestra 24 propuestas urgentes. La evaluación confirma 8 y deja 16 sin verificar por falta de etiquetas.

## ¿Cómo funciona?

![Tras proteger los datos, el sistema aplica reglas, consulta a Qwen ante dudas sin alerta o solicita revisión humana ante alertas inciertas. La gestora decide por orden de prioridad.](docs/flujo-derivaciones.png)

### Ejemplo de una duda sin alerta

El [caso sintético V01](tests/fixtures/validacion_v2.json) ilustra cómo el contexto cambia la interpretación de una palabra.

> En las últimas semanas el lunar del hombro se ha oscurecido y su contorno dejó de ser redondo. No hay dolor.

La combinación de «hombro» y «lunar» dejó la especialidad en duda y el sistema sin Qwen pidió revisión. Qwen citó el cambio de color y forma del lunar y propuso **Preferente**, la prioridad esperada.

## Decisiones técnicas

Con solo 40 ejemplos etiquetados, el proyecto partió de una regla simple de palabras clave. El desarrollo contó con apoyo de Codex para implementar el flujo, preparar pruebas y revisar los resultados. La [comparación de métodos](reports/README.md) permitió evaluar cada decisión.

| Decisión | Motivo |
|---|---|
| Reglas de seguridad | El sistema protege las alertas incluso si el modelo falla o propone una prioridad menor. |
| IA intercambiable | El sistema usa Qwen local por privacidad y costo. El equipo puede [configurar otro modelo compatible con Ollama](docs/uso.md#cambiar-de-modelo-o-proveedor) sin cambiar las reglas de seguridad. |
| Docker Compose | El evaluador puede ejecutar el mismo entorno en CPU, sin instalar Python ni Ollama por separado. |

Para integrar un servicio externo, incluso de pago, el equipo debe desarrollar un adaptador y revisar los requisitos de privacidad. Antes de adoptarlo, conviene comparar precisión, costo y tiempo de respuesta con el volumen previsto de derivaciones.

## Errores y aprendizajes

| Caso | Qué ocurrió | Mejora propuesta |
|---|---|---|
| DER-018 | Qwen propuso Dermatología aunque la solicitud pedía inmunología. | Respetar el destino explícito y usar Otra si queda fuera del catálogo. |
| DER-106 | Qwen eligió Salud mental con confianza alta para un certificado sin destino explícito. La referencia era Cardiología. | Pedir confirmación si el texto no justifica la especialidad. |
| DER-119 | La regla de duración pidió revisión pese a la mejoría descrita. La referencia era Regular. | Evaluar la duración junto con la evolución del cuadro. |

La [prueba de explicabilidad](tests/test_acceptance.py) comprueba cada cita o fragmento literal y detecta omisiones de negaciones simples. La pertinencia del motivo requiere revisión humana.

## Pruebas sin Docker

Desde la raíz del proyecto, el evaluador puede verificar el CSV entregado con Python 3.10 o posterior, sin instalar dependencias ni descargar Qwen.

```sh
python -m tests.test_acceptance --entrega
python -m unittest discover -s tests
```

La [guía de evaluación](docs/uso.md#verificar-la-entrega-sin-docker) explica cómo recalcular las métricas. Estas pruebas no generan predicciones nuevas.

## Ejecución local

Para generar nuevas predicciones con Qwen, el proyecto utiliza Docker Compose con contenedores Linux. La primera ejecución descarga el modelo de 2,5 GB. El costo de API es **US$0 por derivación**, sin incluir equipo ni electricidad.

El evaluador ejecuta estos tres comandos desde la raíz del proyecto.

```sh
docker compose up -d --wait ollama
docker compose exec -T ollama ollama pull qwen3:4b-instruct-2507-q4_K_M
docker compose run --rm --build app
```

El sistema genera `salida.gestora.html` y `salida.csv` en `Data/Output/hibrido/`. También admite [otros lotes sin etiquetas](docs/uso.md#procesar-otros-lotes).
