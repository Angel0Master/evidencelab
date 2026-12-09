# Detection and localization of surgically resectable cancers with a multi-analyte blood test

Paper ID: `02_Cohen_2018_CancerSEEK`

**Estado: model_review_unconfirmed · modo: ai**

## Resumen

El estudio evalúa CancerSEEK, una prueba sanguínea combinada de biomarcadores proteicos y mutaciones de ADN libre circulante (cfDNA) para la detección y localización de ocho tipos comunes de cáncer no metastásico en 1005 pacientes y 812 controles sanos. El artículo reporta una mediana de sensibilidad del 70% (33% a 98%), una especificidad &gt;99% y capacidad para predecir el tejido de origen en la mayoría de los casos detectados. En el paquete de fuentes suministrado solo se dispone de extractos iniciales de los suplementos y del artículo sin reproducciones analíticas independientes ejecutadas.

## Afirmaciones y evidencia

### C1 — CancerSEEK obtuvo un resultado positivo en una mediana del 70% de los ocho tipos de cáncer evaluados en 1005 pacientes no metastásicos.
**Cannot be assessed**

El manuscrito reporta una mediana de sensibilidad del 70% basada en validación cruzada (10 iteraciones de 10 particiones). En el paquete suministrado no se cuenta con los resultados completos de las iteraciones de validación cruzada ni con código ejecutable verificado para recomputar las métricas de clasificación en la cohorte total de 1005 pacientes.

Fuentes: [src_37785f353d29bdf93f359587f00609e66607b64e60e1edecea911bb6ba94bd91](#src_37785f353d29bdf93f359587f00609e66607b64e60e1edecea911bb6ba94bd91)

_Fuerza de la afirmación: assertive. Los autores reportan de manera asertiva y directa la mediana de sensibilidad observada en su cohorte de 1005 pacientes._

> CancerSEEK tests were positive in a median of
> 70% of the eight cancer types. (src_37785f353d29bdf93f359587f00609e66607b64e60e1edecea911bb6ba94bd91)

### C2 — La especificidad de CancerSEEK fue superior al 99%, identificándose solo 7 casos positivos entre 812 controles sanos.
**Cannot be assessed**

El artículo declara que solo 7 de 812 individuos sanos dieron positivo en la prueba. La verificación independiente requiere acceso a las puntuaciones finales de clasificación de los 812 controles completos, las cuales no están enteramente volcadas ni calculadas dentro de los extractos analizados.

Fuentes: [src_37785f353d29bdf93f359587f00609e66607b64e60e1edecea911bb6ba94bd91](#src_37785f353d29bdf93f359587f00609e66607b64e60e1edecea911bb6ba94bd91)

_Fuerza de la afirmación: assertive. El enunciado describe con precisión el resultado empírico obtenido en el grupo de control de individuos sanos analizados._

> The specificity of CancerSEEK was
> greater than 99%: only 7 of 812 healthy controls scored positive. (src_37785f353d29bdf93f359587f00609e66607b64e60e1edecea911bb6ba94bd91)

### C3 — La mutación detectada en plasma fue concordante con la mutación del tumor primario en 138 de 153 pacientes (90%).
**Cannot be assessed**

El texto reporta una concordancia de 138/153 (90%) entre plasma y tejido tumoral primario. La tabla S7 no está presente de forma completa en el paquete suministrado (solo se dispone de muestras de las tablas S1 a S5), impidiendo reconstruir la tabla cruzada paciente a paciente.

Fuentes: [src_1c52950558e4e1869339ddd998c3e63cd05976fbeca3809c91116f5dd4d7235d](#src_1c52950558e4e1869339ddd998c3e63cd05976fbeca3809c91116f5dd4d7235d)

_Fuerza de la afirmación: assertive. Se exponen asertivamente los datos observados de concordancia molecular entre el ADN tumoral circulante y el tejido tumoral primario._

> We found that
> the mutation in the plasma was identical to a
> mutation found in the primary tumor of the
> same individual in 138 (90%) of these 153 cases
> (table S7). (src_1c52950558e4e1869339ddd998c3e63cd05976fbeca3809c91116f5dd4d7235d)

### C4 — CancerSEEK localizó el origen del tumor en un máximo de dos sitios anatómicos en una mediana del 83% de los 626 pacientes con prueba positiva.
**Cannot be assessed**

El manuscrito declara que el algoritmo de aprendizaje supervisado localizó la fuente tumoral en dos sitios posibles en el 83% de los pacientes y en un único órgano en el 63%. Los datos detallados y las predicciones correspondientes (tabla S8 y scripts asociados) no están en los extractos de datos provistos.

Fuentes: [src_1c52950558e4e1869339ddd998c3e63cd05976fbeca3809c91116f5dd4d7235d](#src_1c52950558e4e1869339ddd998c3e63cd05976fbeca3809c91116f5dd4d7235d)

_Fuerza de la afirmación: assertive. La afirmación refleja fielmente la capacidad de predicción anatómica obtenida mediante el algoritmo de aprendizaje automático en los casos positivos._

> Without any clinical
> information about the patients, we were able to
> localize the source of the cancer to two anatomic
> sites in a median of 83% of these patients (P &lt;
> 10
> −77 one-sided binomial test) (Fig. 3 and table
> S8). (src_1c52950558e4e1869339ddd998c3e63cd05976fbeca3809c91116f5dd4d7235d)

## Función retórica de las citas

_Describe cómo el texto usa sus referencias; no determina la verdad ni las intenciones del autor._

- **background · affirming · certeza hedged**: Cita un estudio previo como precedente metodológico y conceptual que motivó la combinación de biomarcadores proteicos y genéticos.
  > A subsequent study suggested that the com-
bination of four protein biomarkers with one
genetic marker (KRAS) could enhance sensitiv-
i t yf o rt h ed e t e c t i o no fp a n c r e a t i cc a n c e r s(20). ([src_37785f353d29bdf93f359587f00609e66607b64e60e1edecea911bb6ba94bd91](#src_37785f353d29bdf93f359587f00609e66607b64e60e1edecea911bb6ba94bd91))

- **method · affirming · certeza assertive**: Justifica la técnica de código de barras molecular implementada para disminuir el ruido técnico en la secuenciación.
  > This design minimizes the errors in-
herent to massively parallel sequencing (24)a n d
makes efficient use of the small amount of cell-
free DNA present in plasma. ([src_8e6fa50a3c3b9edbd202a26feb415f7dd042dfb461bf87563b595f929f2da652](#src_8e6fa50a3c3b9edbd202a26feb415f7dd042dfb461bf87563b595f929f2da652))

- **limitation · affirming · certeza assertive**: Recurre a literatura previa para señalar la limitación intrínseca de usar exclusivamente ctDNA en tumores en estadios tempranos.
  > Previous studies
have demonstrated that a major fraction of early-
s t a g et u m o r sd on o tr e l e a s ed e t e c t a b l ea m o u n t s
of ctDNA, even when extremely sensitive tech-
niques are used to identify them (11, 20). ([src_8e6fa50a3c3b9edbd202a26feb415f7dd042dfb461bf87563b595f929f2da652](#src_8e6fa50a3c3b9edbd202a26feb415f7dd042dfb461bf87563b595f929f2da652))

- **background · neutral · certeza assertive**: Cita consensos terapéuticos como analogía conceptual para respaldar la estrategia de combinar múltiples analitos en el diagnóstico.
  > The advantage of combin-
ing completely different agents, with distinct
mechanisms of action, is widely recognized in
therapeutics (28–30) but has not been routine-
ly applied to diagnostics. ([src_814d15ecc1eb8142806a7d797069f1fef7c8b747fb4d37cdb2c227124f9eb6ef](#src_814d15ecc1eb8142806a7d797069f1fef7c8b747fb4d37cdb2c227124f9eb6ef))

## Recursos externos citados (no consultados)

| Tipo | Identificador | Archivo | Ubicación | Estado |
|---|---|---|---|---|
| doi | 10.1126/science.aar3247 | README.md | line:3 | discovered_not_fetched |
| paper_copy | https://pmc.ncbi.nlm.nih.gov/articles/PMC6080308/ | README.md | line:3 | discovered_not_fetched |
| paper_copy | https://pmc.ncbi.nlm.nih.gov/articles/instance/6080308/bin/NIHMS982921-supplement-Supplementary_Material.pdf | README.md | line:8 | discovered_not_fetched |
| code | https://github.com/cristomasetti/CancerSEEKv1 | README.md | line:9 | discovered_not_fetched |
| incomplete | http://science.sciencemag.org/Downloaded | paper.pdf | page:1 | discovered_not_fetched |
| url | http://science.sciencemag.org/content/359/6378/926 | paper.pdf | page:6 | discovered_not_fetched |
| url | http://science.sciencemag.org/content/suppl/2018/01/17/science.aar3247.DC1 | paper.pdf | page:6 | discovered_not_fetched |
| url | http://stm.sciencemag.org/content/scitransmed/3/109/109fs9.full | paper.pdf | page:6 | discovered_not_fetched |
| url | http://stm.sciencemag.org/content/scitransmed/6/224/224ra24.full | paper.pdf | page:6 | discovered_not_fetched |
| url | http://stm.sciencemag.org/content/scitransmed/7/293/293ra104.full | paper.pdf | page:6 | discovered_not_fetched |
| url | http://stm.sciencemag.org/content/scitransmed/10/424/eaao5848.full | paper.pdf | page:6 | discovered_not_fetched |
| url | http://science.sciencemag.org/content/sci/359/6378/866.full | paper.pdf | page:6 | discovered_not_fetched |
| url | http://science.sciencemag.org/content/sci/359/6373/259.full | paper.pdf | page:6 | discovered_not_fetched |
| url | http://stm.sciencemag.org/content/scitransmed/7/302/302ra133.full | paper.pdf | page:6 | discovered_not_fetched |
| url | http://stm.sciencemag.org/content/scitransmed/9/403/eaan2415.full | paper.pdf | page:6 | discovered_not_fetched |
| url | http://stm.sciencemag.org/content/scitransmed/7/313/313ra182.full | paper.pdf | page:6 | discovered_not_fetched |
| url | http://stm.sciencemag.org/content/scitransmed/8/364/364ra155.full | paper.pdf | page:6 | discovered_not_fetched |
| url | http://science.sciencemag.org/content/359/6378/926#BIBL | paper.pdf | page:6 | discovered_not_fetched |
| url | http://www.sciencemag.org/help/reprints-and-permissions | paper.pdf | page:7 | discovered_not_fetched |

## Comprobación de datos y código

- **Recursos externos citados por el artículo** (info): Detectados: code=1, doi=1, incomplete=1, paper_copy=2, url=14. Datos/código/registros: github.com: https://github.com/cristomasetti/CancerSEEKv1 (README.md, line:9). 1 identificadores parecen cortados por la extracción del PDF y requieren revisión manual. Identificadores detectados en el texto: su existencia, acceso y contenido no se han comprobado.
  Fuentes: [src_be7fd655fc412fe737a3d4218187509c66d94d6ef3651eb3d995e1d8dc972382](#src_be7fd655fc412fe737a3d4218187509c66d94d6ef3651eb3d995e1d8dc972382), [src_9d222a8a856309e0ec0d21beb0832a45959a66e92e2044f499f05fe570fed124](#src_9d222a8a856309e0ec0d21beb0832a45959a66e92e2044f499f05fe570fed124), [src_ece2d596406f361f87a3f7b4d1d2fe8e91ef66288e6cd6f721f10d084b46fd11](#src_ece2d596406f361f87a3f7b4d1d2fe8e91ef66288e6cd6f721f10d084b46fd11), [src_37785f353d29bdf93f359587f00609e66607b64e60e1edecea911bb6ba94bd91](#src_37785f353d29bdf93f359587f00609e66607b64e60e1edecea911bb6ba94bd91), [src_4ffafb035f20dbffc33df29ff3f5f1ced3135dca3393116bd11052d243ee56b9](#src_4ffafb035f20dbffc33df29ff3f5f1ced3135dca3393116bd11052d243ee56b9), [src_368fb81a6db3608942820d5faf5a1024b5647dcaffc459a7259bfbf9c8223df3](#src_368fb81a6db3608942820d5faf5a1024b5647dcaffc459a7259bfbf9c8223df3)

## Problemas documentados
- Los controles se limitaron a personas sanas sin patologías inflamatorias u otras afecciones benignas, lo que podría reducir la especificidad real en una población clínica de cribado general. — src_814d15ecc1eb8142806a7d797069f1fef7c8b747fb4d37cdb2c227124f9eb6ef
- No se utilizó un conjunto de datos completamente independiente para la validación externa del modelo diagnóstico. — src_814d15ecc1eb8142806a7d797069f1fef7c8b747fb4d37cdb2c227124f9eb6ef

## Información faltante
- El suplemento metodológico con detalles algorítmicos completos y las tablas S6 a S11 no se encuentran accesibles de forma completa en el paquete de fuentes provisto. — src_9d222a8a856309e0ec0d21beb0832a45959a66e92e2044f499f05fe570fed124

## Preguntas para los autores
- ¿Cómo se comporta la tasa de falsos positivos al aplicar CancerSEEK en cohortes que presentan patologías inflamatorias crónicas o enfermedades no neoplásicas frecuentes en atención primaria? — src_814d15ecc1eb8142806a7d797069f1fef7c8b747fb4d37cdb2c227124f9eb6ef

## Recomendación
Minor revision · confianza: low
El artículo presenta un diseño experimental y un marco metodológico conceptualmente claros y rigurosos para una prueba multianalítica de detección temprana. No obstante, al no contarse con el suplemento metodológico completo ni con análisis de reproducción independientes ejecutados dentro de las fuentes suministradas, la confianza técnica de la revisión debe mantenerse baja.
Fuentes: src_5f66db8ee0dfb739ac7ba4c3ab80ac09c74ea0e0a5d5940c70ff744e4cdb272c

## Debate del consejo crítico

_Cuatro perspectivas (métodos, estadística, lógica, citas) desafían los veredictos. Cada objeción cita la fuente literalmente. Un código determinista decide: el consejo puede rebajar un veredicto, nunca elevarlo._

El consejo no planteó objeciones con evidencia verificable.

## Limitaciones y cobertura
- data/supplementary_tables_S1_to_S11.xlsx: XLSX: muestra inicial de hasta 40 filas y 100 columnas por hoja; NO es una revisión completa ni una muestra representativa. Dimensiones declaradas por el archivo, no verificadas.
- data/supplementary_tables_S1_to_S11.xlsx: XLSX: fórmulas se conservan como texto, nunca se ejecutan ni recalculan. Cachés de resultados no consultadas ni validadas; pueden faltar o estar obsoletas. No se inspeccionan estilos, gráficos, comentarios ni contenido fuera de la muestra.
- paper.pdf: PDF: extracción textual únicamente; figuras, imágenes y estructura de tablas no verificadas visualmente.
- No se ejecuta código suministrado ni se inspeccionan visualmente figuras. La extracción de tablas no reproduce los análisis originales.
- Agente de reproducción no completado (API HTTP 503 tras 4 intento(s); no se guarda respuesta ni credencial.); la revisión continúa sin esos cálculos.
- Citas y citas textuales validadas mecánicamente; el respaldo semántico y los veredictos requieren revisión humana.
- {"selected_sources": 181, "total_sources": 380, "source_packet_chars": 99924, "max_source_chars": 100000, "excerpt_truncated_sources": 4, "note": "Selección acotada; no equivale a lectura completa ni inspección visual de figuras."}
- Consejo crítico ejecutado con gemini-3.6-flash sobre una revisión de gemini-3.8-flash.
- Capa retórica añadida con gemini-3.8-flash: 4 afirmaciones, 4 citas analizadas, 0 elementos descartados por validación.

## Detalles de ejecución
```json
{
  "provider": "Google Gemini",
  "model_requested": "gemini-3.8-flash",
  "model_returned": "gemini-3.8-flash",
  "language": "es",
  "schema_version": 2,
  "api_seconds": 319.125,
  "api_attempts": 1,
  "usage": {
    "input_tokens": 50816,
    "output_tokens": 3677,
    "raw": {
      "promptTokenCount": 50816,
      "candidatesTokenCount": 2833,
      "totalTokenCount": 54493,
      "promptTokensDetails": [
        {
          "modality": "TEXT",
          "tokenCount": 50816
        }
      ],
      "thoughtsTokenCount": 844,
      "serviceTier": "standard"
    }
  },
  "coverage": {
    "selected_sources": 181,
    "total_sources": 380,
    "source_packet_chars": 99924,
    "max_source_chars": 100000,
    "excerpt_truncated_sources": 4,
    "note": "Selección acotada; no equivale a lectura completa ni inspección visual de figuras."
  },
  "estimated_cost_usd": 0.096988,
  "input_usd_per_million": 0.75,
  "output_usd_per_million": 3.75,
  "citation_validation": "IDs and exact quotes; semantic support is not independently guaranteed.",
  "elapsed_seconds": 1109.83,
  "version": "0.1.0",
  "python": "3.12.14",
  "total_tokens": {
    "input_tokens": 88716,
    "output_tokens": 8120
  },
  "cost_scope": "Solo API; excluye equipo y electricidad. Tarifa explícita del usuario si modo IA.",
  "council": {
    "provider": "Google Gemini",
    "model_requested": "gemini-3.6-flash",
    "seconds": 176.761,
    "api_attempts": 1,
    "usage": {
      "input_tokens": 27458,
      "output_tokens": 1256,
      "raw": {
        "promptTokenCount": 27458,
        "candidatesTokenCount": 10,
        "totalTokenCount": 28714,
        "promptTokensDetails": [
          {
            "modality": "TEXT",
            "tokenCount": 27458
          }
        ],
        "thoughtsTokenCount": 1246,
        "serviceTier": "standard"
      }
    },
    "model_returned": "gemini-3.6-flash"
  },
  "rhetoric": {
    "model_requested": "gemini-3.8-flash",
    "seconds": 270.827,
    "api_attempts": 1,
    "usage": {
      "input_tokens": 10442,
      "output_tokens": 3187,
      "raw": {
        "promptTokenCount": 10442,
        "candidatesTokenCount": 1102,
        "totalTokenCount": 13629,
        "promptTokensDetails": [
          {
            "modality": "TEXT",
            "tokenCount": 10442
          }
        ],
        "thoughtsTokenCount": 2085,
        "serviceTier": "standard"
      }
    },
    "model_returned": "gemini-3.8-flash",
    "strengths": 4,
    "contexts": 4,
    "dropped": 0
  }
}
```

## Registro de fuentes citadas

Copia pública: se omite el texto completo extraído de los artículos, cuya licencia de redistribución no está confirmada. Cada ID se regenera idéntico al ejecutar EvidenceLab sobre la colección original (hash de artículo, archivo, ubicación y texto).

| ID | Archivo | Ubicación |
|---|---|---|
| <a id="src_1c52950558e4e1869339ddd998c3e63cd05976fbeca3809c91116f5dd4d7235d"></a>`src_1c52950558e4…` | `paper.pdf` | page:3 |
| <a id="src_368fb81a6db3608942820d5faf5a1024b5647dcaffc459a7259bfbf9c8223df3"></a>`src_368fb81a6db3…` | `paper.pdf` | page:7 |
| <a id="src_37785f353d29bdf93f359587f00609e66607b64e60e1edecea911bb6ba94bd91"></a>`src_37785f353d29…` | `paper.pdf` | page:1 |
| <a id="src_4ffafb035f20dbffc33df29ff3f5f1ced3135dca3393116bd11052d243ee56b9"></a>`src_4ffafb035f20…` | `paper.pdf` | page:6 |
| <a id="src_5f66db8ee0dfb739ac7ba4c3ab80ac09c74ea0e0a5d5940c70ff744e4cdb272c"></a>`src_5f66db8ee0df…` | `paper.pdf` | page:5 |
| <a id="src_814d15ecc1eb8142806a7d797069f1fef7c8b747fb4d37cdb2c227124f9eb6ef"></a>`src_814d15ecc1eb…` | `paper.pdf` | page:4 |
| <a id="src_8e6fa50a3c3b9edbd202a26feb415f7dd042dfb461bf87563b595f929f2da652"></a>`src_8e6fa50a3c3b…` | `paper.pdf` | page:2 |
| <a id="src_9d222a8a856309e0ec0d21beb0832a45959a66e92e2044f499f05fe570fed124"></a>`src_9d222a8a8563…` | `README.md` | line:8 |
| <a id="src_be7fd655fc412fe737a3d4218187509c66d94d6ef3651eb3d995e1d8dc972382"></a>`src_be7fd655fc41…` | `README.md` | line:3 |
| <a id="src_ece2d596406f361f87a3f7b4d1d2fe8e91ef66288e6cd6f721f10d084b46fd11"></a>`src_ece2d596406f…` | `README.md` | line:9 |
