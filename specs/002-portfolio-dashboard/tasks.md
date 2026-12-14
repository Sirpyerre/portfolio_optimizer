---
description: "Tareas de implementación del panel de optimización de carteras"
---

# Tareas — Panel de optimización de carteras

**Entrada** `specs/002-portfolio-dashboard/`

**Prerrequisitos** [Plan](plan.md), [especificación](spec.md), [ADR](research.md), [arquitectura](architecture.md), [modelo de datos](data-model.md), [contrato de integración](contracts/dashboard-integration.md), [contrato de publicación](contracts/dashboard-release.md), [metodología](methodology.md), [validación](validation.md) y [guía de inicio](quickstart.md).

**Pruebas** Obligatorias, deterministas y aisladas de servicios externos. Escribir las pruebas de cada historia antes de su implementación. Usar la API local o respuestas controladas; la prueba HTTPS externa es evidencia independiente.

## Formato

`- [ ] T001 [P] [US1] Descripción con ruta y referencias FR/SC cuando correspondan`

`[P]` indica tareas independientes entre sí una vez cumplidas sus dependencias. Las rutas son relativas a la raíz del repositorio.

## Fase 1 — Preparación

- [ ] T001 Revisar versiones estables, pares y avisos del ADR-001 con una resolución aislada en Linux. Registrar las aprobaciones humanas aplicables de dependencias, arquitectura y seguridad en `specs/002-portfolio-dashboard/research.md` antes de incorporar las decisiones.
- [X] T002 Crear la base Astro estática con React, Tailwind, Node fijado y configuración pública tipada en `frontend/.node-version`, `frontend/package.json`, `frontend/package-lock.json`, `frontend/astro.config.mjs`, `frontend/tsconfig.json`, `frontend/src/env.d.ts` y `frontend/src/pages/index.astro`. Exponer los scripts de desarrollo y compilación y comprobar instalación limpia con `npm ci` y compilación de la base en Linux.
- [X] T003 [P] Configurar formato y lint con scripts `check` y `lint` en `frontend/package.json`, `frontend/eslint.config.mjs` y `frontend/.prettierrc.json`. Usar TypeScript estricto y verificar archivos Astro.
- [X] T004 [P] Preparar Vitest, Testing Library y Playwright con reloj, fixtures sintéticos, servidor local y navegadores fijados en `frontend/vitest.config.ts`, `frontend/playwright.config.ts` y `frontend/tests/setup.ts`. Preparar ejecución aislada y un perfil de integración con API local.

## Fase 2 — Prerrequisitos comunes

- [X] T005 [P] Probar CORS con origen permitido y rechazado, preflight y errores de aplicación en `tests/contract/test_dashboard_cors.py`. Confirmar en cada caso que la respuesta funcional respeta el OpenAPI existente. [RNF-006]
- [X] T006 [P] Implementar y probar en `frontend/scripts/check-coverage.mjs` y `frontend/tests/check-coverage.test.ts` cobertura por grupo sobre un inventario explícito por incremento que incluya archivos sin ejecutar. Integración completa comprende `client.ts`, `response.ts`, `state.ts` y `export.ts`; validación comprende `validation.ts`. Bloquear por grupos o archivos comprometidos sin medición, cero líneas ejecutables o menos de 80 % de líneas. Emitir informes de líneas y ramas por grupo y registrar limitaciones. Probar con datos sintéticos antes de incorporar los módulos. [RNF-005, SC-008]
- [X] T007 [P] Definir las capturas de solicitud y resultado y los tipos de archivo, asignación y error en `frontend/src/optimization/types.ts`. Conservar identificadores literales y vincular cada éxito a la solicitud que lo originó.
- [X] T008 [P] Preparar estilos compartidos en `frontend/src/styles/global.css` con contraste, foco, adaptación entre 320 y 1280 píxeles CSS y jerarquía de unidades y valores. [RNF-003]
- [X] T009 Implementar el CORS requerido por T005 en `src/portfolio_optimizer/infrastructure/config.py` y `src/portfolio_optimizer/api/main.py` si la candidata aún carece del control. Usar `CORS_ALLOWED_ORIGINS`, permitir orígenes exactos, omitir credenciales y conservar esquemas y códigos. [RNF-006]
- [x] T010 Conectar Vitest, Playwright local, formato, lint y tipos en `.github/workflows/ci.yml`. Activar el control de cobertura con los módulos comprometidos al cerrar cada incremento: `client.ts`, `state.ts` y `validation.ts` con US2, `response.ts` con US3 y `export.ts` con US5. Exigir el inventario completo al integrar la entrega y en publicación. Conservar los seis grupos backend y publicar los informes de cobertura. T010 se prueba primero con el comprobador aislado de T006. [RNF-005, SC-008]

## Fase 3 — Historia de usuario 1 · Cargar retornos históricos (P1)

**Objetivo** Seleccionar y gestionar un CSV con ayuda y ejemplo en español.

**Prueba independiente** Descargar el ejemplo sin API, seleccionarlo por teclado y arrastrarlo, constatar nombre y tamaño, reemplazarlo y retirarlo para volver al estado inicial. [AC-001, AC-002]

### Pruebas de la historia

- [X] T011 [P] [US1] Probar selector, arrastre, reemplazo, retiro, etiquetas y ausencia de envíos al seleccionar en `frontend/tests/upload-field.test.tsx`. [FR-001, RNF-003]
- [X] T012 [P] [US1] Verificar en `frontend/tests/dashboard.spec.ts` que se descarga el CSV sintético de 12 activos, se conserva su estructura y la ayuda explica UTF-8, fechas ISO, encabezados y retornos en decimales. [AC-002]

### Implementación de la historia

- [X] T013 [P] [US1] Implementar el control de archivo accesible y el nombre y tamaño visibles en `frontend/src/components/UploadField.tsx`. El archivo queda en memoria y se entrega al panel como `File` original. [FR-001, RNF-001]
- [X] T014 [P] [US1] Copiar de forma reproducible `tests/fixtures/assessment_like_returns.csv` a `frontend/public/examples/assessment_like_returns.csv` con `frontend/scripts/prepare-example.mjs` integrado en los comandos de desarrollo y compilación de `frontend/package.json`. Mostrar descarga y ayuda de formato en `frontend/src/components/FileHelp.tsx`. [FR-001]
- [X] T015 [US1] Montar la isla `frontend/src/components/Dashboard.tsx` en `frontend/src/pages/index.astro`, integrar alta y baja de selección y ejecutar T011–T012. [AC-001, AC-002]

## Fase 4 — Historia de usuario 2 · Configurar y ejecutar (P1)

**Objetivo** Enviar el archivo original con los parámetros correctos y un solo intento pendiente.

**Prueba independiente** Proveer un CSV por fixture, capturar el multipart con los valores iniciales y repetir con configuración editada. Comprobar envío único y aviso orientativo con seis activos al 15 %. [AC-003, AC-004]

### Pruebas de la historia

- [X] T016 [P] [US2] Cubrir en `frontend/tests/optimization.test.ts` riesgo cero y superior a uno, parámetros no finitos o ausentes, límites del tope, conversión 15 % a 0.15, comparación decimal exacta, encabezados entrecomillados y recuento desconocido. [FR-002–FR-004]
- [X] T017 [P] [US2] Capturar los tres campos multipart, ausencia de credenciales, URL y archivo intacto, y probar doble activación y captura de parámetros con editado durante espera en `frontend/tests/optimization.test.ts` y `frontend/tests/dashboard.spec.ts`. [FR-004, AC-003]

### Implementación de la historia

- [X] T018 [P] [US2] Implementar validación local, conversión y aviso por concentración con lectura acotada y orientativa del encabezado en `frontend/src/optimization/validation.ts`. [FR-002, FR-003]
- [X] T019 [P] [US2] Implementar POST multipart y soporte de aborto en `frontend/src/optimization/client.ts` conforme al contrato de integración. [FR-004]
- [X] T020 [US2] Añadir los campos y sus ayudas en `frontend/src/components/OptimizationForm.tsx`. Incluir límite de volatilidad anualizada en decimal con 1.0, tope porcentual de 15 % y acción «Optimizar portafolio». [FR-002–FR-004]
- [X] T021 [US2] Coordinar captura inmutable e intento único en `frontend/src/optimization/state.ts` e integrar el formulario con el archivo en `frontend/src/components/Dashboard.tsx`. Ejecutar T016–T017. [AC-003, AC-004, SC-002]

## Fase 5 — Historia de usuario 3 · Visualizar resultados (P1)

**Objetivo** Mostrar la asignación fiel a la respuesta y la configuración original.

**Prueba independiente** Inyectar un éxito contractual con peso cero, peso en el tope, empate e identificadores especiales. Comparar gráficos, tabla y total con el mapa de pesos y cambiar controles para verificar el resultado anterior. [AC-005–AC-007]

### Pruebas de la historia

- [X] T022 [P] [US3] Probar el contrato de éxito, estructura inválida, pesos no finitos e identificadores especiales en `frontend/tests/optimization.test.ts`. [FR-005, RNF-002]
- [X] T023 [P] [US3] Verificar datos de ambos gráficos, orden estable, alternativa textual y tabla de todos los activos en `frontend/tests/optimization.test.ts` y `frontend/tests/dashboard.spec.ts`. Incluir pesos cercanos a cero, tolerancia de 1e-9 y sumas con pesos originales. [FR-005–FR-007, RNF-004]
- [X] T024 [P] [US3] Probar el resultado anterior al reemplazar un archivo por otro del mismo nombre, editar durante una solicitud y recibir un error posterior en `frontend/tests/optimization.test.ts` y `frontend/tests/dashboard.spec.ts`. [AC-007]

### Implementación de la historia

- [X] T025 [P] [US3] Decodificar HTTP 200 validando el mapa y conservar cuerpo original y pesos finitos en `frontend/src/optimization/response.ts`. [FR-005]
- [X] T026 [P] [US3] Derivar orden, porcentajes, suma y cumplimiento informativo en `frontend/src/optimization/allocation-view.ts` y presentar resumen, tabla y metodología en `frontend/src/components/Results.tsx`. Cerrar con los activos de mayor peso y sus porcentajes, incluidos empates visibles en el corte, y el conteo de pesos cero cuando corresponda. [FR-005–FR-007]
- [X] T027 [US3] Implementar dona con pesos positivos y barras con todos los activos y referencia del tope enviado en `frontend/src/components/AllocationCharts.tsx`. Cargar ECharts tras el éxito, ofrecer etiquetas emergentes sin HTML y acceso equivalente por teclado y texto. [FR-005, RNF-003]
- [X] T028 [US3] Integrar resultado, contexto congelado y etiqueta de resultado anterior en `frontend/src/optimization/state.ts` y `frontend/src/components/Dashboard.tsx`. Ejecutar T022–T024. [AC-005–AC-007, SC-003]

## Fase 6 — Historia de usuario 4 · Entender espera y errores (P1)

**Objetivo** Comunicar la espera, orientar correcciones y permitir reintentos seguros.

**Prueba independiente** Usar reloj controlado para aviso a cinco segundos y vencimiento. Simular errores contractuales, respuesta de plataforma, fallo de red y respuesta malformada. Comprobar anuncio en español y reintento manual. [AC-008–AC-010]

### Pruebas de la historia

- [X] T029 [P] [US4] Cubrir en `frontend/tests/optimization.test.ts` todos los códigos contractuales, 502/504, respuestas de plataforma, fallos de comunicación y contenido externo tratado como texto. [FR-008, RNF-002]
- [X] T030 [P] [US4] Verificar errores de campos, anuncio a cinco segundos, vencimiento configurable de 90 s para Render, cancelación, conservación del último éxito y reintento manual en `frontend/tests/dashboard.spec.ts`. [FR-008, AC-008–AC-010]

### Implementación de la historia

- [X] T031 [P] [US4] Clasificar errores y proporcionar instrucciones seguras en español en `frontend/src/optimization/response.ts`. Distinguir límites de entrada, agotamiento de ejecución, fallo numérico, red y respuesta inválida. [FR-008]
- [X] T032 [P] [US4] Implementar anuncios accesibles y acciones de corrección en `frontend/src/components/RequestStatus.tsx`, con posible arranque tras cinco segundos y sin progreso inventado. [FR-008, RNF-003]
- [X] T033 [US4] Integrar plazos, cancelación y recuperación manual en `frontend/src/optimization/client.ts`, `frontend/src/optimization/state.ts` y `frontend/src/components/Dashboard.tsx`. Descartar finalizaciones obsoletas. Ejecutar T029–T030. [AC-008–AC-010]

## Fase 7 — Historia de usuario 5 · Exportar resultados (P2)

**Objetivo** Descargar JSON y CSV fieles al éxito seleccionado.

**Prueba independiente** Inyectar un éxito con ceros, precisión extensa, comas y comillas. Abrir ambas descargas y cotejar datos y contexto tras editar los controles. [AC-011]

### Pruebas de la historia

- [x] T034 [P] [US5] Cotejar JSON original y CSV con un lector independiente, probar identificadores especiales, precisión decimal, pesos cero y resultado anterior en `frontend/tests/export.test.ts` y `frontend/tests/downloads.spec.ts`. [FR-009, SC-004]

### Implementación de la historia

- [x] T035 [US5] Serializar el cuerpo JSON original y CSV UTF-8 con «Activo» y «Peso» en `frontend/src/optimization/export.ts`. Preservar la representación numérica requerida por el contrato de exportación y aplicar escape CSV sin cambiar el identificador. [FR-009]
- [x] T036 [US5] Integrar descargas explícitas, revocación de URL de objeto, contexto previo y aviso de importación de «Activo» como texto en `frontend/src/components/ResultDownloads.tsx` y `frontend/src/components/Results.tsx`. Ejecutar T034. [AC-011]

## Fase 8 — Historia de usuario 6 · Acceder a documentación técnica (P2)

**Objetivo** Hacer visibles y operables los enlaces a API y repositorio.

**Prueba independiente** Abrir el panel sin archivo, navegar con teclado y verificar los destinos configurados. Confirmar sus URL públicas durante publicación. [AC-012]

### Pruebas de la historia

- [x] T037 [P] [US6] Comprobar nombre accesible, activación por teclado y destinos esperados sin depender de red externa en `frontend/tests/documentation.spec.ts`. [FR-010, RNF-003]

### Implementación de la historia

- [x] T038 [US6] Validar configuración pública y publicar los enlaces a `/docs` y al repositorio en `frontend/src/config/public.ts` y `frontend/src/components/TechnicalLinks.astro`. Montar en `frontend/src/pages/index.astro` y ejecutar T037. [AC-012]

## Fase final — Verificación y publicación

- [ ] T039 [P] Completar el recorrido Playwright con API local en `frontend/tests/dashboard.spec.ts`. Observar a un evaluador durante la descarga, carga y optimización, registrar ayuda y descontar solo la espera de la API al comprobar la meta de dos minutos. Verificar 320 y 1280 píxeles CSS, teclado, foco, contraste y lector de pantalla. Registrar resultados en `specs/002-portfolio-dashboard/release-validation.md`. [SC-001, SC-002, SC-003, SC-004, SC-005]
- [x] T040 [P] Verificar privacidad, texto no confiable, destinos de red y ausencia de almacenamiento del cliente en `frontend/tests/privacy.spec.ts`. Ejecutar regresiones del backend, incluidas matemáticas analíticas, riesgo cero, propiedades, concurrencia, límites y limpieza temporal cuando aplique, con `tests/unit/`, `tests/contract/` y `tests/integration/`. [SC-006, SC-008]
- [ ] T041 [P] Añadir escaneo de dependencias, secretos e imágenes en `.github/workflows/ci.yml`. Verificar que los controles aplicables, incluidos el escaneo de la imagen de la API candidata y su ejecución no root, produzcan evidencia trazable y fallen ante hallazgos altos o críticos salvo excepción aprobada vigente. [RNF-006]
- [ ] T042 [P] Medir CPU, latencia caliente, memoria total y recuperación al alcanzar límites con `scripts/benchmark_api.py` y `frontend/tests/performance.spec.ts`, usando las cargas y presupuestos de `specs/002-portfolio-dashboard/validation.md`. Registrar la revisión, resultados y disponibilidad del CSV completo en `specs/002-portfolio-dashboard/performance-results.md`. [RNF-002]
- [ ] T043 [P] Probar con entradas simuladas, sin secretos ni red, el contrato de publicación en `frontend/tests/dashboard-release.test.ts`. Cubrir éxito, rama ordinaria, etiqueta sin aprobar o movida, CI fallido o cancelado, evidencia ausente o de otro SHA, digest diferente, concurrencia, reintento y fallo posterior. Demostrar que los casos negativos previos a promoción no invocan producción. [RNF-006, SC-008]
- [x] T044 [P] Generar la CSP en `frontend/dist/_headers` mediante `frontend/scripts/prepare-headers.mjs` después de compilar, con hashes de los elementos en línea del HTML final. Usar el origen autorizado de la API para conexiones y verificar en `frontend/tests/security-headers.spec.ts` que se bloqueen otros destinos y funcionen estilos y gráficos. [RNF-002, RNF-006, SC-006]
- [ ] T045 [P] Aprovisionar Pages Direct Upload con `main` para producción y alias fijo `candidate`; proteger `dashboard-v*` con creación restringida y reglas separadas contra mutación. Registrar controles, variables públicas, token limitado al despliegue y orígenes CORS exactos en `specs/002-portfolio-dashboard/quickstart.md` y `docs/deployment.md`. Confirmar decisiones de arquitectura, dependencias y seguridad. [RNF-006, SC-008]

- [ ] T046 Verificar capacidad y arranque HTTPS de la API candidata, incluidos salud, CORS y éxito del ejemplo. Elegir Render o Cloud Run según T042 y registrar URL y evidencia en `specs/002-portfolio-dashboard/performance-results.md` y `docs/deployment.md`. [SC-006, SC-007]
- [ ] T047 Implementar `.github/workflows/dashboard-release.yml` y `frontend/scripts/verify-release.mjs` para validar la etiqueta y el SHA elegible, ejecutar CI completo, compilar una vez y registrar manifiesto y SHA-256. Serializar ejecuciones de publicación y limitar el acceso al token. Verificar el digest al recuperar el paquete. [RNF-006, SC-008]
- [ ] T048 Implementar la vista previa y promoción en `.github/workflows/dashboard-release.yml` y `frontend/scripts/verify-release.mjs`. Subir la candidata a Pages, verificar por HTTPS revisión, CSP, salud, CORS, enlace de documentación, repositorio y optimización del ejemplo, y guardar evidencia ligada a etiqueta, ejecución, SHA y digest. Promover automáticamente los mismos archivos solo con toda la evidencia válida y la etiqueta vigente. Ejecutar T043 y probar idempotencia y reversión. [SC-007, SC-008]
- [ ] T049 Repetir el control constitucional de la revisión candidata y registrar en `specs/002-portfolio-dashboard/release-validation.md` las aprobaciones, la trazabilidad FR/AC/SC, mediciones por componente, escaneos, accesibilidad, idioma y pruebas del bloqueo. Confirmar que los controles exigidos para promover quedan enlazados a la revisión exacta. [SC-008]
- [ ] T050 Con la etiqueta creada por el responsable autorizado, comprobar el resultado de la publicación automática de `.github/workflows/dashboard-release.yml`. Desde una red externa, verificar revisión, HTTPS, salud, enlaces y éxito del ejemplo. Registrar identificadores de ambos despliegues en `specs/002-portfolio-dashboard/release-validation.md`; si falla la comprobación posterior, restaurar el despliegue aprobado anterior y verificarlo. [SC-007, SC-008]

## Dependencias y orden de ejecución

- T001 → T002 → T003/T004. Tras ello, ejecutar en paralelo T005–T008. T009 depende de T005. T010 requiere T003, T004 y T006.
- US1 y US2 comparten la isla. US2 puede desarrollar pruebas, validación y transporte con archivos de prueba mientras se completa US1. T021 espera la integración de archivo T015.
- US3 usa una respuesta de prueba sin backend real. T028 espera la coordinación de US2. US4 puede escribir pruebas y preparar el componente de avisos en paralelo con US3. T031 espera T025 y T033 espera T028, T031 y T032.
- US5 consume el resultado validado de US3. US6 se puede probar e implementar con configuración de prueba desde la base estática. Serializar sus ediciones de `index.astro` con T015.
- T039–T045 pueden avanzar en paralelo cuando estén listos sus incrementos y revisiones previas. T041 modifica CI después de T010. T046 requiere T042 y T045. T047 requiere T041, T043, T044, T045 y T046. T048 se completa después de T047 para evitar escrituras simultáneas sobre el workflow. T049 requiere T039–T048. T050 requiere T049, una etiqueta aprobada y un destino autorizado. Verificar cada historia con sus pruebas antes de cerrarla.

### Ejemplos de ejecución paralela

| Historia | Tareas independientes una vez listas sus bases |
|----------|-----------------------------------------------|
| US1 | T011 y T012 preparan las pruebas. T013 y T014 implementan selector y ejemplo en rutas distintas. |
| US2 | T016 y T017 preparan validación y contrato. T018 y T019 pueden avanzar independientemente. |
| US3 | T022–T024 cubren contrato, datos visuales y contexto. T025 y T026 pueden avanzar con datos controlados. |
| US4 | T029 y T030 cubren protocolo e interacción. T031 y T032 modifican rutas distintas. |
| US5 | T034 puede avanzar junto con T037 mientras se termina la integración de resultados. |
| US6 | T037 es independiente del flujo de optimización y puede avanzar junto con T034. |

## Avance del MVP

US1–US4 verificadas localmente. La instalación limpia, el chequeo de tipos, la compilación estática y las pruebas frontend pasaron en Linux con Node 24.24.0. Pasaron 35 pruebas frontend, 3 pruebas Playwright con Chromium y 78 pruebas backend. El ejemplo de 12 activos se descargó y optimizó contra la API local, con envío por teclado. También se verificaron el aviso de concentración, la espera, el bloqueo de intentos simultáneos y el reintento. Cobertura MVP: integración 39/39 líneas y validación 47/48. Los seis grupos críticos del backend superaron el umbral.

La configuración de CI del MVP está en `.github/workflows/ci.yml`. T010 incluye `export.ts` y verifica el inventario completo en local. T001 conserva pendiente la aprobación humana formal de las decisiones mayores. La [evidencia local](release-validation.md) y las [mediciones](performance-results.md) detallan qué comprobaciones requieren una candidata y qué queda pendiente.

## Estrategia de implementación

- **Primer incremento** US1 y US2 habilitan el envío verificable. El primer MVP utilizable completa US1–US4 para cargar, configurar, optimizar, interpretar los pesos y recuperarse ante errores.
- **Entrega del alcance** Añadir US5 y US6 y cerrar los ocho criterios SC con la evidencia de la fase final. Mantener el contrato de pesos y el motor existente como referencia durante toda la ejecución.
