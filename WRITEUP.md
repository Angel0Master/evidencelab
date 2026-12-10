# EvidenceLab — cada afirmación, frente a su evidencia

*Texto para el Writeup de Kaggle. Copiar desde aquí.*

## El problema

Los revisores rara vez tienen tiempo de rehacer los análisis. Un buen revisor automático no debe opinar si un artículo "parece sólido": debe **recalcular lo que se pueda**, decir con exactitud **dónde** está cada evidencia y admitir **lo que no puede comprobar**.

## Qué hace EvidenceLab

Con una sola orden revisa una carpeta (o una colección) con `paper.pdf`, datos y suplementos, y produce por artículo un dossier con: resumen (≤150 palabras), afirmaciones numeradas, veredicto **Verified / Contradicted / Cannot be assessed** con citas, comprobación de datos y código, problemas documentados separados de información faltante, preguntas a los autores y recomendación con confianza. Además genera un resumen de la colección y un panel HTML donde cada cita se abre mostrando el texto exacto de la fuente.

## Cómo funciona

1. **Ingesta trazable.** Cada página, fila, celda y línea recibe un ID estable. Toda cita del dossier apunta a uno de esos IDs.
2. **Recursos citados.** Detecta datasets, repositorios y registros que cita el propio artículo (GEO, dbGaP, Synapse, GitHub, NCT…). Los sitios de evaluaciones de terceros se bloquean (regla 5(b)).
3. **Agente de reproducción.** La IA ve la estructura de cada tabla y escribe código pandas que **deriva** las cifras publicadas a partir de otros datos. El código pasa una lista blanca AST y se ejecuta en un subproceso sin claves, sobre una copia de los datos, con límite de tiempo.
4. **Revisión.** La IA evalúa las afirmaciones principales usando esos cálculos como evidencia, registra la fuerza con que los autores las expresan (y si exceden su evidencia) y la función retórica de sus citas.
5. **Consejo crítico.** Cuatro perspectivas —métodos, estadística, lógica y citas— intentan refutar cada veredicto; toda objeción debe citar la fuente literalmente. Un código determinista adjudica: puede rebajar veredictos, nunca subirlos.
6. **Validación determinista.** El modelo no tiene la última palabra: cada cita debe existir literalmente en su fuente, el valor calculado se redondea a la precisión publicada, una celda copiada no cuenta como reproducción, `Verified` exige un cálculo aprobado y la confianza se limita según cuánto se pudo comprobar.

## Decisiones de diseño

- **Trazabilidad primero.** Se prefiere descartar un hallazgo antes que publicarlo con una cita inventada. Los elementos inválidos se eliminan uno a uno y quedan registrados en el dossier.
- **Código para lo verificable, modelo para el juicio.** Los cálculos, comparaciones y redondeos los hace Python; el modelo propone análisis e interpreta.
- **"Cannot be assessed" es una respuesta válida.** Si faltan datos individuales (p. ej., dbGaP con acceso controlado), el dossier dice exactamente qué haría falta.
- **Barato y rápido.** Tres llamadas por artículo (reproducción, revisión y consejo) con modelos Flash.

## Resultados en la colección inicial

Resultados de ejecuciones reales (los análisis elegidos varían entre ejecuciones):

- Meigs 2008: recalculó desde los conteos los porcentajes por grupo de puntuación genética (24,9 / 64,2 / 11,0 %) → 3 afirmaciones *Verified*. Dejó como *Cannot be assessed* los modelos que requieren microdatos de dbGaP y recomendó "Minor revision" con confianza baja por ese motivo.
- Cohen 2018: recalculó a partir de los datos por muestra que 7 de 812 controles dieron positivo (especificidad >99 %) y la concordancia 138/153.
- Mathys 2019: recalculó 1.031 genes diferencialmente expresados a partir de la tabla gen por gen.
- Parsons 2008: recalculó las frecuencias de mutación (TP53 35,24 % ≈ 35 %, PTEN 25,71 % ≈ 26 %).
- Al revisar los resultados encontramos que el modelo había aceptado 94,44 % como equivalente al 95 % publicado en Mathys. Ahora una regla determinista de redondeo lo marca (ver fallos documentados).

## El consejo crítico corrigió al propio sistema

En Meigs, el miembro estadístico del consejo objetó un *Verified*: los porcentajes se habían recalculado desde una tabla resumen de 3 filas transcrita de una figura, no desde datos individuales. Tenía razón: EvidenceLab lo había etiquetado como "reproducción". Endurecimos la regla (la reproducción independiente exige datos a nivel de muestra), la reaplicamos sin llamar a la API y el veredicto bajó a *Cannot be assessed*. Es el comportamiento que buscamos: el sistema desconfía de sí mismo y lo deja trazado.

## Un fallo documentado

En la primera ejecución real, el sistema recomendó **"Accept" con confianza alta** para Meigs aunque 3 de sus 4 afirmaciones eran "Cannot be assessed": el modelo juzgó la claridad del texto, no su propia evidencia. Lo corregimos con una regla determinista que limita la confianza según la proporción de afirmaciones evaluadas (con prueba de regresión que reproduce ese caso). Este y otros seis fallos reales están en `FAILURE.md`.

Los cinco dossiers de la entrega y el resumen de la colección pueden leerse sin ejecutar nada en la carpeta `examples/` del repositorio.

## Detalles de ejecución

- **Modelos:** Google Gemini `gemini-3.8-flash` (revisión y reproducción) y `gemini-3.6-flash` (consejo crítico); `gemini-3.5-flash-lite` solo para la capa retórica de Meigs, tras dos tiempos de espera agotados con 3.8. Todo vía la API `generateContent`; `gemini-3-flash-preview` probado y descartado. Adaptadores para OpenAI y Anthropic incluidos.
- **Llamadas por artículo:** 4 (reproducción, revisión, consejo, capa retórica).
- **Variable de entorno:** `GEMINI_API_KEY` (o `OPENAI_API_KEY` / `ANTHROPIC_API_KEY` con `--provider`).
- **Tiempo:** revisión entre 1,5 y 15 minutos por artículo según la carga de la API, más 3–7 min de consejo y 4–16 min de capa retórica (medido: 456 s para 5 artículos en horario normal; 74 min en una madrugada con la API saturada y reintentos).
- **Coste estimado:** ≈USD 0,16 por artículo con consejo y capa retórica (USD 0,80 la colección; detalle por artículo en cada dossier) a $0,75 / $3,75 por millón de tokens (tarifa hasta el 31/12/2026; el doble a partir de 2027). ≈74.000 tokens de entrada y ≈23.000 de salida por artículo.
- **Software:** Python 3.12, pypdf 6.4.1, openpyxl 3.1.5, pandas 3.0.1, python-docx 1.2.0. 120 pruebas automatizadas.

## Enlaces

- Repositorio: https://github.com/Angel0Master/evidencelab
- Video: https://youtu.be/j-ANf-OBbxA
