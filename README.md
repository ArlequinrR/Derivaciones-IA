# Derivaciones IA

Ayuda a la gestora a **identificar qué derivaciones revisar primero y a qué especialidad enviarlas**. Antes de clasificar, el sistema oculta los datos personales que reconoce. La decisión final es humana. Proyecto con [datos ficticios](Data/Raw/LEEME.txt), sin validación clínica.

[CSV de entrega](salida.csv) · [Diagramas](docs/diagramas.md) · [Guía de uso y evaluación](docs/uso.md) · [Enunciado](PROBLEM.MD)

## El problema

Una red de salud ficticia recibe cientos de derivaciones al día en texto libre. Mientras la gestora lee cada solicitud, una urgencia puede quedar detrás de un control rutinario. Además, el texto puede incluir teléfonos, correos y RUT que la red debe proteger.

## ¿Cómo funciona?

```mermaid
flowchart TD
    A["📄 Derivaciones en CSV"] --> B["🔒 Oculta los datos personales detectados"]
    B --> C["🛡️ Aplica las reglas de seguridad y clasificación"]
    C -->|Caso resuelto o urgencia detectada| D["Propuesta por reglas"]
    C -->|Alerta sin confirmar| E["Revisión humana"]
    C -->|Duda sin alerta| F["Consulta a Qwen local"]
    F --> G["Valida la respuesta o usa el respaldo"]
    D --> H["📋 Vista por prioridad y CSV de evaluación"]
    E --> H
    G --> H
    H --> I["La gestora revisa y decide"]
```

La gestora puede abrir [salida.gestora.html](salida.gestora.html) desde el proyecto descargado, sin conexión. La vista muestra primero las urgencias, luego los casos que requieren revisión humana, los preferentes y los regulares. Cada propuesta incluye especialidad, prioridad, motivo y confianza.

## ¿Cómo se construyó?

Con solo 40 ejemplos etiquetados, el proyecto partió de una regla simple de palabras clave. Esa primera versión sirve como referencia para medir qué aporta cada mejora.

| Decisión | Motivo |
|---|---|
| Reglas de seguridad | El sistema protege las alertas incluso si el modelo falla o propone una prioridad menor. |
| Qwen local e intercambiable | El modelo interpreta texto ambiguo sin enviarlo a un servicio externo. El equipo puede [sustituirlo](docs/uso.md#cambiar-de-modelo-o-proveedor) y comparar resultados. |
| Docker Compose | El evaluador puede ejecutar el mismo entorno en CPU, sin instalar Python ni Ollama por separado. |

Si Qwen falla, el sistema conserva la clasificación por reglas y marca «Respaldo» en la explicación.

## Ejecución local

El proyecto requiere Docker Compose con contenedores Linux. La primera ejecución descarga el modelo de 2,5 GB. El costo de API es **US$0 por derivación**, sin incluir equipo ni electricidad.

El evaluador ejecuta estos tres comandos desde la raíz del proyecto.

```sh
docker compose up -d --wait ollama
docker compose exec -T ollama ollama pull qwen3:4b-instruct-2507-q4_K_M
docker compose run --rm --build app
```

El sistema genera `salida.gestora.html` y `salida.csv` en `Data/Output/hibrido/`. También admite [otros lotes sin etiquetas](docs/uso.md#procesar-otros-lotes).

## Resultados y limitaciones

**El sistema detectó las 8 urgencias conocidas.** La [evaluación](docs/uso.md#reproducir-el-concurso) usa las 40 referencias disponibles, consultadas durante el desarrollo. Mide el *recall* de urgencias para saber cuántas detecta y el F1 macro para dar igual peso a cada categoría. Una revisión pendiente cuenta como una prioridad sin acertar.

| Método | Urgencias detectadas | Preferentes como regulares | Revisiones | F1 urgencia | F1 especialidad |
|---|---:|---:|---:|---:|---:|
| [Palabras clave](reports/baseline.md) | 8/8 | 1 | 7/40 | 89,75 % | 97,37 % |
| [Reglas sin Qwen](reports/sin-qwen.md) | 8/8 | 0 | 9/40 | 89,33 % | 97,37 % |
| [Mismas reglas con Qwen](reports/prioridad.md) | 8/8 | 0 | 8/40 | 90,62 % | 94,24 % |

En [16 casos sintéticos reservados](reports/validacion-v2.md), el sistema detectó directamente **2 de 5 urgencias** y envió las otras 3 a revisión. El filtro de privacidad puede omitir formatos desconocidos. El proyecto se limita a datos ficticios.

## ¿Qué aporta la IA?

El [caso sintético V01](tests/fixtures/validacion_v2.json) ilustra cómo el contexto cambia la interpretación de una palabra.

> En las últimas semanas el lunar del hombro se ha oscurecido y su contorno dejó de ser redondo. No hay dolor.

La combinación de «hombro» y «lunar» dejó la especialidad en duda y el sistema sin Qwen pidió revisión. Qwen citó el cambio de color y forma del lunar y propuso **Preferente**, la prioridad esperada.

En el [lote de 120 derivaciones](docs/uso.md#comparar-las-mismas-reglas-con-y-sin-qwen), Qwen redujo las revisiones de 27 a 23. Solo una de esas cuatro prioridades tenía referencia. Con y sin Qwen, el sistema acertó especialidad y prioridad a la vez en **31 de 40 casos**. El beneficio en otros lotes sigue por comprobarse.

## Errores y aprendizajes

| Caso | Qué ocurrió | Mejora propuesta |
|---|---|---|
| DER-018 | Qwen propuso Dermatología aunque la solicitud pedía inmunología. | Respetar el destino explícito y usar Otra si queda fuera del catálogo. |
| DER-106 | Qwen eligió Salud mental con confianza alta para un certificado sin destino explícito. La referencia era Cardiología. | Pedir confirmación si el texto no justifica la especialidad. |
| DER-119 | La regla de duración pidió revisión pese a la mejoría descrita. La referencia era Regular. | Evaluar la duración junto con la evolución del cuadro. |

Una propuesta puede cumplir el formato y aun así equivocarse. Por eso la gestora conserva la decisión final.
