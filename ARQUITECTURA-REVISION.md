# EvidenceLab — Consejo de revisión basado en evidencia

## Estado

Propuesta de arquitectura acordada a partir de la petición de Ángel del 8 de diciembre de 2026. Este consejo NO está implementado ni probado. No confundirlo con los subagentes Codex que ayudan a desarrollar el programa. Las mejoras previas de interfaz multilingüe, retórica y exportación académica quedaron parcialmente escritas tras interrupciones y requieren integración y pruebas antes de anunciarse como disponibles.

## Objetivo

Revisar afirmaciones científicas desde perspectivas complementarias, buscar activamente errores y conservar un registro verificable de acuerdos y desacuerdos. No simular credenciales profesionales ni atribuir intenciones privadas a autores.

## Especialistas

| Rol funcional | Responsabilidad | Activación |
|---|---|---|
| Métodos y dominio científico | Diseño, controles, medición, validez interna/externa, correcciones y limitaciones | Siempre; adapta criterios a la disciplina |
| Matemáticas y estadística | Denominadores, incertidumbre, tamaño del efecto, supuestos, pruebas múltiples, cálculos y reproducción posible | Según afirmaciones cuantitativas |
| Lógica y causalidad | Detectar saltos inferenciales, contradicciones, confusión entre asociación y causalidad | Siempre |
| Datos y código | Procedencia, transformaciones, filtrado, dependencias y resultados reproducidos en aislamiento | Cuando hay material computacional |
| Lengua, literatura académica y citas | Alcance de afirmaciones, traducciones, función de citas, certeza y fidelidad de paráfrasis | Siempre |
| Psicología y medición | Validez de constructos, instrumentos, selección y sesgos conductuales | Estudios donde corresponda; nunca diagnóstico o lectura de mente |
| Ética y marco jurídico | Consentimiento, privacidad, licencias y afirmaciones jurídicas con jurisdicción y fecha | Solo cuando sean pertinentes; no emitir dictamen legal |
| Adversario y adjudicador | El primero busca contraejemplos; el segundo resuelve cada objeción con evidencia | Rondas separadas, sin mayoría como criterio de verdad |

Un rol especializado es una perspectiva de análisis de un modelo, no una persona titulada. Varios agentes del mismo modelo pueden compartir errores; diversidad de prompts no equivale a independencia.

## Protocolo por afirmación

1. Registrar la afirmación literal, su alcance, idioma, ubicación y evidencia necesaria para comprobarla.
2. Asignar solo revisores pertinentes y un presupuesto de llamadas/tiempo. Evitar un debate libre indefinido.
3. Recoger revisiones iniciales independientes antes de mostrarles las opiniones de los demás.
4. Cada revisión entrega hallazgo, citas exactas, cálculo/check ID si existe, límites y posible explicación alternativa.
5. El adversario plantea objeciones concretas: cita inadecuada, denominador incorrecto, confusor, dato faltante, etc. Sin evidencia, registra una pregunta, no una acusación.
6. En una ronda de respuesta, el revisor acepta, refuta o deja abierta cada objeción; cita evidencia nueva o existente. No puede borrar su opinión previa.
7. El adjudicador produce Verified / Contradicted / Cannot be assessed y explica qué objeciones se resolvieron. Conserva desacuerdos relevantes y reduce el alcance de conclusiones cuando corresponda.
8. Validación determinista de IDs, ubicaciones, citas textuales, formatos y resultados registrados. Una cita auténtica no garantiza que respalde la conclusión.

Si una controversia impide evaluar una afirmación, usar Cannot be assessed. No exigir unanimidad artificial ni contar votos. No tomar la confianza numérica del modelo como probabilidad calibrada.

## Organización de salida

- Dossier final con todas las secciones exigidas por la competencia.
- Matriz de afirmaciones: evidencia, especialistas, resultado calculado, veredicto y alcance.
- Registro de objeciones: ID, autor funcional, afirmación afectada, evidencia, respuesta y estado abierto/resuelto.
- Registro de ejecución: modelos/versiones, llamadas, tokens, tiempos, coste estimado y operaciones realmente ejecutadas.
- Vista académica basada en APA separada del panel interactivo. Numeración de afirmaciones como lista; no numerar títulos APA.
- Citas autor-fecha solo con metadatos revisados, más referencias técnicas exactas a páginas, archivos/celdas/líneas. Nunca inventar una bibliografía para completar el formato.

Guardar argumentos verificables y decisiones concisas, no supuestas cadenas internas de pensamiento de los modelos.

## Multilingüismo y uso de citas

Separar idioma de la fuente, idioma de revisión e idioma de interfaz. Conservar siempre el pasaje original y su ubicación; etiquetar una traducción como traducción. Evaluar calidad por idioma antes de prometer soporte científico equivalente.

Clasificar la función observable de la cita: antecedente, apoyo, método, contraste o limitación; y el grado de certeza expresado. Esto no demuestra la intención psicológica del autor ni determina la verdad del resultado. Verificar la fidelidad a una obra citada requiere disponer de esa obra o reconocer que no pudo comprobarse.

## Prioridad de implementación y evaluación

Primero integrar y probar las mejoras interrumpidas. Después implementar un consejo mínimo: métodos/dominio, datos/estadística y lógica/citas, con una ronda adversarial y adjudicación. Psicología y derecho se activan según pertinencia.

Comparar el consejo con una revisión de un solo agente usando los mismos papers y presupuesto comparable: errores reales detectados, falsas acusaciones, citas correctas, abstenciones adecuadas, tiempo y coste. Si el consejo no mejora resultados medidos, simplificarlo. Añadir agentes no constituye por sí solo una mejora.

## Pendientes externos

Elegir proveedor/modelo y presupuesto; ejecutar pruebas reales sin exponer claves. La suscripción usada para desarrollar con Codex no implica que los jueces dispongan del mismo entorno: el sistema entregable debe ejecutarse con las APIs y variables de entorno documentadas.
