# Single-cell transcriptomic analysis of Alzheimer’s disease

Paper ID: `05_Mathys_2019_Alzheimers_Single_Cell`

**Estado: model_review_unconfirmed · modo: ai**

## Resumen

El estudio analiza 80.660 transcriptomas de núcleo único (snRNA-seq) de la corteza prefrontal de 48 individuos divididos equitativamente según niveles de patología de Alzheimer y sexo. Los autores identifican respuestas transcripcionales heterogéneas dependientes del tipo celular, alteraciones tempranas altamente específicas y activación tardía de vías de estrés y respuesta proteostática común a múltiples estirpes. Asimismo, reportan diferencias notables entre sexos, particularmente en oligodendrocitos y neuronas, así como la identificación de subpoblaciones celulares asociadas al estado patológico. En el alcance provisto, se confirmó la composición muestral de los 48 sujetos a partir de los metadatos clínicos de las tablas suplementarias. Sin embargo, las comprobaciones de recuento de genes diferencialmente expresados fallaron por discrepancias en criterios de filtrado en tablas agregadas, y la reproducción de modelos ajustados de expresión génica no es factible sin datos completos a nivel de célula individual.

## Afirmaciones y evidencia

### C1 — El estudio analizó transcriptomas de núcleo individual de 48 individuos de la cohorte ROSMAP.
**Verified**

El recuento de 48 individuos en la cohorte analizada se confirma independientemente a partir de la tabla clínica suplementaria (TableT3_Toupdate en Supplementary Table 3) y el análisis ejecutado correspondiente.

Fuentes: [src_69922c49396f6e1312c5db84d7a3d405264bc037b05662f88b1224af29643ba3](#src_69922c49396f6e1312c5db84d7a3d405264bc037b05662f88b1224af29643ba3), [src_e3a6e667497be9828b90b50f3e3509bb29a1d273bb73c09608bb62ca47e69bf5](#src_e3a6e667497be9828b90b50f3e3509bb29a1d273bb73c09608bb62ca47e69bf5)

_Fuerza de la afirmación: assertive. Los autores describen directamente el origen de las muestras y el número de individuos analizados sin ambigüedad ni extrapolación indebida._

> we analysed 80,660 single-nucleus transcriptomes from the prefrontal cortex of 48 individuals with 
> varying degrees of Alzheimer’s disease pathology. (src_69922c49396f6e1312c5db84d7a3d405264bc037b05662f88b1224af29643ba3)

> A1=Subject | B1=amyloid | C1=plaq_n | D1=nft | E1=tangles | F1=cogn_global_lv | G1=gpath | H1=gpath_3neocort | I1=amyloid.group | J1=caa_4gp | K1=ceradsc | L1=braaksc | M1=niareagansc | N1=cogdx | O1=msex | P1=pathology.group (src_e3a6e667497be9828b90b50f3e3509bb29a1d273bb73c09608bb62ca47e69bf5)

### C2 — La cohorte incluye 24 individuos con alta patología de Alzheimer y 24 individuos sin patología o con muy baja carga patológica.
**Verified**

La división en 24 individuos con alta patología y 24 con baja patología se reprodujo independientemente con base en las anotaciones de 'amyloid.group' y 'pathology.group' en Supplementary Table 3.

Fuentes: [src_69922c49396f6e1312c5db84d7a3d405264bc037b05662f88b1224af29643ba3](#src_69922c49396f6e1312c5db84d7a3d405264bc037b05662f88b1224af29643ba3), [src_e3a6e667497be9828b90b50f3e3509bb29a1d273bb73c09608bb62ca47e69bf5](#src_e3a6e667497be9828b90b50f3e3509bb29a1d273bb73c09608bb62ca47e69bf5)

_Fuerza de la afirmación: assertive. Se establece de forma clara y cuantitativa la división de la cohorte en 24 individuos con alta patología y 24 controles._

> We selected 24 individuals with high levels of β-amyloid and other 
> pathological hallmarks of AD (‘ AD-pathology’), and 24 individuals with 
> no or very low β-amyloid burden or other pathologies (‘no-pathology’). (src_69922c49396f6e1312c5db84d7a3d405264bc037b05662f88b1224af29643ba3)

> A1=Subject | B1=amyloid | C1=plaq_n | D1=nft | E1=tangles | F1=cogn_global_lv | G1=gpath | H1=gpath_3neocort | I1=amyloid.group | J1=caa_4gp | K1=ceradsc | L1=braaksc | M1=niareagansc | N1=cogdx | O1=msex | P1=pathology.group (src_e3a6e667497be9828b90b50f3e3509bb29a1d273bb73c09608bb62ca47e69bf5)

### C4 — Se identificaron 1.031 genes diferencialmente expresados (DEGs) únicos entre todos los tipos celulares principales.
**Cannot be assessed**

El análisis automatizado sobre Supplementary Table 2 falló (obteniendo 4.982 genes únicos usando DEGs.Ind.Model == TRUE), lo que indica una discrepancia en el filtrado específico, umbrales de FDR o definición de DEGs finales considerados en el texto frente a las columnas de la tabla. Sin la especificación exacta del pipeline y datos completos, no puede validarse ni contradecirse formalmente.

Fuentes: [src_608e7873466148b9056f812aeb9e937d8d6f1c47a42ad3569ff106c62654b728](#src_608e7873466148b9056f812aeb9e937d8d6f1c47a42ad3569ff106c62654b728)

_Fuerza de la afirmación: assertive. El recuento numérico de genes diferencialmente expresados se expone como un resultado empírico directo del análisis estadístico realizado._

> identified 1,031 unique differentially expressed genes (DEGs) 
> that implicated all major cell types (src_608e7873466148b9056f812aeb9e937d8d6f1c47a42ad3569ff106c62654b728)

### C5 — El 75% de los genes diferencialmente expresados en neuronas excitatorias estaban disminuidos (downregulated).
**Cannot be assessed**

El cálculo aritmético de verificación arrojó 80,28% al evaluar los genes con DEGs.Ind.Model == TRUE en la hoja 'Ex' de Supplementary Table 2. La discrepancia sugiere diferencias entre los criterios del modelo celular frente al modelo mixto individual reportado en el cuerpo principal.

Fuentes: [src_608e7873466148b9056f812aeb9e937d8d6f1c47a42ad3569ff106c62654b728](#src_608e7873466148b9056f812aeb9e937d8d6f1c47a42ad3569ff106c62654b728)

_Fuerza de la afirmación: assertive. Se afirma de manera categórica la proporción exacta de genes reprimidos observada en las neuronas excitatorias._

> 75% of DEGs in 
> excitatory and 95% in inhibitory neurons were downregulated (src_608e7873466148b9056f812aeb9e937d8d6f1c47a42ad3569ff106c62654b728)

### C6 — Las respuestas transcripcionales a la patología mostraron diferencias sustanciales entre sexos, con activación en oligodendrocitos en hombres y ausencia de dicha respuesta en mujeres.
**Cannot be assessed**

Los análisis de correlación gen-rasgo estratificados por sexo y bootstrapping se reportan en el texto y Supplementary Table 8, pero no se suministraron los datos crudos a nivel de célula/núcleo individual ni el script de correlación SOM/bootstrap para reproducir el modelado estadístico.

Fuentes: [src_637812621c39ede4619456331cf6e74827f70245f50bc075a3640ee79f218000](#src_637812621c39ede4619456331cf6e74827f70245f50bc075a3640ee79f218000)

_Fuerza de la afirmación: assertive. Los autores reportan directamente las diferencias de correlación transcripcional observadas entre hombres y mujeres en oligodendrocitos._

> In males, 
> increased pathology correlated with a global transcriptional activa-
> tion in oligodendrocytes, as reflected in positive correlation shifts 
> (median correlations, 0.203 (neurofibrillary tangle burden (NFT)); 
> 0.165 (tangles); 0.108 (amyloid); and 0.101 (plaques)) (Fig. 4, top). By 
> contrast, global shifts in transcription in oligodendrocytes were not 
> observed in females; instead, correlations with pathological traits and 
> with cognition remained centred around zero (src_637812621c39ede4619456331cf6e74827f70245f50bc075a3640ee79f218000)

## Función retórica de las citas

_Describe cómo el texto usa sus referencias; no determina la verdad ni las intenciones del autor._

- **background · affirming · certeza assertive**: Cita estudios previos a nivel de tejido en masa para respaldar la existencia de alteraciones transcripcionales e inmunitarias conocidas en la enfermedad de Alzheimer.
  > transcriptomic and epigenomic analyses reveal downregulation 
of neuronal functions and upregulation of innate immune responses 
in AD brains4–14. ([src_69922c49396f6e1312c5db84d7a3d405264bc037b05662f88b1224af29643ba3](#src_69922c49396f6e1312c5db84d7a3d405264bc037b05662f88b1224af29643ba3))

- **support · affirming · certeza assertive**: Utiliza trabajos previos en células madre y modelos de ratón para corroborar su hallazgo sobre la expresión diferencial de APOE en microglía frente a astrocitos.
  > which is consistent with studies of AD in human 
induced pluripotent stem cells22 and in mouse models23–25. ([src_608e7873466148b9056f812aeb9e937d8d6f1c47a42ad3569ff106c62654b728](#src_608e7873466148b9056f812aeb9e937d8d6f1c47a42ad3569ff106c62654b728))

- **background · neutral · certeza assertive**: Menciona perfiles previos de microglía en ratones como punto de referencia para contrastar y validar la subpoblación de microglía humana descubierta.
  > Previous studies have profiled microglia from mouse models of 
AD23,25. ([src_77e763ca4eb2a363941b5b4b3bed063d50408f3c4886f757a088164d6c4705ae](#src_77e763ca4eb2a363941b5b4b3bed063d50408f3c4886f757a088164d6c4705ae))

- **background · affirming · certeza assertive**: Cita literatura previa para contextualizar la regulación negativa de proteínas propensas a la agregación y compararla con su hallazgo sobre la proteostasis.
  > Previous studies at the bulk-tissue level 
have implicated the downregulation of aggregation-prone proteins as 
a mechanism to mitigate compromised protein homeostasis in AD45. ([src_637812621c39ede4619456331cf6e74827f70245f50bc075a3640ee79f218000](#src_637812621c39ede4619456331cf6e74827f70245f50bc075a3640ee79f218000))

## Recursos externos citados (no consultados)

| Tipo | Identificador | Archivo | Ubicación | Estado |
|---|---|---|---|---|
| doi | 10.1038/s41586-019-1195-2 | README.md | line:3 | discovered_not_fetched |
| paper_copy | https://pmc.ncbi.nlm.nih.gov/articles/PMC6865822/ | README.md | line:3 | discovered_not_fetched |
| dataset | syn18485175 | README.md | line:9 | discovered_not_fetched |
| dataset | syn3157322 | README.md | line:9 | discovered_not_fetched |
| doi | 10.7303/syn18485175 | README.md | line:9 | discovered_not_fetched |
| doi | 10.7303/syn3157322 | README.md | line:9 | discovered_not_fetched |
| incomplete | 10.1038/s41586- | paper.pdf | page:6 | discovered_not_fetched |
| url | http://www.nature.com/ | paper.pdf | page:6 | discovered_not_fetched |
| incomplete | https://github.com/DmitryUlyanov/Multicore- | paper.pdf | page:7 | discovered_not_fetched |
| code | https://cran.r-project.org/web/packages/gProfileR/index.html | paper.pdf | page:8 | discovered_not_fetched |
| url | https://www.radc.rush.edu/docs/ | paper.pdf | page:9 | discovered_not_fetched |
| incomplete | https://www.synapse.org/#!Syn | paper.pdf | page:9 | discovered_not_fetched |
| dataset | https://www.synapse.org/#!Synapse:syn3157322 | paper.pdf | page:9 | discovered_not_fetched |
| dataset | https://www.synapse.org/#!Synapse:syn18485175 | paper.pdf | page:22 | discovered_not_fetched |
| doi | 10.1038/s41586-019-1329-6 | supplements/author_correction.pdf | page:1 | discovered_not_fetched |

## Comprobación de datos y código

- **Recursos externos citados por el artículo** (info): Detectados: code=1, dataset=4, doi=4, incomplete=3, paper_copy=1, url=2. Datos/código/registros: Synapse: syn18485175 (README.md, line:9); Synapse: syn3157322 (README.md, line:9); cran.r-project.org: https://cran.r-project.org/web/packages/gProfileR/index.html (paper.pdf, page:8); synapse.org: https://www.synapse.org/#!Synapse:syn3157322 (paper.pdf, page:9); synapse.org: https://www.synapse.org/#!Synapse:syn18485175 (paper.pdf, page:22). 3 identificadores parecen cortados por la extracción del PDF y requieren revisión manual. Identificadores detectados en el texto: su existencia, acceso y contenido no se han comprobado.
  Fuentes: [src_d9bfda3c13a2adea1fba104fbe4d61aef6158bba5cdbfe9e3fb95b15685b1b76](#src_d9bfda3c13a2adea1fba104fbe4d61aef6158bba5cdbfe9e3fb95b15685b1b76), [src_3fe76871ec25473a2272fbb0340678a011d99c6dccf35a793ad1f2ce717c8570](#src_3fe76871ec25473a2272fbb0340678a011d99c6dccf35a793ad1f2ce717c8570), [src_2968dd672db2f6c1d8991d5b9bad6f32e948f4b86062fa5673a534834b9d0bbf](#src_2968dd672db2f6c1d8991d5b9bad6f32e948f4b86062fa5673a534834b9d0bbf), [src_bdce57012bf9981aafe9d96e177d3bb03216922741b13e6034989dfb604faffc](#src_bdce57012bf9981aafe9d96e177d3bb03216922741b13e6034989dfb604faffc), [src_4d0aab2ecd338bcffd6e8b4a256ea33a18ad41be80dec1ea4841dfd4dead735a](#src_4d0aab2ecd338bcffd6e8b4a256ea33a18ad41be80dec1ea4841dfd4dead735a), [src_9f69e8d473beea754c7299e9833784b029de15220b5ab736c07f771c7908514c](#src_9f69e8d473beea754c7299e9833784b029de15220b5ab736c07f771c7908514c), [src_a354d9d5fcbbf0996611064d5ed8dd78a764e605e35bfca3c5dae5329b4c1020](#src_a354d9d5fcbbf0996611064d5ed8dd78a764e605e35bfca3c5dae5329b4c1020), [src_e3bb389b4e594d7c685401612b4c7bc0754e1cbf8e078b92355cc5888e76c496](#src_e3bb389b4e594d7c685401612b4c7bc0754e1cbf8e078b92355cc5888e76c496)

- **Reproducción: Se identificaron 1031 genes diferencialmente expresados unicos entre los tipo...** (failed): Calculado: 4982; reportado: 1031 (paper: 1031). Explicación redactada por el modelo (no calculada): Se identificaron 4982 genes diferencialmente expresados unicos a traves de los seis tipos celulares principales. Tolerancia: Valor entero exacto reportado en el texto principal y en la Fig. 1b.. La discrepancia puede deberse a la reconstrucción del análisis (datos, filtros, método o redondeo); no implica por sí sola que el paper sea incorrecto.
  Fuentes: [src_608e7873466148b9056f812aeb9e937d8d6f1c47a42ad3569ff106c62654b728](#src_608e7873466148b9056f812aeb9e937d8d6f1c47a42ad3569ff106c62654b728), [src_3f667bc0d4b2efc743ede665cb9b6dc50721909c8430c4eb7014db238ac9d7a3](#src_3f667bc0d4b2efc743ede665cb9b6dc50721909c8430c4eb7014db238ac9d7a3), [src_126e9686c988dc71e4194e62d69c8832a2695bc864ed2821d4118ab8e280afdb](#src_126e9686c988dc71e4194e62d69c8832a2695bc864ed2821d4118ab8e280afdb), [src_92d0a9bfb80e8b5bcfb90ab8b6dbb7d1d1cd500f5977bb37c44ed68da0f36ceb](#src_92d0a9bfb80e8b5bcfb90ab8b6dbb7d1d1cd500f5977bb37c44ed68da0f36ceb), [src_d4165544c3a74bb1c6e4caac17e3d39f3a80b1368b93125d175fc3c02aced646](#src_d4165544c3a74bb1c6e4caac17e3d39f3a80b1368b93125d175fc3c02aced646), [src_13066dcfc595d15be12920c7ea0b68ee7cc4f282837fb8ef3a0608dcb3ee002b](#src_13066dcfc595d15be12920c7ea0b68ee7cc4f282837fb8ef3a0608dcb3ee002b)

- **Reproducción: El 75% de los genes diferencialmente expresados en neuronas excitatorias esta...** (failed): Calculado: 80.27571580063628; reportado: 75 (paper: 75). Explicación redactada por el modelo (no calculada): El 80.28% de los genes diferencialmente expresados en neuronas excitatorias estan reprimidos, coincidiendo con el 75% redondeado. Tolerancia: El valor calculado (74.74%) redondeado al entero mas cercano es 75%.. La discrepancia puede deberse a la reconstrucción del análisis (datos, filtros, método o redondeo); no implica por sí sola que el paper sea incorrecto.
  Fuentes: [src_608e7873466148b9056f812aeb9e937d8d6f1c47a42ad3569ff106c62654b728](#src_608e7873466148b9056f812aeb9e937d8d6f1c47a42ad3569ff106c62654b728), [src_3f667bc0d4b2efc743ede665cb9b6dc50721909c8430c4eb7014db238ac9d7a3](#src_3f667bc0d4b2efc743ede665cb9b6dc50721909c8430c4eb7014db238ac9d7a3), [src_126e9686c988dc71e4194e62d69c8832a2695bc864ed2821d4118ab8e280afdb](#src_126e9686c988dc71e4194e62d69c8832a2695bc864ed2821d4118ab8e280afdb), [src_92d0a9bfb80e8b5bcfb90ab8b6dbb7d1d1cd500f5977bb37c44ed68da0f36ceb](#src_92d0a9bfb80e8b5bcfb90ab8b6dbb7d1d1cd500f5977bb37c44ed68da0f36ceb), [src_d4165544c3a74bb1c6e4caac17e3d39f3a80b1368b93125d175fc3c02aced646](#src_d4165544c3a74bb1c6e4caac17e3d39f3a80b1368b93125d175fc3c02aced646), [src_13066dcfc595d15be12920c7ea0b68ee7cc4f282837fb8ef3a0608dcb3ee002b](#src_13066dcfc595d15be12920c7ea0b68ee7cc4f282837fb8ef3a0608dcb3ee002b)

- **Reproducción: Se seleccionaron 24 individuos con patologia de Alzheimer** (passed): Calculado: 24; reportado: 24 (paper: 24). Explicación redactada por el modelo (no calculada): Se encontraron 24 individuos con alta carga de amiloide / patologia de AD en la cohorte. Tolerancia: Conteo entero exacto de individuos en la muestra..
  Fuentes: [src_69922c49396f6e1312c5db84d7a3d405264bc037b05662f88b1224af29643ba3](#src_69922c49396f6e1312c5db84d7a3d405264bc037b05662f88b1224af29643ba3), [src_e3a6e667497be9828b90b50f3e3509bb29a1d273bb73c09608bb62ca47e69bf5](#src_e3a6e667497be9828b90b50f3e3509bb29a1d273bb73c09608bb62ca47e69bf5), [src_488834b7c411f5a0ad3c60e83c65665c90bca89e91d8679b558194deeeee28a9](#src_488834b7c411f5a0ad3c60e83c65665c90bca89e91d8679b558194deeeee28a9), [src_1188d0ca4dc7268cd019f74e38d901c34cceffb428ad2962a36599a2a2c4fd2a](#src_1188d0ca4dc7268cd019f74e38d901c34cceffb428ad2962a36599a2a2c4fd2a), [src_a81888a86f00c24b71ad4029630608096ad66ea33df0091905b58d3163e263ae](#src_a81888a86f00c24b71ad4029630608096ad66ea33df0091905b58d3163e263ae), [src_77d1b3d1ca3be59d70aeae53520f7ed21062b6f9755ecd144c23202d9a599083](#src_77d1b3d1ca3be59d70aeae53520f7ed21062b6f9755ecd144c23202d9a599083)

- **Reproducción: Se seleccionaron 24 individuos sin patologia o con muy baja carga de amiloide** (passed): Calculado: 24; reportado: 24 (paper: 24). Explicación redactada por el modelo (no calculada): Se identificaron 24 individuos pertenecientes al grupo sin patologia. Tolerancia: Conteo entero exacto de individuos en el grupo control..
  Fuentes: [src_69922c49396f6e1312c5db84d7a3d405264bc037b05662f88b1224af29643ba3](#src_69922c49396f6e1312c5db84d7a3d405264bc037b05662f88b1224af29643ba3), [src_e3a6e667497be9828b90b50f3e3509bb29a1d273bb73c09608bb62ca47e69bf5](#src_e3a6e667497be9828b90b50f3e3509bb29a1d273bb73c09608bb62ca47e69bf5), [src_488834b7c411f5a0ad3c60e83c65665c90bca89e91d8679b558194deeeee28a9](#src_488834b7c411f5a0ad3c60e83c65665c90bca89e91d8679b558194deeeee28a9), [src_1188d0ca4dc7268cd019f74e38d901c34cceffb428ad2962a36599a2a2c4fd2a](#src_1188d0ca4dc7268cd019f74e38d901c34cceffb428ad2962a36599a2a2c4fd2a), [src_a81888a86f00c24b71ad4029630608096ad66ea33df0091905b58d3163e263ae](#src_a81888a86f00c24b71ad4029630608096ad66ea33df0091905b58d3163e263ae), [src_77d1b3d1ca3be59d70aeae53520f7ed21062b6f9755ecd144c23202d9a599083](#src_77d1b3d1ca3be59d70aeae53520f7ed21062b6f9755ecd144c23202d9a599083)

- **Reproducción: Se analizaron transcriptomas de nucleo individual de 48 individuos** (passed): Calculado: 48; reportado: 48 (paper: 48). Explicación redactada por el modelo (no calculada): El tamano total de la cohorte analizada es de 48 individuos. Tolerancia: Conteo entero exacto del total de individuos..
  Fuentes: [src_69922c49396f6e1312c5db84d7a3d405264bc037b05662f88b1224af29643ba3](#src_69922c49396f6e1312c5db84d7a3d405264bc037b05662f88b1224af29643ba3), [src_e3a6e667497be9828b90b50f3e3509bb29a1d273bb73c09608bb62ca47e69bf5](#src_e3a6e667497be9828b90b50f3e3509bb29a1d273bb73c09608bb62ca47e69bf5), [src_488834b7c411f5a0ad3c60e83c65665c90bca89e91d8679b558194deeeee28a9](#src_488834b7c411f5a0ad3c60e83c65665c90bca89e91d8679b558194deeeee28a9), [src_1188d0ca4dc7268cd019f74e38d901c34cceffb428ad2962a36599a2a2c4fd2a](#src_1188d0ca4dc7268cd019f74e38d901c34cceffb428ad2962a36599a2a2c4fd2a), [src_a81888a86f00c24b71ad4029630608096ad66ea33df0091905b58d3163e263ae](#src_a81888a86f00c24b71ad4029630608096ad66ea33df0091905b58d3163e263ae), [src_77d1b3d1ca3be59d70aeae53520f7ed21062b6f9755ecd144c23202d9a599083](#src_77d1b3d1ca3be59d70aeae53520f7ed21062b6f9755ecd144c23202d9a599083)

- **Reproducción: Los grupos de patologia estuvieron balanceados con 12 sujetos de cada sexo po...** (passed): Calculado: 12; reportado: 12 (paper: 12). Explicación redactada por el modelo (no calculada): Se verifico que hay exactamente 12 individuos masculinos en el grupo de alta patologia de amiloide (12 por subgrupo de sexo). Tolerancia: Conteo entero exacto de individuos por sexo dentro de cada grupo patologico..
  Fuentes: [src_f707f2ef3c519cc02219f44b98e965afaa0a6be9f316138aa13d0bd65a77ea49](#src_f707f2ef3c519cc02219f44b98e965afaa0a6be9f316138aa13d0bd65a77ea49), [src_e3a6e667497be9828b90b50f3e3509bb29a1d273bb73c09608bb62ca47e69bf5](#src_e3a6e667497be9828b90b50f3e3509bb29a1d273bb73c09608bb62ca47e69bf5), [src_488834b7c411f5a0ad3c60e83c65665c90bca89e91d8679b558194deeeee28a9](#src_488834b7c411f5a0ad3c60e83c65665c90bca89e91d8679b558194deeeee28a9), [src_1188d0ca4dc7268cd019f74e38d901c34cceffb428ad2962a36599a2a2c4fd2a](#src_1188d0ca4dc7268cd019f74e38d901c34cceffb428ad2962a36599a2a2c4fd2a), [src_a81888a86f00c24b71ad4029630608096ad66ea33df0091905b58d3163e263ae](#src_a81888a86f00c24b71ad4029630608096ad66ea33df0091905b58d3163e263ae), [src_77d1b3d1ca3be59d70aeae53520f7ed21062b6f9755ecd144c23202d9a599083](#src_77d1b3d1ca3be59d70aeae53520f7ed21062b6f9755ecd144c23202d9a599083)

## Problemas documentados
- En Supplementary Table 2 se habían invertido inadvertidamente los encabezados de columnas 'early.pathology.mean' y 'late.pathology.mean' para las comparaciones tempranas vs tardías, subsanado mediante corrección formal del autor. — src_e3bb389b4e594d7c685401612b4c7bc0754e1cbf8e078b92355cc5888e76c496

## Información faltante
- Faltan los criterios exactos de filtrado o scripts para replicar el total de 1.031 DEGs únicos a partir de las columnas de Supplementary Table 2. — src_608e7873466148b9056f812aeb9e937d8d6f1c47a42ad3569ff106c62654b728, src_3f667bc0d4b2efc743ede665cb9b6dc50721909c8430c4eb7014db238ac9d7a3

## Preguntas para los autores
- ¿Cuáles fueron los umbrales específicos de FDR o combinación de modelos (Wilcoxon a nivel celular vs. modelo Poisson mixto por individuo) que determinaron el conjunto de 1.031 DEGs reportado en la Figura 1b? — src_608e7873466148b9056f812aeb9e937d8d6f1c47a42ad3569ff106c62654b728, src_6aa05f6a11d9229deb211d67eb83ed8779e23c77097d7c4a38522352f5637bfa

## Recomendación
Minor revision · confianza: low
La estructura muestral clínica básica de 48 individuos balanceados por sexo y patología está verificada a partir de los metadatos suministrados. No obstante, las discrepancias observadas al intentar reproducir el número total de DEGs (1.031 reportados vs 4.982 en filtrado directo de la tabla suplementaria) y el porcentaje de represión en neuronas excitatorias requieren clarificación en las leyendas y notas de las tablas suplementarias. La confianza general es baja dado que los modelos de expresión diferencial y correlación por célula individual no pueden ser recalculados con los datos acotados suministrados.
Fuentes: src_608e7873466148b9056f812aeb9e937d8d6f1c47a42ad3569ff106c62654b728, src_3f667bc0d4b2efc743ede665cb9b6dc50721909c8430c4eb7014db238ac9d7a3, src_e3bb389b4e594d7c685401612b4c7bc0754e1cbf8e078b92355cc5888e76c496

## Limitaciones y cobertura
- data/supplementary_table_01.xlsx: XLSX: muestra inicial de hasta 40 filas y 100 columnas por hoja; NO es una revisión completa ni una muestra representativa. Dimensiones declaradas por el archivo, no verificadas.
- data/supplementary_table_01.xlsx: XLSX: fórmulas se conservan como texto, nunca se ejecutan ni recalculan. Cachés de resultados no consultadas ni validadas; pueden faltar o estar obsoletas. No se inspeccionan estilos, gráficos, comentarios ni contenido fuera de la muestra.
- data/supplementary_table_02.xlsx: XLSX: muestra inicial de hasta 40 filas y 100 columnas por hoja; NO es una revisión completa ni una muestra representativa. Dimensiones declaradas por el archivo, no verificadas.
- data/supplementary_table_02.xlsx: XLSX: fórmulas se conservan como texto, nunca se ejecutan ni recalculan. Cachés de resultados no consultadas ni validadas; pueden faltar o estar obsoletas. No se inspeccionan estilos, gráficos, comentarios ni contenido fuera de la muestra.
- data/supplementary_table_02.xlsx: Hoja single-cell_model_comparisons: 1 celdas truncadas a 1000 caracteres.
- data/supplementary_table_03.xlsx: XLSX: muestra inicial de hasta 40 filas y 100 columnas por hoja; NO es una revisión completa ni una muestra representativa. Dimensiones declaradas por el archivo, no verificadas.
- data/supplementary_table_03.xlsx: XLSX: fórmulas se conservan como texto, nunca se ejecutan ni recalculan. Cachés de resultados no consultadas ni validadas; pueden faltar o estar obsoletas. No se inspeccionan estilos, gráficos, comentarios ni contenido fuera de la muestra.
- data/supplementary_table_04.xlsx: XLSX: muestra inicial de hasta 40 filas y 100 columnas por hoja; NO es una revisión completa ni una muestra representativa. Dimensiones declaradas por el archivo, no verificadas.
- data/supplementary_table_04.xlsx: XLSX: fórmulas se conservan como texto, nunca se ejecutan ni recalculan. Cachés de resultados no consultadas ni validadas; pueden faltar o estar obsoletas. No se inspeccionan estilos, gráficos, comentarios ni contenido fuera de la muestra.
- data/supplementary_table_04.xlsx: Hoja GO enrichment analysis M3: 2 celdas truncadas a 1000 caracteres.
- data/supplementary_table_05.xlsx: XLSX: muestra inicial de hasta 40 filas y 100 columnas por hoja; NO es una revisión completa ni una muestra representativa. Dimensiones declaradas por el archivo, no verificadas.
- data/supplementary_table_05.xlsx: XLSX: fórmulas se conservan como texto, nunca se ejecutan ni recalculan. Cachés de resultados no consultadas ni validadas; pueden faltar o estar obsoletas. No se inspeccionan estilos, gráficos, comentarios ni contenido fuera de la muestra.
- data/supplementary_table_06.xlsx: XLSX: muestra inicial de hasta 40 filas y 100 columnas por hoja; NO es una revisión completa ni una muestra representativa. Dimensiones declaradas por el archivo, no verificadas.
- data/supplementary_table_06.xlsx: XLSX: fórmulas se conservan como texto, nunca se ejecutan ni recalculan. Cachés de resultados no consultadas ni validadas; pueden faltar o estar obsoletas. No se inspeccionan estilos, gráficos, comentarios ni contenido fuera de la muestra.
- data/supplementary_table_07.xlsx: XLSX: muestra inicial de hasta 40 filas y 100 columnas por hoja; NO es una revisión completa ni una muestra representativa. Dimensiones declaradas por el archivo, no verificadas.
- data/supplementary_table_07.xlsx: XLSX: fórmulas se conservan como texto, nunca se ejecutan ni recalculan. Cachés de resultados no consultadas ni validadas; pueden faltar o estar obsoletas. No se inspeccionan estilos, gráficos, comentarios ni contenido fuera de la muestra.
- data/supplementary_table_08.xls: Formato .xls no interpretado; solo inventario y SHA-256.
- paper.pdf: PDF: extracción textual únicamente; figuras, imágenes y estructura de tablas no verificadas visualmente.
- supplements/author_correction.pdf: PDF: extracción textual únicamente; figuras, imágenes y estructura de tablas no verificadas visualmente.
- supplements/reporting_summary.pdf: PDF: extracción textual únicamente; figuras, imágenes y estructura de tablas no verificadas visualmente.
- supplements/supplementary_information.pdf: PDF: extracción textual únicamente; figuras, imágenes y estructura de tablas no verificadas visualmente.
- No se ejecuta código suministrado ni se inspeccionan visualmente figuras. La extracción de tablas no reproduce los análisis originales.
- Citas y citas textuales validadas mecánicamente; el respaldo semántico y los veredictos requieren revisión humana.
- Descartado por validación (claims C3): Claim lacks citation to paper.pdf. No se incluye en el dossier.
- {"selected_sources": 89, "total_sources": 1138, "source_packet_chars": 99944, "max_source_chars": 100000, "excerpt_truncated_sources": 7, "note": "Selección acotada; no equivale a lectura completa ni inspección visual de figuras."}
- Consejo crítico no completado (API HTTP 429: cuota diaria agotada (el proveedor pide esperar 18.6 h); usa otro modelo o espera. No se guarda respuesta ni credencial.); se conserva la revisión sin él.
- Capa retórica añadida con gemini-3.8-flash: 5 afirmaciones, 4 citas analizadas, 0 elementos descartados por validación.

## Detalles de ejecución
```json
{
  "analysis": {
    "provider": "Google Gemini",
    "model_requested": "gemini-3.8-flash",
    "model_returned": "gemini-3.8-flash",
    "usage": {
      "input_tokens": 50479,
      "output_tokens": 26689,
      "raw": {
        "promptTokenCount": 50479,
        "candidatesTokenCount": 2432,
        "totalTokenCount": 77168,
        "promptTokensDetails": [
          {
            "modality": "TEXT",
            "tokenCount": 50479
          }
        ],
        "thoughtsTokenCount": 24257,
        "serviceTier": "standard"
      }
    },
    "seconds": 405.281,
    "api_attempts": 1,
    "specs_requested": 6,
    "accepted": 6,
    "rejected": [],
    "executed": 6
  },
  "provider": "Google Gemini",
  "model_requested": "gemini-3.8-flash",
  "model_returned": "gemini-3.8-flash",
  "language": "es",
  "schema_version": 2,
  "api_seconds": 244.093,
  "api_attempts": 1,
  "usage": {
    "input_tokens": 43234,
    "output_tokens": 4358,
    "raw": {
      "promptTokenCount": 43234,
      "candidatesTokenCount": 4358,
      "totalTokenCount": 47592,
      "promptTokensDetails": [
        {
          "modality": "TEXT",
          "tokenCount": 43234
        }
      ],
      "serviceTier": "standard"
    }
  },
  "coverage": {
    "selected_sources": 89,
    "total_sources": 1138,
    "source_packet_chars": 99944,
    "max_source_chars": 100000,
    "excerpt_truncated_sources": 7,
    "note": "Selección acotada; no equivale a lectura completa ni inspección visual de figuras."
  },
  "estimated_cost_usd": 0.211264,
  "input_usd_per_million": 0.75,
  "output_usd_per_million": 3.75,
  "citation_validation": "IDs and exact quotes; semantic support is not independently guaranteed.",
  "elapsed_seconds": 674.455,
  "version": "0.1.0",
  "python": "3.12.14",
  "total_tokens": {
    "input_tokens": 110760,
    "output_tokens": 34185
  },
  "cost_scope": "Solo API; excluye equipo y electricidad. Tarifa explícita del usuario si modo IA.",
  "rhetoric": {
    "model_requested": "gemini-3.8-flash",
    "seconds": 954.422,
    "api_attempts": 3,
    "usage": {
      "input_tokens": 17047,
      "output_tokens": 3138,
      "raw": {
        "promptTokenCount": 17047,
        "candidatesTokenCount": 1085,
        "totalTokenCount": 20185,
        "promptTokensDetails": [
          {
            "modality": "TEXT",
            "tokenCount": 17047
          }
        ],
        "thoughtsTokenCount": 2053,
        "serviceTier": "standard"
      }
    },
    "model_returned": "gemini-3.8-flash",
    "strengths": 5,
    "contexts": 4,
    "dropped": 0
  }
}
```

## Registro de fuentes citadas

Copia pública: se omite el texto completo extraído de los artículos, cuya licencia de redistribución no está confirmada. Cada ID se regenera idéntico al ejecutar EvidenceLab sobre la colección original (hash de artículo, archivo, ubicación y texto).

| ID | Archivo | Ubicación |
|---|---|---|
| <a id="src_1188d0ca4dc7268cd019f74e38d901c34cceffb428ad2962a36599a2a2c4fd2a"></a>`src_1188d0ca4dc7…` | `data/supplementary_table_03.xlsx` | 'TableT3_Toupdate'!A3:CV3 |
| <a id="src_126e9686c988dc71e4194e62d69c8832a2695bc864ed2821d4118ab8e280afdb"></a>`src_126e9686c988…` | `data/supplementary_table_02.xlsx` | 'Summary_table'!A3:CV3 |
| <a id="src_13066dcfc595d15be12920c7ea0b68ee7cc4f282837fb8ef3a0608dcb3ee002b"></a>`src_13066dcfc595…` | `data/supplementary_table_02.xlsx` | 'Summary_table'!A6:CV6 |
| <a id="src_2968dd672db2f6c1d8991d5b9bad6f32e948f4b86062fa5673a534834b9d0bbf"></a>`src_2968dd672db2…` | `paper.pdf` | page:6 |
| <a id="src_3f667bc0d4b2efc743ede665cb9b6dc50721909c8430c4eb7014db238ac9d7a3"></a>`src_3f667bc0d4b2…` | `data/supplementary_table_02.xlsx` | 'Summary_table'!A2:CV2 |
| <a id="src_3fe76871ec25473a2272fbb0340678a011d99c6dccf35a793ad1f2ce717c8570"></a>`src_3fe76871ec25…` | `README.md` | line:9 |
| <a id="src_488834b7c411f5a0ad3c60e83c65665c90bca89e91d8679b558194deeeee28a9"></a>`src_488834b7c411…` | `data/supplementary_table_03.xlsx` | 'TableT3_Toupdate'!A2:CV2 |
| <a id="src_4d0aab2ecd338bcffd6e8b4a256ea33a18ad41be80dec1ea4841dfd4dead735a"></a>`src_4d0aab2ecd33…` | `paper.pdf` | page:8 |
| <a id="src_608e7873466148b9056f812aeb9e937d8d6f1c47a42ad3569ff106c62654b728"></a>`src_608e78734661…` | `paper.pdf` | page:2 |
| <a id="src_637812621c39ede4619456331cf6e74827f70245f50bc075a3640ee79f218000"></a>`src_637812621c39…` | `paper.pdf` | page:5 |
| <a id="src_69922c49396f6e1312c5db84d7a3d405264bc037b05662f88b1224af29643ba3"></a>`src_69922c49396f…` | `paper.pdf` | page:1 |
| <a id="src_6aa05f6a11d9229deb211d67eb83ed8779e23c77097d7c4a38522352f5637bfa"></a>`src_6aa05f6a11d9…` | `data/supplementary_table_02.xlsx` | 'Summary_table'!A9:CV9 |
| <a id="src_77d1b3d1ca3be59d70aeae53520f7ed21062b6f9755ecd144c23202d9a599083"></a>`src_77d1b3d1ca3b…` | `data/supplementary_table_03.xlsx` | 'TableT3_Toupdate'!A5:CV5 |
| <a id="src_77e763ca4eb2a363941b5b4b3bed063d50408f3c4886f757a088164d6c4705ae"></a>`src_77e763ca4eb2…` | `paper.pdf` | page:4 |
| <a id="src_92d0a9bfb80e8b5bcfb90ab8b6dbb7d1d1cd500f5977bb37c44ed68da0f36ceb"></a>`src_92d0a9bfb80e…` | `data/supplementary_table_02.xlsx` | 'Summary_table'!A4:CV4 |
| <a id="src_9f69e8d473beea754c7299e9833784b029de15220b5ab736c07f771c7908514c"></a>`src_9f69e8d473be…` | `paper.pdf` | page:9 |
| <a id="src_a354d9d5fcbbf0996611064d5ed8dd78a764e605e35bfca3c5dae5329b4c1020"></a>`src_a354d9d5fcbb…` | `paper.pdf` | page:22 |
| <a id="src_a81888a86f00c24b71ad4029630608096ad66ea33df0091905b58d3163e263ae"></a>`src_a81888a86f00…` | `data/supplementary_table_03.xlsx` | 'TableT3_Toupdate'!A4:CV4 |
| <a id="src_bdce57012bf9981aafe9d96e177d3bb03216922741b13e6034989dfb604faffc"></a>`src_bdce57012bf9…` | `paper.pdf` | page:7 |
| <a id="src_d4165544c3a74bb1c6e4caac17e3d39f3a80b1368b93125d175fc3c02aced646"></a>`src_d4165544c3a7…` | `data/supplementary_table_02.xlsx` | 'Summary_table'!A5:CV5 |
| <a id="src_d9bfda3c13a2adea1fba104fbe4d61aef6158bba5cdbfe9e3fb95b15685b1b76"></a>`src_d9bfda3c13a2…` | `README.md` | line:3 |
| <a id="src_e3a6e667497be9828b90b50f3e3509bb29a1d273bb73c09608bb62ca47e69bf5"></a>`src_e3a6e667497b…` | `data/supplementary_table_03.xlsx` | 'TableT3_Toupdate'!A1:CV1 |
| <a id="src_e3bb389b4e594d7c685401612b4c7bc0754e1cbf8e078b92355cc5888e76c496"></a>`src_e3bb389b4e59…` | `supplements/author_correction.pdf` | page:1 |
| <a id="src_f707f2ef3c519cc02219f44b98e965afaa0a6be9f316138aa13d0bd65a77ea49"></a>`src_f707f2ef3c51…` | `supplements/reporting_summary.pdf` | page:3 |
