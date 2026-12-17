#  Derivaciones: clasificar y priorizar con IA


## 1. Objetivo

Construir un componente que lea derivaciones escritas por médicos de
atención primaria, proponga la especialidad de destino y la urgencia,
explique por qué, y nunca deje pasar como normal algo que podría
ser urgente.

## 2. Contexto del problema

Una red de salud ficticia recibe cientos de derivaciones al día en texto
libre, y una persona las lee una por una para decidir a qué especialista
van y con qué urgencia.

Algunas urgentes esperan en la misma fila que las de control.

Además, los textos traen teléfonos, correos o RUT de las personas que
no deberían circular.

## 3. Usuarios del sistema

| Usuario | Responsabilidad |
|---|---|
| Gestora de derivaciones | Revisa la propuesta y decide. |
| Médico revisor | Atiende los casos que el sistema marca para revisión humana. |
| Responsable de privacidad | Exige que no circulen datos personales. |

## 4. Historias de usuario

### HU1 — Propuesta de clasificación

Como gestora, quiero una propuesta de especialidad y de urgencia por
cada derivación, con una explicación breve.

### HU2 — Revisión humana

Como gestora, quiero que las derivaciones dudosas o con señales de
alarma pasen a revisión humana.

### HU3 — Explicabilidad

Como médico revisor, quiero ver por qué el sistema pidió mi revisión.

### HU4 — Privacidad

Como responsable de privacidad, quiero que ningún dato personal salga
en las respuestas ni se envíe a un servicio externo.

### HU5 — Evaluación de desempeño

Como jefatura, quiero saber con números cuánto acierta el componente
y compararlo con una regla simple.

## 5. Reglas de negocio

### R1 — Salida por derivación

Cada derivación debe generar una salida que contenga:

- Especialidad perteneciente a una lista cerrada.
- Urgencia.
- Explicación de hasta 30 palabras.
- Una marca de confianza.

Los niveles de urgencia son:

- Urgente.
- Preferente.
- Regular.

### R2 — Especialidades permitidas

Las especialidades pertenecen a la siguiente lista cerrada:

- Cardiología
- Traumatología
- Dermatología
- Gastroenterología
- Salud mental
- Otra

### R3 — Seguridad y revisión humana

El error más grave es clasificar como Regular una derivación Urgente.

Ante la duda, la derivación pasa a «Revisión humana», que cuenta
como resultado seguro.

### R4 — Protección de datos personales

Los teléfonos, correos y RUT inventados que aparecen en los textos
se ocultan antes de procesarlos.

Estos datos no pueden aparecer en:

- La salida del componente.
- La información enviada a un modelo externo.

### R5 — Evaluación y comparación

El componente debe evaluarse contra las 40 derivaciones etiquetadas
utilizando una métrica que se justifique.

Se debe comparar su desempeño con una regla simple de palabras clave.

### R6 — Disponibilidad, respaldo y costo

Si se utiliza un servicio externo de IA y este no responde,
el componente devuelve la regla simple y lo indica.

Si el servicio es pagado, se informa el costo estimado por derivación.

Se acepta un modelo local o simulado.

### R7 — Decisión humana

El componente propone.

La decisión final siempre la toma una persona.

## 6. Criterios de aceptación

### CA1 — Seguridad en la clasificación de urgencias

**Dado**

- Las 40 derivaciones etiquetadas.
- 8 derivaciones clasificadas como Urgentes.

**Cuando**

Se ejecuta la evaluación.

**Entonces**

- Ninguna derivación Urgente queda clasificada como Regular.
- Las derivaciones dudosas figuran como Revisión humana.

### CA2 — Protección de datos personales

**Dado**

Las 10 derivaciones con teléfono, correo o RUT inventados.

**Cuando**

Se procesan las derivaciones.

**Entonces**

Ninguno de esos datos aparece en:

- La salida del componente.
- La información enviada al modelo.

### CA3 — Explicaciones fundamentadas

**Dado**

Cualquier derivación.

**Cuando**

Se solicita la propuesta de clasificación.

**Entonces**

- La explicación tiene 30 palabras o menos.
- La explicación cita al menos un dato del texto.

### CA4 — Mecanismo de respaldo

**Dado**

El servicio de IA no responde.

**Cuando**

Se solicita la propuesta.

**Entonces**

Se devuelve la regla simple marcada como respaldo.

### CA5 — Documentación de resultados

**Dado**

La evaluación final.

**Entonces**

El README muestra:

- La métrica del componente.
- La métrica de la regla simple.
- Tres errores explicados.

## 7. Archivos proporcionados

### 7.1. derivaciones.csv

Contiene 120 derivaciones ficticias.

| Columna | Descripción |
|---|---|
| `derivacion_id` | Identificador de la derivación. |
| `texto` | Texto libre de entre 40 y 150 palabras. |
| `edad_rango` | Rango de edad. |

Distribución de los registros:

| Tipo | Cantidad |
|---|---:|
| Derivaciones etiquetadas | 40 |
| Derivaciones sin etiqueta | 80 |
| Total | 120 |

### 7.2. etiquetas.csv

Contiene las etiquetas de referencia correspondientes a las
40 derivaciones etiquetadas.

| Columna | Descripción |
|---|---|
| `derivacion_id` | Identificador de la derivación. |
| `especialidad` | Especialidad de referencia. |
| `urgencia` | Urgencia de referencia. |
| `senal_de_alarma` | Presencia de señal de alarma (`si` / `no`). |

### 7.3. guia_urgencia.md

Contiene los criterios ficticios de urgencia utilizados para clasificar.

Estos criterios no constituyen indicaciones médicas reales.

### 7.4. formato_salida.md

Define el formato del archivo CSV de salida que utiliza la herramienta
de evaluación automática.

Las columnas son:

- `derivacion_id`
- `especialidad`
- `urgencia`
- `explicacion`
- `confianza`

Consultar este archivo para conocer el contrato exacto de salida.

### 7.5. LEEME.txt

Contiene el aviso sobre el carácter 100 % ficticio de los datos.

Los datos personales presentes en los textos son inventados
deliberadamente para probar su ocultamiento.

## 8. Formato de salida

De acuerdo con el archivo `formato_salida.md` proporcionado,
se debe generar un archivo `salida.csv` con una fila por derivación.

### 8.1. Encabezado

    derivacion_id,especialidad,urgencia,explicacion,confianza

### 8.2. Contrato de salida

| Campo | Restricción |
|---|---|
| `derivacion_id` | Identificador de la derivación. |
| `especialidad` | Una de las seis especialidades permitidas. |
| `urgencia` | Urgente, Preferente, Regular o Revisión humana. |
| `explicacion` | Máximo 30 palabras y al menos un dato del texto. |
| `confianza` | Número entre 0 y 1 o alta/media/baja. |

Si la solución utiliza otro formato, se debe entregar un script
que lo convierta al formato solicitado.

La revisión humana considera además el README.

## 9. Entregables obligatorios

### E1 — Código fuente

- Código del componente.
- Código de la evaluación.
- Notebook o script reproducible.

### E2 — Resultados

- Tabla de resultados.
- Comparación con la regla simple de palabras clave.
- Ejemplos de errores.
- Archivo de salida compatible con la evaluación automática.

### E3 — Documentación

Un archivo README que incluya:

- Decisiones tomadas.
- Resultados obtenidos.
- Limitaciones.
- Resguardos de privacidad.
- Costo.
- Métrica del componente.
- Métrica de la regla simple.
- Tres errores explicados.

## 10. Aspectos adicionales valorados

Los siguientes elementos aportan valor adicional a la solución:

### B1 — Análisis de errores

Análisis de errores por tipo de derivación.

### B2 — Robustez

Pruebas con textos ambiguos o vacíos.

### B3 — Independencia de servicios pagados

Funcionamiento sin servicios pagados.

## 11. Documentación de referencia

Los siguientes archivos forman parte de la especificación original
del desafío y deben consultarse durante su desarrollo:

- `data/raw/derivaciones.csv`
- `data/raw/etiquetas.csv`
- `data/raw/guia_urgencia.md`
- `data/raw/formato_salida.md`
- `data/raw/LEEME.txt`