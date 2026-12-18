# Derivaciones IA

Ayuda a la gestora a **identificar qué derivaciones revisar primero y a qué especialidad enviarlas**. Antes de clasificar, el sistema oculta los datos personales que reconoce. La decisión final es humana. Proyecto con [datos ficticios](Data/Raw/LEEME.txt), sin validación clínica.

[CSV de entrega](salida.csv) · [Diagramas](docs/diagramas.md) · [Guía de uso y evaluación](docs/uso.md) · [Enunciado](PROBLEM.MD)

## Resultados del concurso

**El híbrido detectó las 8 urgencias conocidas y dejó 23 de 120 derivaciones para revisión.** Solo 40 tienen etiquetas de referencia, que consulté durante el desarrollo. En [16 casos sintéticos reservados](reports/validacion-v2.md) detectó directamente 2 de 5 urgencias y envió las otras 3 a revisión.

| Método · 40 referencias | Urgentes detectadas | Preferentes → Regulares | Revisiones | F1 urgencia | F1 especialidad |
|---|---:|---:|---:|---:|---:|
| [Palabras clave](reports/baseline.md) | 8/8 | 1 | 7/40 | 89,75 % | 97,37 % |
| [Reglas de seguridad y prioridad sin Qwen](reports/sin-qwen.md) | 8/8 | 0 | 9/40 | 89,33 % | 97,37 % |
| [Mismas reglas con Qwen](reports/prioridad.md) | 8/8 | 0 | 8/40 | 90,62 % | 94,24 % |

El F1 macro da igual peso a cada clase. Una revisión cuenta como una prioridad sin acertar. En DER-046, las reglas enviaron a revisión una preferente que las palabras clave habían marcado como regular.

## Por qué elegí este enfoque

Con 40 referencias elegí empezar con palabras clave en vez de entrenar un clasificador. Dejé las alertas en manos de reglas que se pueden auditar. Para las dudas probé Qwen local porque una misma solicitud puede escribirse de muchas maneras y el texto queda en el equipo.

**¿Qué aportó Qwen?** En el [lote completo](docs/uso.md#comparar-las-mismas-reglas-con-y-sin-qwen) redujo de 27 a 23 los casos marcados para revisión. Solo una de esas cuatro prioridades tenía referencia y fue correcta. Ambas versiones acertaron especialidad y prioridad juntas en 31 de 40 casos. Para justificar su uso diario mediría errores y tiempo de revisión en lotes nuevos.

## Cómo usar la propuesta

![Del texto de la derivación a la revisión de alertas, dudas y consultas de control](docs/general.svg)

Abre [salida.gestora.html](salida.gestora.html) en el navegador desde el proyecto descargado. La vista funciona sin conexión. Muestra primero **Urgente**, luego **Revisión humana**, **Preferente** y **Regular**. Busca por ID o filtra por especialidad. Si ocultas alertas, verás un aviso. El CSV de evaluación mantiene su orden original.

## Ejecución rápida

Desde la raíz del proyecto con Docker Compose en modo Linux. Funciona en CPU, sin claves de API. La primera vez se descargan las imágenes y el modelo de 2,5 GB.

```sh
docker compose up -d --wait ollama
docker compose exec -T ollama ollama pull qwen3:4b-instruct-2507-q4_K_M
docker compose run --rm --build app
```

El ejemplo genera `salida.csv` y `salida.gestora.html` en `Data/Output/hibrido/`. Para otro lote, guarda un CSV UTF-8 con `derivacion_id` único y `texto` en `Data/Entrada/`. Puedes procesarlo sin etiquetas.

```sh
docker compose run --rm app python main.py --entrada Data/Entrada/lote.csv --salida Data/Output/lote.csv
```

El [flujo](src/hybrid/decision.py) consulta a Qwen solo cuando las reglas permiten continuar y falta una clasificación. Si la IA falla, marca «Respaldo.» y conserva las reglas de seguridad. Costo local de API de US$0 por derivación, sin incluir equipo ni electricidad.

## Tres errores y qué probaría

| Caso | Qué ocurrió | Qué probaría en datos nuevos |
|---|---|---|
| DER-018 | Qwen cambió Otra por Dermatología pese a que se pedía inmunología, fuera del catálogo. | Dar prioridad al destino explícito y usar Otra si queda fuera del catálogo. |
| DER-106 | Qwen acertó la prioridad, pero asignó Salud mental con confianza alta a un certificado sin destino explícito. La referencia era Cardiología. | Reducir la confianza y pedir confirmación cuando falte evidencia del destino. |
| DER-119 | La regla de duración activó revisión pese a la mejoría descrita. La referencia era Regular. | Evaluar duración y evolución juntas, manteniendo las alertas de seguridad. |

La confianza es cualitativa. El filtro de privacidad cubre los formatos del desafío y puede omitir otros. Usa solo datos ficticios. Consulta [cómo evaluar nuevos lotes, cambiar de modelo y reproducir las métricas](docs/uso.md).
