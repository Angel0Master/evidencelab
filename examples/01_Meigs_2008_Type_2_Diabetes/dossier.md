# Genotype Score in Addition to Common Risk Factors for Prediction of Type 2 Diabetes

Paper ID: `01_Meigs_2008_Type_2_Diabetes`

**Estado: model_review_unconfirmed · modo: ai**

## Resumen

El estudio evalúa si una puntuación genotípica basada en 18 variantes genéticas asociadas a diabetes tipo 2 mejora la discriminación del riesgo respecto a factores clínicos convencionales en el Framingham Offspring Study. A partir de los datos tabulados disponibles, se verificó la consistencia aritmética del recuento total de participantes con genotipado completo (2434), la suma de casos incidentes de diabetes (255) y la distribución proporcional en categorías de riesgo genético bajo, medio y alto. No obstante, la discriminación de los modelos de regresión logística con ecuaciones de estimación generalizada, los estadísticos C ajustados y sus diferencias estadísticas no pueden evaluarse de forma independiente sin los datos individuales de los participantes, disponibles únicamente bajo acceso controlado en dbGaP. Asimismo, se identifica una corrección formal publicada que rectifica valores de la Tabla 2 y la representación de la Figura 1A.

## Afirmaciones y evidencia

### C1 — El número total de participantes con datos genotípicos completos en las cohortes analizadas en la Figura 1 es de 2434.
**Verified**

El cálculo independiente a partir de la suma de participantes en riesgo en los tres estratos de puntuación genotípica (605 + 1562 + 267) arroja exactamente 2434 participantes, coincidiendo con lo reportado en la descripción de la figura.

Fuentes: [src_ec1da7aad877fbb39dfc8afb4164f0f5b51644c296d7da98d8bec31f2d887898](#src_ec1da7aad877fbb39dfc8afb4164f0f5b51644c296d7da98d8bec31f2d887898)

_Fuerza de la afirmación: assertive. Los autores afirman de manera directa el número exacto de participantes basándose en los datos de la Figura 1._

> The panels were drawn on the basis of 2434 participants 
> with complete genotypic data. (src_ec1da7aad877fbb39dfc8afb4164f0f5b51644c296d7da98d8bec31f2d887898)

### C2 — Se observaron 255 casos nuevos de diabetes acumulados a lo largo de 28 años de seguimiento.
**Verified**

La suma independiente de los casos incidentes en los tres grupos de riesgo genético (41 + 169 + 45) totaliza exactamente 255 casos, coincidiendo con la cifra reportada en el texto principal y la figura.

Fuentes: [src_f5c78fd31fb7bbf469b8c10d94ee8043693311f0ad26075899feae2856eda347](#src_f5c78fd31fb7bbf469b8c10d94ee8043693311f0ad26075899feae2856eda347)

_Fuerza de la afirmación: assertive. Se presenta como un hecho derivado directamente del seguimiento de la cohorte._

> There were 255 new cases of diabetes during 28 years of follow-up. (src_f5c78fd31fb7bbf469b8c10d94ee8043693311f0ad26075899feae2856eda347)

### C3 — Entre los 2434 participantes en riesgo, el 24.9% tenía una puntuación genotípica baja, el 64.2% una puntuación media y el 11.0% una puntuación alta.
**Cannot be assessed**

Los cálculos independientes de proporciones sobre 2434 participantes (605/2434 = 24.86%, 1562/2434 = 64.17%, 267/2434 = 10.97%) concuerdan con los porcentajes redondeados a un decimal reportados en el artículo. [Consejo crítico: objeción grave (statistics) con evidencia citada; veredicto rebajado a Cannot be assessed por regla determinista.]

Fuentes: [src_ec1da7aad877fbb39dfc8afb4164f0f5b51644c296d7da98d8bec31f2d887898](#src_ec1da7aad877fbb39dfc8afb4164f0f5b51644c296d7da98d8bec31f2d887898)

_Fuerza de la afirmación: assertive. Los porcentajes se exponen de forma descriptiva y directa a partir de la muestra analizada._

> Over -
> all, among the 2434 participants at risk, 24.9% had a low 
> genotype score, 64.2% had a medium score, and 11.0% 
> had a high score. (src_ec1da7aad877fbb39dfc8afb4164f0f5b51644c296d7da98d8bec31f2d887898)

### C4 — En el modelo ajustado por sexo, el estadístico C fue de 0.534 sin la puntuación genotípica y aumentó a 0.581 con la puntuación (P = 0.01).
**Cannot be assessed**

Aunque la diferencia aritmética entre los valores tabulados es de +0.047, el reajuste del modelo de regresión logística con ecuaciones de estimación generalizada y el cálculo no paramétrico de la significancia del cambio en el estadístico C requieren datos individuales de genotipos y covariables clínicas.

Fuentes: [src_f5c78fd31fb7bbf469b8c10d94ee8043693311f0ad26075899feae2856eda347](#src_f5c78fd31fb7bbf469b8c10d94ee8043693311f0ad26075899feae2856eda347)

_Fuerza de la afirmación: assertive. Los valores estadísticos y el valor P se informan de manera categórica según los resultados del modelo ajustado._

> The C statistic was 0.534 without the genotype score and 0.581 with the score 
> (P
>  
> =
>  
> 0.01). (src_f5c78fd31fb7bbf469b8c10d94ee8043693311f0ad26075899feae2856eda347)

### C5 — En un modelo ajustado por factores de riesgo clínico comunes, el estadístico C fue de 0.900 sin la puntuación genotípica y 0.901 con la puntuación (P = 0.49).
**Cannot be assessed**

La ausencia de datos individuales impide reproducir la estimación del modelo multivariado con factores clínicos complejos (edad, sexo, antecedentes familiares, IMC, glucosa en ayunas, presión arterial sistólica, HDL y triglicéridos) y su comparación estadística.

Fuentes: [src_f5c78fd31fb7bbf469b8c10d94ee8043693311f0ad26075899feae2856eda347](#src_f5c78fd31fb7bbf469b8c10d94ee8043693311f0ad26075899feae2856eda347)

_Fuerza de la afirmación: assertive. Se describe el rendimiento del modelo clínico con y sin la puntuación genética mediante datos cuantitativos directos._

> In a model adjusted for age, sex, family history, body-mass index, fasting 
> glucose level, systolic blood pressure, high-density lipoprotein cholesterol level, and 
> triglyceride level, the C statistic was 0.900 without the genotype score and 0.901 
> with the score (P
>  
> =
>  
> 0.49). (src_f5c78fd31fb7bbf469b8c10d94ee8043693311f0ad26075899feae2856eda347)

### C6 — La puntuación genotípica media fue de 17.7±2.7 en sujetos en quienes se desarrolló diabetes frente a 17.1±2.6 en aquellos en quienes no se desarrolló (P &lt; 0.001).
**Cannot be assessed**

La comparación de medias mediante modelos de efectos mixtos que tienen en cuenta el parentesco familiar requiere los datos individuales y la estructura de pedigrí de la cohorte.

Fuentes: [src_f5c78fd31fb7bbf469b8c10d94ee8043693311f0ad26075899feae2856eda347](#src_f5c78fd31fb7bbf469b8c10d94ee8043693311f0ad26075899feae2856eda347)

_Fuerza de la afirmación: assertive. La comparación de medias se enuncia de forma afirmativa respaldada por la significación estadística obtenida._

> The mean (±SD) 
> genotype score was 17.7±2.7 among subjects in whom diabetes developed and 
> 17.1±2.6 among those in whom diabetes did not develop (P&lt;0.001). (src_f5c78fd31fb7bbf469b8c10d94ee8043693311f0ad26075899feae2856eda347)

## Función retórica de las citas

_Describe cómo el texto usa sus referencias; no determina la verdad ni las intenciones del autor._

- **background · neutral · certeza assertive**: Cita introductoria para contextualizar la importancia global de la diabetes tipo 2.
  > Type 2 diabetes mellitus is a major health problem worldwide.1 ([src_62511539fa7755d866a94e0abf3cd0c27edf5bfc88b416538662b267f309d96d](#src_62511539fa7755d866a94e0abf3cd0c27edf5bfc88b416538662b267f309d96d))

- **background · affirming · certeza assertive**: Los autores utilizan la literatura previa para respaldar la existencia de loci asociados al riesgo de diabetes.
  > Recent genetic association studies have provided convincing evidence that several novel loci are associated with the risk of diabetes,8 - 13 each with a 5 to 37% increase in the relative odds of diabetes per risk allele.13 ([src_62511539fa7755d866a94e0abf3cd0c27edf5bfc88b416538662b267f309d96d](#src_62511539fa7755d866a94e0abf3cd0c27edf5bfc88b416538662b267f309d96d))

- **contrast · neutral · certeza assertive**: Se contrasta la hipótesis del estudio con la falta de evidencia previa sobre la mejora predictiva de las puntuaciones genéticas.
  > Despite the intuitive appeal of a genetic risk score, it remains an untested hypothesis that genetic information allows better prediction of the risk of diabetes than knowledge of common risk factors alone.18,19 ([src_62511539fa7755d866a94e0abf3cd0c27edf5bfc88b416538662b267f309d96d](#src_62511539fa7755d866a94e0abf3cd0c27edf5bfc88b416538662b267f309d96d))

- **background · neutral · certeza assertive**: Se revisan estudios previos específicos sobre combinaciones de polimorfismos para contextualizar los hallazgos propios.
  > In the Botnia study, people with risk alleles in both the gene encoding for the peroxisome proliferator-activated receptor gamma (PPARG) and the gene encoding for the cystein protease calpain 10 (CAPN10), as compared with people who had no risk alleles, had a risk that was increased by a factor of 2.6,14 but the use of risk alleles as predictors did not result in a better C statistic for diabetes (0.68) than did the use of fasting glucose level and body-mass index.18 ([src_4dc2c0857de80a9495a92ae226480219d617f42f1a844fbe154f09b778416a33](#src_4dc2c0857de80a9495a92ae226480219d617f42f1a844fbe154f09b778416a33))

## Recursos externos citados (no consultados)

| Tipo | Identificador | Archivo | Ubicación | Estado |
|---|---|---|---|---|
| doi | 10.1056/NEJMoa0804742 | README.md | line:3 | discovered_not_fetched |
| paper_copy | https://pmc.ncbi.nlm.nih.gov/articles/PMC2746946/ | README.md | line:3 | discovered_not_fetched |
| paper_copy | https://pmc.ncbi.nlm.nih.gov/articles/instance/2746946/bin/NIHMS89176-supplement-supplement.pdf | README.md | line:8 | discovered_not_fetched |
| dataset | phs000007.v36.p17 | README.md | line:9 | discovered_not_fetched |
| dataset | https://dbgap.ncbi.nlm.nih.gov/study/phs000007.v36.p17/ | README.md | line:9 | discovered_not_fetched |

## Comprobación de datos y código

- **Incidencia recalculada desde conteos** (passed): data/figure_1b_diabetes_incidence_counts.csv: participantes=2434, casos=255, incidencia total=10.4766%; por fila=[6.7769, 10.8195, 16.8539]%. Fórmula: 100 × casos / participantes. No reproduce ajustes ni seguimiento individual.
  Fuentes: [src_1cf23a2616b4fc3efa045778dc2fcea8cff727b49bea990d7931a69441110cdd](#src_1cf23a2616b4fc3efa045778dc2fcea8cff727b49bea990d7931a69441110cdd), [src_a6e1a448ca5b0714d2f00713ec27c81d28346438ed59651b05e8306028df924a](#src_a6e1a448ca5b0714d2f00713ec27c81d28346438ed59651b05e8306028df924a), [src_d31280e4e242ba486d779769cf0aea76ed7676196e760acb6af095f8e19077e3](#src_d31280e4e242ba486d779769cf0aea76ed7676196e760acb6af095f8e19077e3), [src_c93c1f6bef6ba592d7ac3f6bb17c2331a2458d4bfe47be9fbed293d9f325066f](#src_c93c1f6bef6ba592d7ac3f6bb17c2331a2458d4bfe47be9fbed293d9f325066f)

- **Diferencias de C-statistic** (passed): data/table_3_model_discrimination.csv: Sex: +0.047; Sex and self-reported family history: +0.020; Clinical risk factors: +0.001. Resta aritmética de valores publicados; no recalcula AUC ni significancia.
  Fuentes: [src_6bfc96fe274dae137d5b0ebe54454d4577fe2e70159661bc2e1b038daf6530fb](#src_6bfc96fe274dae137d5b0ebe54454d4577fe2e70159661bc2e1b038daf6530fb), [src_8a6cdf4fa51ba3be84bd74639a99c34c3fa380fbaaa456554b5a3704e02d8bde](#src_8a6cdf4fa51ba3be84bd74639a99c34c3fa380fbaaa456554b5a3704e02d8bde), [src_e5937fd1709aa78a2c5a2bc67b42f460b1409ab4fcff73ed033aa5f59609c1cb](#src_e5937fd1709aa78a2c5a2bc67b42f460b1409ab4fcff73ed033aa5f59609c1cb), [src_9b499c61df41c99743526902747762989a8bbc3ac85b8dd0bdb9a9e00b305466](#src_9b499c61df41c99743526902747762989a8bbc3ac85b8dd0bdb9a9e00b305466)

- **Recursos externos citados por el artículo** (info): Detectados: dataset=2, doi=1, paper_copy=2. Datos/código/registros: dbGaP: phs000007.v36.p17 (README.md, line:9); dbgap.ncbi.nlm.nih.gov: https://dbgap.ncbi.nlm.nih.gov/study/phs000007.v36.p17/ (README.md, line:9). Identificadores detectados en el texto: su existencia, acceso y contenido no se han comprobado.
  Fuentes: [src_7be7fc2c3e7455e67735900a6c028bc35f275e93dda6576163c1cd3b981c3f1d](#src_7be7fc2c3e7455e67735900a6c028bc35f275e93dda6576163c1cd3b981c3f1d), [src_3903536d44051f9e2bfa062872eee09d3db48b9659d080d081dd6bccdfc93d26](#src_3903536d44051f9e2bfa062872eee09d3db48b9659d080d081dd6bccdfc93d26), [src_00769a57fbe5fd856221632a0319cb2f59e5b32aaf179e03fdc025be9b5b55ef](#src_00769a57fbe5fd856221632a0319cb2f59e5b32aaf179e03fdc025be9b5b55ef)

- **Reproducción: Total number of participants with complete genotypic data across genotype sco...** (passed): Calculado: 2434; reportado: 2434 (paper: 2434). Explicación redactada por el modelo (no calculada): Se calculó el número total de participantes sumando los participantes en riesgo en los tres grupos de puntuación genotípica. Tolerancia: exact integer match. Reclasificado como aritmética: los datos usados tienen menos de 30 filas (tabla resumen), no datos a nivel de muestra.
  Fuentes: [src_ec1da7aad877fbb39dfc8afb4164f0f5b51644c296d7da98d8bec31f2d887898](#src_ec1da7aad877fbb39dfc8afb4164f0f5b51644c296d7da98d8bec31f2d887898), [src_1cf23a2616b4fc3efa045778dc2fcea8cff727b49bea990d7931a69441110cdd](#src_1cf23a2616b4fc3efa045778dc2fcea8cff727b49bea990d7931a69441110cdd), [src_a6e1a448ca5b0714d2f00713ec27c81d28346438ed59651b05e8306028df924a](#src_a6e1a448ca5b0714d2f00713ec27c81d28346438ed59651b05e8306028df924a), [src_d31280e4e242ba486d779769cf0aea76ed7676196e760acb6af095f8e19077e3](#src_d31280e4e242ba486d779769cf0aea76ed7676196e760acb6af095f8e19077e3), [src_c93c1f6bef6ba592d7ac3f6bb17c2331a2458d4bfe47be9fbed293d9f325066f](#src_c93c1f6bef6ba592d7ac3f6bb17c2331a2458d4bfe47be9fbed293d9f325066f)

- **Reproducción: Total number of incident diabetes cases during follow-up across genotype scor...** (passed): Calculado: 255; reportado: 255 (paper: 255). Explicación redactada por el modelo (no calculada): Se calculó el total de casos incidentes de diabetes sumando los casos reportados en los tres grupos de riesgo genético. Tolerancia: exact integer match. Reclasificado como aritmética: los datos usados tienen menos de 30 filas (tabla resumen), no datos a nivel de muestra.
  Fuentes: [src_f5c78fd31fb7bbf469b8c10d94ee8043693311f0ad26075899feae2856eda347](#src_f5c78fd31fb7bbf469b8c10d94ee8043693311f0ad26075899feae2856eda347), [src_1cf23a2616b4fc3efa045778dc2fcea8cff727b49bea990d7931a69441110cdd](#src_1cf23a2616b4fc3efa045778dc2fcea8cff727b49bea990d7931a69441110cdd), [src_a6e1a448ca5b0714d2f00713ec27c81d28346438ed59651b05e8306028df924a](#src_a6e1a448ca5b0714d2f00713ec27c81d28346438ed59651b05e8306028df924a), [src_d31280e4e242ba486d779769cf0aea76ed7676196e760acb6af095f8e19077e3](#src_d31280e4e242ba486d779769cf0aea76ed7676196e760acb6af095f8e19077e3), [src_c93c1f6bef6ba592d7ac3f6bb17c2331a2458d4bfe47be9fbed293d9f325066f](#src_c93c1f6bef6ba592d7ac3f6bb17c2331a2458d4bfe47be9fbed293d9f325066f)

- **Reproducción: 24.9% of participants at risk had a low genotype score** (passed): Calculado: 24.9; reportado: 24.9 (paper: 24.9). Explicación redactada por el modelo (no calculada): Se calculó el porcentaje de participantes con baja puntuación genotípica (≤15) sobre el total de participantes en riesgo. Tolerancia: rounded to 1 decimal place. Reclasificado como aritmética: los datos usados tienen menos de 30 filas (tabla resumen), no datos a nivel de muestra.
  Fuentes: [src_ec1da7aad877fbb39dfc8afb4164f0f5b51644c296d7da98d8bec31f2d887898](#src_ec1da7aad877fbb39dfc8afb4164f0f5b51644c296d7da98d8bec31f2d887898), [src_1cf23a2616b4fc3efa045778dc2fcea8cff727b49bea990d7931a69441110cdd](#src_1cf23a2616b4fc3efa045778dc2fcea8cff727b49bea990d7931a69441110cdd), [src_a6e1a448ca5b0714d2f00713ec27c81d28346438ed59651b05e8306028df924a](#src_a6e1a448ca5b0714d2f00713ec27c81d28346438ed59651b05e8306028df924a), [src_d31280e4e242ba486d779769cf0aea76ed7676196e760acb6af095f8e19077e3](#src_d31280e4e242ba486d779769cf0aea76ed7676196e760acb6af095f8e19077e3), [src_c93c1f6bef6ba592d7ac3f6bb17c2331a2458d4bfe47be9fbed293d9f325066f](#src_c93c1f6bef6ba592d7ac3f6bb17c2331a2458d4bfe47be9fbed293d9f325066f)

- **Reproducción: 64.2% of participants at risk had a medium genotype score** (passed): Calculado: 64.2; reportado: 64.2 (paper: 64.2). Explicación redactada por el modelo (no calculada): Se calculó el porcentaje de participantes con puntuación genotípica media (16-20) sobre el total de participantes en riesgo. Tolerancia: rounded to 1 decimal place. Reclasificado como aritmética: los datos usados tienen menos de 30 filas (tabla resumen), no datos a nivel de muestra.
  Fuentes: [src_ec1da7aad877fbb39dfc8afb4164f0f5b51644c296d7da98d8bec31f2d887898](#src_ec1da7aad877fbb39dfc8afb4164f0f5b51644c296d7da98d8bec31f2d887898), [src_1cf23a2616b4fc3efa045778dc2fcea8cff727b49bea990d7931a69441110cdd](#src_1cf23a2616b4fc3efa045778dc2fcea8cff727b49bea990d7931a69441110cdd), [src_a6e1a448ca5b0714d2f00713ec27c81d28346438ed59651b05e8306028df924a](#src_a6e1a448ca5b0714d2f00713ec27c81d28346438ed59651b05e8306028df924a), [src_d31280e4e242ba486d779769cf0aea76ed7676196e760acb6af095f8e19077e3](#src_d31280e4e242ba486d779769cf0aea76ed7676196e760acb6af095f8e19077e3), [src_c93c1f6bef6ba592d7ac3f6bb17c2331a2458d4bfe47be9fbed293d9f325066f](#src_c93c1f6bef6ba592d7ac3f6bb17c2331a2458d4bfe47be9fbed293d9f325066f)

- **Reproducción: 11.0% of participants at risk had a high genotype score** (passed): Calculado: 11.0; reportado: 11.0 (paper: 11.0). Explicación redactada por el modelo (no calculada): Se calculó el porcentaje de participantes con alta puntuación genotípica (≥21) sobre el total de participantes en riesgo. Tolerancia: rounded to 1 decimal place. Reclasificado como aritmética: los datos usados tienen menos de 30 filas (tabla resumen), no datos a nivel de muestra.
  Fuentes: [src_ec1da7aad877fbb39dfc8afb4164f0f5b51644c296d7da98d8bec31f2d887898](#src_ec1da7aad877fbb39dfc8afb4164f0f5b51644c296d7da98d8bec31f2d887898), [src_1cf23a2616b4fc3efa045778dc2fcea8cff727b49bea990d7931a69441110cdd](#src_1cf23a2616b4fc3efa045778dc2fcea8cff727b49bea990d7931a69441110cdd), [src_a6e1a448ca5b0714d2f00713ec27c81d28346438ed59651b05e8306028df924a](#src_a6e1a448ca5b0714d2f00713ec27c81d28346438ed59651b05e8306028df924a), [src_d31280e4e242ba486d779769cf0aea76ed7676196e760acb6af095f8e19077e3](#src_d31280e4e242ba486d779769cf0aea76ed7676196e760acb6af095f8e19077e3), [src_c93c1f6bef6ba592d7ac3f6bb17c2331a2458d4bfe47be9fbed293d9f325066f](#src_c93c1f6bef6ba592d7ac3f6bb17c2331a2458d4bfe47be9fbed293d9f325066f)

## Problemas documentados
- Se emitió una fe de erratas posterior donde se indica que en la Tabla 2 se debía eliminar el símbolo de nota al pie junto al encabezado de la columna 'P Value', el valor de 'Published P Value' para rs864745 debía ser 4.6 × 10^-5, y en la Figura 1 Panel A las curvas estaban incorrectas respecto al eje Y. — src_ec8e675d120e075f1d9e26c8fb877a362266a6c14ce27017da4f12f473f4c6c6
- [Consejo · statistics · C3] Otorgar el veredicto 'Verified' resulta inadecuado porque los porcentajes calculados provienen de dividir conteos agrupados que fueron transcritos a un CSV de datos resumidos publicadamente. Al gestionarse los datos de nivel participante bajo acceso restringido en dbGaP, la proporción por estratos genéticos no puede evaluarse de forma independiente con microdatos. — src_00769a57fbe5fd856221632a0319cb2f59e5b32aaf179e03fdc025be9b5b55ef

## Información faltante
- El apéndice suplementario del artículo no estuvo accesible durante la preparación del paquete debido a una página de verificación en la descarga. — src_3903536d44051f9e2bfa062872eee09d3db48b9659d080d081dd6bccdfc93d26
- Los datos clínicos y genotípicos a nivel de participante del Framingham Heart Study se gestionan bajo acceso controlado en dbGaP (phs000007.v36.p17), impidiendo la verificación directa e independiente de modelos multivariados. — src_00769a57fbe5fd856221632a0319cb2f59e5b32aaf179e03fdc025be9b5b55ef

## Preguntas para los autores
- ¿Cómo se verían afectados los análisis estratificados por edad u otros subgrupos reportados en el apéndice complementario si se utilizara el acceso completo a los microdatos en dbGaP? — src_00769a57fbe5fd856221632a0319cb2f59e5b32aaf179e03fdc025be9b5b55ef, src_3903536d44051f9e2bfa062872eee09d3db48b9659d080d081dd6bccdfc93d26
- [statistics] ¿Disponen del código analítico para reproducir la distribución porcentual exacta de los participantes en las categorías de puntuación genotípica baja, media y alta? — src_00769a57fbe5fd856221632a0319cb2f59e5b32aaf179e03fdc025be9b5b55ef

## Recomendación
Minor revision · confianza: low
Las operaciones y conteos agregados verificados concuerdan con el texto publicado, y las conclusiones científicas sobre la escasa ganancia discriminativa de la puntuación genotípica frente a factores clínicos convencionales son coherentes. No obstante, la confianza se mantiene baja dado que los modelos estadísticos principales, los valores p y los estadísticos C ajustados no son reproducibles con el material suministrado, al requerir microdatos individuales bajo acceso controlado en dbGaP.
Fuentes: src_00769a57fbe5fd856221632a0319cb2f59e5b32aaf179e03fdc025be9b5b55ef

## Debate del consejo crítico

_Cuatro perspectivas (métodos, estadística, lógica, citas) desafían los veredictos. Cada objeción cita la fuente literalmente. Un código determinista decide: el consejo puede rebajar un veredicto, nunca elevarlo._

- **C3 · statistics · major** (propone Cannot be assessed): Otorgar el veredicto 'Verified' resulta inadecuado porque los porcentajes calculados provienen de dividir conteos agrupados que fueron transcritos a un CSV de datos resumidos publicadamente. Al gestionarse los datos de nivel participante bajo acceso restringido en dbGaP, la proporción por estratos genéticos no puede evaluarse de forma independiente con microdatos.
  Evidencia: «Participant-level Framingham genetic and clinical data are managed under controlled access.» ([src_00769a57fbe5fd856221632a0319cb2f59e5b32aaf179e03fdc025be9b5b55ef](#src_00769a57fbe5fd856221632a0319cb2f59e5b32aaf179e03fdc025be9b5b55ef))

**Decisión:** C3 pasó de Verified a Cannot be assessed (statistics).

_2 objeciones descartadas por no citar evidencia literal o por formato inválido._

## Limitaciones y cobertura
- paper.pdf: PDF: extracción textual únicamente; figuras, imágenes y estructura de tablas no verificadas visualmente.
- supplements/correction.pdf: PDF: extracción textual únicamente; figuras, imágenes y estructura de tablas no verificadas visualmente.
- No se ejecuta código suministrado ni se inspeccionan visualmente figuras. La extracción de tablas no reproduce los análisis originales.
- Citas y citas textuales validadas mecánicamente; el respaldo semántico y los veredictos requieren revisión humana.
- {"selected_sources": 27, "total_sources": 27, "source_packet_chars": 57696, "max_source_chars": 100000, "excerpt_truncated_sources": 1, "note": "Selección acotada; no equivale a lectura completa ni inspección visual de figuras."}
- Consejo crítico ejecutado con gemini-3.6-flash sobre una revisión de gemini-3.8-flash.
- Reglas deterministas reaplicadas: analysis-1, analysis-2, analysis-3, analysis-4, analysis-5 reclasificados como aritmética (tabla resumen).
- Consejo crítico: C3 pasó de Verified a Cannot be assessed (statistics) al reaplicar las reglas.
- Capa retórica añadida con gemini-3.5-flash-lite (gemini-3.8-flash superó dos veces el límite de 300 s): 6 afirmaciones, 4 citas analizadas, 0 elementos descartados por validación. Coste estimado con la tarifa de gemini-3.8-flash como cota superior.

## Detalles de ejecución
```json
{
  "analysis": {
    "provider": "Google Gemini",
    "model_requested": "gemini-3.8-flash",
    "model_returned": "gemini-3.8-flash",
    "usage": {
      "input_tokens": 14129,
      "output_tokens": 6748,
      "raw": {
        "promptTokenCount": 14129,
        "candidatesTokenCount": 1875,
        "totalTokenCount": 20877,
        "promptTokensDetails": [
          {
            "modality": "TEXT",
            "tokenCount": 14129
          }
        ],
        "thoughtsTokenCount": 4873,
        "serviceTier": "standard"
      }
    },
    "seconds": 500.425,
    "api_attempts": 2,
    "specs_requested": 5,
    "accepted": 5,
    "rejected": [],
    "executed": 5
  },
  "provider": "Google Gemini",
  "model_requested": "gemini-3.8-flash",
  "model_returned": "gemini-3.8-flash",
  "language": "es",
  "schema_version": 2,
  "api_seconds": 594.08,
  "api_attempts": 2,
  "usage": {
    "input_tokens": 26484,
    "output_tokens": 9888,
    "raw": {
      "promptTokenCount": 26484,
      "candidatesTokenCount": 4018,
      "totalTokenCount": 36372,
      "promptTokensDetails": [
        {
          "modality": "TEXT",
          "tokenCount": 26484
        }
      ],
      "thoughtsTokenCount": 5870,
      "serviceTier": "standard"
    }
  },
  "coverage": {
    "selected_sources": 27,
    "total_sources": 27,
    "source_packet_chars": 57696,
    "max_source_chars": 100000,
    "excerpt_truncated_sources": 1,
    "note": "Selección acotada; no equivale a lectura completa ni inspección visual de figuras."
  },
  "estimated_cost_usd": 0.154837,
  "input_usd_per_million": 0.75,
  "output_usd_per_million": 3.75,
  "citation_validation": "IDs and exact quotes; semantic support is not independently guaranteed.",
  "elapsed_seconds": 1095.336,
  "version": "0.1.0",
  "python": "3.12.14",
  "total_tokens": {
    "input_tokens": 84679,
    "output_tokens": 24354
  },
  "cost_scope": "Solo API; excluye equipo y electricidad. Tarifa explícita del usuario si modo IA.",
  "council": {
    "provider": "Google Gemini",
    "model_requested": "gemini-3.6-flash",
    "seconds": 412.376,
    "api_attempts": 2,
    "usage": {
      "input_tokens": 25073,
      "output_tokens": 6476,
      "raw": {
        "promptTokenCount": 25073,
        "candidatesTokenCount": 756,
        "totalTokenCount": 31549,
        "promptTokensDetails": [
          {
            "modality": "TEXT",
            "tokenCount": 25073
          }
        ],
        "thoughtsTokenCount": 5720,
        "serviceTier": "standard"
      }
    },
    "model_returned": "gemini-3.6-flash"
  },
  "rhetoric": {
    "model_requested": "gemini-3.5-flash-lite",
    "seconds": 181.773,
    "api_attempts": 1,
    "usage": {
      "input_tokens": 18993,
      "output_tokens": 1242,
      "raw": {
        "promptTokenCount": 18993,
        "candidatesTokenCount": 1242,
        "totalTokenCount": 20235,
        "promptTokensDetails": [
          {
            "modality": "TEXT",
            "tokenCount": 18993
          }
        ],
        "serviceTier": "standard"
      }
    },
    "model_returned": "gemini-3.5-flash-lite",
    "strengths": 6,
    "contexts": 4,
    "dropped": 0
  }
}
```

## Registro de fuentes citadas

Copia pública: se omite el texto completo extraído de los artículos, cuya licencia de redistribución no está confirmada. Cada ID se regenera idéntico al ejecutar EvidenceLab sobre la colección original (hash de artículo, archivo, ubicación y texto).

| ID | Archivo | Ubicación |
|---|---|---|
| <a id="src_00769a57fbe5fd856221632a0319cb2f59e5b32aaf179e03fdc025be9b5b55ef"></a>`src_00769a57fbe5…` | `README.md` | line:9 |
| <a id="src_1cf23a2616b4fc3efa045778dc2fcea8cff727b49bea990d7931a69441110cdd"></a>`src_1cf23a2616b4…` | `data/figure_1b_diabetes_incidence_counts.csv` | line:1; cells:A1:D1 |
| <a id="src_3903536d44051f9e2bfa062872eee09d3db48b9659d080d081dd6bccdfc93d26"></a>`src_3903536d4405…` | `README.md` | line:8 |
| <a id="src_4dc2c0857de80a9495a92ae226480219d617f42f1a844fbe154f09b778416a33"></a>`src_4dc2c0857de8…` | `paper.pdf` | page:10 |
| <a id="src_62511539fa7755d866a94e0abf3cd0c27edf5bfc88b416538662b267f309d96d"></a>`src_62511539fa77…` | `paper.pdf` | page:2 |
| <a id="src_6bfc96fe274dae137d5b0ebe54454d4577fe2e70159661bc2e1b038daf6530fb"></a>`src_6bfc96fe274d…` | `data/table_3_model_discrimination.csv` | line:1; cells:A1:H1 |
| <a id="src_7be7fc2c3e7455e67735900a6c028bc35f275e93dda6576163c1cd3b981c3f1d"></a>`src_7be7fc2c3e74…` | `README.md` | line:3 |
| <a id="src_8a6cdf4fa51ba3be84bd74639a99c34c3fa380fbaaa456554b5a3704e02d8bde"></a>`src_8a6cdf4fa51b…` | `data/table_3_model_discrimination.csv` | line:2; cells:A2:H2 |
| <a id="src_9b499c61df41c99743526902747762989a8bbc3ac85b8dd0bdb9a9e00b305466"></a>`src_9b499c61df41…` | `data/table_3_model_discrimination.csv` | line:4; cells:A4:H4 |
| <a id="src_a6e1a448ca5b0714d2f00713ec27c81d28346438ed59651b05e8306028df924a"></a>`src_a6e1a448ca5b…` | `data/figure_1b_diabetes_incidence_counts.csv` | line:2; cells:A2:D2 |
| <a id="src_c93c1f6bef6ba592d7ac3f6bb17c2331a2458d4bfe47be9fbed293d9f325066f"></a>`src_c93c1f6bef6b…` | `data/figure_1b_diabetes_incidence_counts.csv` | line:4; cells:A4:D4 |
| <a id="src_d31280e4e242ba486d779769cf0aea76ed7676196e760acb6af095f8e19077e3"></a>`src_d31280e4e242…` | `data/figure_1b_diabetes_incidence_counts.csv` | line:3; cells:A3:D3 |
| <a id="src_e5937fd1709aa78a2c5a2bc67b42f460b1409ab4fcff73ed033aa5f59609c1cb"></a>`src_e5937fd1709a…` | `data/table_3_model_discrimination.csv` | line:3; cells:A3:H3 |
| <a id="src_ec1da7aad877fbb39dfc8afb4164f0f5b51644c296d7da98d8bec31f2d887898"></a>`src_ec1da7aad877…` | `paper.pdf` | page:6 |
| <a id="src_ec8e675d120e075f1d9e26c8fb877a362266a6c14ce27017da4f12f473f4c6c6"></a>`src_ec8e675d120e…` | `supplements/correction.pdf` | page:1 |
| <a id="src_f5c78fd31fb7bbf469b8c10d94ee8043693311f0ad26075899feae2856eda347"></a>`src_f5c78fd31fb7…` | `paper.pdf` | page:1 |
