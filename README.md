# EvidenceLab

**Cada afirmación, frente a su evidencia.** Sistema que revisa artículos científicos, **rehace sus análisis cuando hay datos** y produce un dossier por artículo en el que cada hallazgo apunta a su ubicación exacta (página, archivo, hoja, celdas o línea).

Proyecto para el AI Robotix Hackathon (diciembre de 2026).

## Ejecución en una orden

Requisitos: Python 3.11+ y una clave de API en una variable de entorno.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -e .

# Windows PowerShell: $env:GEMINI_API_KEY="..."    macOS/Linux: export GEMINI_API_KEY=...
python -m evidencelab RUTA/A/LA/COLECCION --output reports --mode ai --provider gemini --model gemini-3.8-flash --input-usd-per-million 0.75 --output-usd-per-million 3.75
```

`RUTA` puede ser la carpeta de **un artículo** (con `paper.pdf`) o una **colección** de carpetas. El resultado queda en `reports/`:

| Archivo | Contenido |
|---|---|
| `index.html` | Panel interactivo sin servidor: abre cualquier cita y muestra el texto exacto de la fuente |
| `<paper>/dossier.md` y `dossier.json` | Dossier completo por artículo |
| `<paper>/dossier-academic.html` (y `.docx` con `--docx`) | Versión académica imprimible |
| `collection-summary.md`, `collection.json` | Resumen de la colección |

### Proveedores y claves

La clave **solo** se lee de una variable de entorno; nunca está en el código ni en el repositorio.

| `--provider` | Variable | Modelo probado |
|---|---|---|
| `gemini` (predeterminado) | `GEMINI_API_KEY` | `gemini-3.8-flash`, `gemini-3.6-flash` |
| `openai` | `OPENAI_API_KEY` | adaptador probado solo con respuestas simuladas |
| `anthropic` | `ANTHROPIC_API_KEY` | adaptador probado solo con respuestas simuladas |

`python -m evidencelab.models` lista los modelos Gemini disponibles para la clave. Sin clave, `--mode inventory` genera una pre-revisión local (fuentes, cálculos deterministas y recursos citados) sin coste.

## Cómo funciona

```
paper.pdf + data/ + supplements/
  1. Ingesta trazable ──► fuentes con ID estable: página, fila/celda, línea
  2. Recursos citados ──► GEO, dbGaP, Synapse, GitHub, NCT, DOI… con su ubicación
  3. Cálculos deterministas (tasas, diferencias, sumas)
  4. Agente de reproducción ──► la IA escribe código pandas, se valida y ejecuta sobre los datos COMPLETOS
  5. Revisión de afirmaciones ──► veredicto + citas literales + plan de comprobación + fuerza de la afirmación
  6. Consejo crítico ──► métodos, estadística, lógica y citas desafían cada veredicto con evidencia citada
  7. Validación y adjudicación deterministas ──► citas literales, redondeo, calibración; el consejo solo puede rebajar
  8. Dossier + panel + resumen de colección (veredictos, datos compartidos, evidencia que falta)
```

1. **Ingesta.** Texto por página de PDF (pypdf), cada fila de CSV, hojas de Excel, líneas de texto y código. Cada fragmento recibe un ID estable (hash de artículo, archivo, ubicación y texto). Detecta PDF escaneados con OCR sin espacios y lo advierte.
2. **Recursos citados (regla 5(a)(ii)).** Detecta números de acceso y repositorios que cita el propio artículo. Los enlaces a evaluaciones de terceros (PubPeer, Retraction Watch…) se marcan como prohibidos y nunca se consultan (regla 5(b)). Las correcciones incluidas en la carpeta sí se usan.
3. **Agente de reproducción.** La IA recibe encabezados y primeras filas de cada tabla y propone hasta 6 análisis que **derivan** cifras publicadas de otros datos (por ejemplo, especificidad a partir de resultados por muestra). Su código pasa una lista blanca AST (solo pandas, numpy, math, statistics, json, re; lectura solo de los archivos declarados; sin red, sistema de archivos, `eval`, ni escritura) y se ejecuta en un subproceso aislado del entorno: copia temporal de los datos, sin claves de API, límite de 60 s.
4. **Revisión.** La IA extrae las afirmaciones principales y emite **Verified / Contradicted / Cannot be assessed**. Cada afirmación lleva citas literales, un plan de comprobación y la **fuerza de la afirmación**: si los autores la expresan como certeza o como hipótesis, y si esa redacción excede lo que su diseño permite (p. ej., lenguaje causal para una asociación). También analiza la **función retórica de las citas** (apoyo, contraste, método, antecedente) sin atribuir intenciones a los autores.
5. **Consejo crítico.** Una llamada adicional en la que cuatro perspectivas —**métodos, estadística, lógica y citas**— intentan refutar los veredictos del revisor. Cada objeción debe citar la fuente literalmente, o se descarta. La adjudicación es determinista: una objeción grave rebaja un *Verified* sin reproducción que lo respalde, o un *Contradicted* en disputa, a *Cannot be assessed*. **Criticar no es verificar: el consejo nunca puede subir un veredicto.** Las objeciones graves pasan a «problemas documentados» y «preguntas a los autores», con su cita.
6. **Resumen de colección.** Tabla de veredictos y reproducciones por artículo, hallazgos en conflicto, archivos idénticos (SHA-256), conjuntos de datos y cohortes citados por más de un artículo, y la evidencia adicional que necesitaría cada afirmación no verificada.
7. **Validación determinista** (no depende del modelo):
   - Cada cita debe existir **literalmente** en la fuente citada (solo se ignoran espacios y guiones de fin de línea).
   - Un elemento inválido se descarta y queda registrado; no se pierde el resto del dossier.
   - `Verified` exige un cálculo aprobado; el texto publicado por sí solo no basta.
   - **Redondeo:** el valor calculado se redondea a la precisión publicada; si no coincide, la reproducción falla aunque el modelo la diera por buena.
   - **Transcripción ≠ reproducción:** si el "cálculo" solo copia una celda que ya contiene el número publicado, se marca como consistencia de transcripción.
   - **Calibración:** la confianza de la recomendación se limita según la proporción de afirmaciones realmente evaluadas.
   - **Reproducción independiente ≠ aritmética:** solo cuenta como reproducción un cálculo sobre datos a nivel de muestra (≥30 filas); recalcular desde una tabla resumen es una comprobación aritmética.

## Resultados en la colección inicial

Ejecuciones completas medidas (5 artículos, 2 llamadas al modelo por artículo):

| Modelo | Fecha | Tiempo total | Por artículo | Tokens entrada / salida | Coste estimado |
|---|---|---:|---:|---:|---:|
| `gemini-3.6-flash` | 8 dic, 22:00 | 456 s | ≈91 s | 286.289 / 91.447 | USD 0,56 |
| `gemini-3.6-flash` | 9 dic, 05:25 | 2.394 s | ≈479 s | 285.598 / 97.056 | USD 0,58 |
| **`gemini-3.8-flash`** (recomendado) | 9 dic, 04:10 | 4.456 s | ≈891 s | 272.263 / 99.358 | USD 0,58 |

**Coste: ≈USD 0,12 por artículo**, estable. **Tiempo: entre 1,5 y 15 minutos por artículo**, según la carga de la API de Google. En la madrugada del 9 de diciembre muchas llamadas agotaron el límite de 300 s o recibieron HTTP 503, y se reintentaron. Tarifa: $0,75 / $3,75 por millón de tokens, vigente hasta el 31/12/2026 y el doble desde 2027, según fuentes de terceros, porque la página oficial requiere iniciar sesión. Las ejecuciones usaron el plan gratuito, así que el gasto real fue USD 0.

`gemini-3.8-flash` produjo más reproducciones válidas (14 frente a 7), por eso es el recomendado para la revisión. El **consejo crítico** se aplicó después con `gemini-3.6-flash` (`python -m evidencelab.recouncil`): 3–7 minutos y ≈USD 0,03 adicionales por artículo; en Mathys no se completó porque se agotó la cuota diaria gratuita y el dossier lo indica. Por último, la **capa retórica** (fuerza de cada afirmación y función de 2–5 citas por artículo, todas validadas literalmente) se añadió con `python -m evidencelab.rhetoric` y `gemini-3.8-flash`: 4–16 minutos por artículo según la carga de la API, sin cambiar ningún veredicto. En Meigs, `gemini-3.8-flash` superó dos veces el límite de 300 s y se usó el resultado de `gemini-3.5-flash-lite`; el dossier lo indica. **Salida de entrega:** `reports-entrega/` (revisión 3.8 + consejo 3.6 + capa retórica + reglas deterministas reaplicadas con `python -m evidencelab.rerender`). Coste total estimado: **USD 0,80, ≈USD 0,16 por artículo**.

`gemini-3-flash-preview` dio peores resultados en esta colección (respuestas truncadas por razonamiento oculto, intentos del consejo de *elevar* veredictos), así que no se recomienda; ver `FAILURE.md`, fallo 6.

Resumen de la entrega: **4 Verified, 20 Cannot be assessed, 0 Contradicted; 14 cálculos rehechos con éxito, de ellos 4 reproducciones independientes sobre datos a nivel de muestra** (Mathys) y el resto comprobaciones aritméticas sobre tablas resumen.

Ejemplos de análisis rehechos con los datos (cada uno citado a su hoja y filas):

| Artículo | Afirmación | Resultado |
|---|---|---|
| Cohen 2018 | 7 de 812 controles sanos positivos (especificidad >99 %) | Recalculado muestra a muestra (Tabla S4): **7** ✔ |
| Cohen 2018 | Concordancia plasma-tumor 138/153 | Recalculado sobre la Tabla S7: **138** ✔ |
| Mathys 2019 | 1.031 genes diferencialmente expresados | Recalculado gen a gen: **1.031** ✔ |
| Mathys 2019 | 95 % de DEG reprimidos en neuronas inhibitorias | Calculado **94,44 %** → redondea a 94 %: discrepancia menor señalada |
| Meigs 2008 | 24,9 / 64,2 / 11,0 % por grupo de puntuación genética | Recalculado desde conteos ✔ |
| Parsons 2008 | TP53 35 %, PTEN 26 %, EGFR 23 %… | Recalculado desde la tabla de alteraciones: 35,24 / 25,71 / 22,73 % ✔ |

Los resultados varían entre ejecuciones, porque el modelo elige distintos análisis. Ejemplos de comportamiento honesto observados: reproducciones fallidas por un código mal planteado (p. ej., Mathys calculó 4.982 genes frente a 1.031) se marcan como *posible error de reconstrucción* y no como contradicción del artículo. Las cifras que solo se copian de una celda se marcan como transcripción, no como reproducción.

Lo que exige datos individuales no suministrados (modelos GEE de Meigs, dbGaP con acceso controlado, matrices de Synapse) queda como **Cannot be assessed**, con el plan exacto de lo que haría falta.

## Limitaciones conocidas

- **Una cita literal no garantiza que respalde la afirmación.** El validador comprueba existencia y literalidad, no la implicación lógica. Por eso cada dossier se etiqueta `model_review_unconfirmed`.
- **La ejecución de código es defensa en profundidad, no una sandbox de sistema operativo.** No hay aislamiento de red a nivel de SO; la protección es la lista blanca AST, el entorno sin claves y el límite de tiempo.
- Sin OCR propio ni lectura de figuras como imagen. RDA y XLS antiguos se inventarían pero no se interpretan.
- Los recursos externos citados se detectan pero **no se descargan** todavía.
- Las respuestas del modelo varían entre ejecuciones (los análisis elegidos no son siempre los mismos).
- Plan gratuito de Gemini: 20 solicitudes por día y por modelo; cada artículo usa 2 en la revisión, más 1 para el consejo y 1 para la capa retórica.

Fallos reales observados y corregidos: [FAILURE.md](FAILURE.md).

## Extras

- **12 idiomas** (`--language es|en|fr|pt|de|it|ar|zh|ja|ko|ru|hi`), con escritura de derecha a izquierda para árabe. Las citas se conservan siempre en su idioma original.
- Dossier académico con formato basado en APA 7 (carta, márgenes de 1", doble espacio, numeración). No se inventan metadatos bibliográficos.
- Diseño ampliado del consejo (rondas de réplica, más especialidades como psicología o ética, activación según el tipo de estudio): [ARQUITECTURA-REVISION.md](ARQUITECTURA-REVISION.md). Implementado hoy: una ronda con cuatro perspectivas y adjudicación determinista.

## Pruebas

```bash
python -m unittest discover -s tests
```

120 pruebas sin red: citas inventadas, citas no literales, redondeo, transcripción, cuotas, reintentos, seguridad del AST, inyección en HTML, proveedores simulados. Varios casos reproducen fallos reales observados con el modelo.

## Datos

Los artículos de la colección y la salida completa (`dossier.json`, panel HTML) **no se incluyen** en el repositorio: la licencia de redistribución no está confirmada y esa salida contiene el texto extraído de los artículos.

**Ejemplos de salida real:** [`examples/`](examples/) contiene los cinco dossiers de la entrega y el [resumen de la colección](examples/collection-summary.md). Son idénticos a `reports-entrega/`, salvo que el registro de fuentes final se sustituye por un índice de cada fuente citada (ID, archivo y ubicación, sin su texto completo). Las citas literales cortas que respaldan cada veredicto se conservan.
