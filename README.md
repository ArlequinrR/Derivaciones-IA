# Derivaciones IA

Ayuda a la gestora a **identificar qué derivaciones revisar primero y a qué especialidad enviarlas**. Antes de clasificar, el sistema oculta los datos personales que reconoce. La decisión final es humana. Proyecto con [datos ficticios](Data/Raw/LEEME.txt), sin validación clínica.

[CSV de entrega](salida.csv) · [Diagramas](docs/diagramas.md) · [Guía de uso y evaluación](docs/uso.md) · [Enunciado](PROBLEM.MD)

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

## Resultados del concurso

Las 120 derivaciones son el lote de prueba. Solo 40 tienen etiquetas de referencia. El componente admite otros lotes sin exigir esas cantidades.

| Método · 40 referencias | Urgentes detectadas | Preferentes → Regulares | Revisiones | F1 urgencia | F1 especialidad |
|---|---:|---:|---:|---:|---:|
| [Palabras clave](reports/baseline.md) | 8/8 | 1 | 7/40 | 89,75 % | 97,37 % |
| [Híbrido entregado](reports/prioridad.md) | 8/8 | 0 | 8/40 | 90,62 % | 94,24 % |

Priorizamos detectar urgencias y evitar rebajas. Una revisión no cuenta como detección. El F1 macro da igual peso a cada clase evaluada. En los [16 casos reservados](reports/validacion-v2.md), solo 2 de 5 urgencias se detectaron directamente y 3 pasaron a revisión. Los resultados no demuestran seguridad clínica.

**Tres límites observados.** En DER-018 se propuso Dermatología aunque el destino explícito era inmunología, que corresponde a Otra. En DER-106 se eligió Salud mental con confianza alta para un certificado sin especialidad explícita. En DER-119 la duración activó revisión pese a la mejoría descrita.

La confianza es cualitativa. El filtro de privacidad cubre los formatos del desafío y puede omitir otros. Usa solo datos ficticios. Consulta [cómo evaluar nuevos lotes, cambiar de modelo y reproducir las métricas](docs/uso.md).
