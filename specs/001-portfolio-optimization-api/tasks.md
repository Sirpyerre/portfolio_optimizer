---
description: "Tareas de implementación y validación de la API de optimización de carteras"
---

# Tareas — API de optimización de carteras

**Entrada** [Especificación](spec.md), [plan](plan.md), [investigación](research.md),
[modelo de datos](data-model.md), [contrato OpenAPI](contracts/openapi.json) y [guía de validación](quickstart.md).

**Pruebas** Obligatorias, deterministas y sin red externa. La prueba sobre la URL
pública se ejecuta por separado. Las rutas de cada tarea son relativas a la raíz del proyecto.

## Formato

`- [ ] T001 [P] [US1] Acción verificable con ruta de archivo`

`[P]` permite ejecución concurrente una vez satisfechos los prerrequisitos indicados.
`[USn]` corresponde a `US-00n` de la especificación. La **prueba independiente**
de cada historia indica cómo verificarla sin ejecutar las pruebas de las otras.

## Fase 1 — Preparación

- [ ] T001 Obtener aprobación explícita del propietario para fórmulas y tolerancias, arquitectura, tratamiento de entradas, controles de ejecución y dependencias mayores. Incluir el límite de volatilidad anualizada, la formulación cónica, las cotas de optimalidad e inviabilidad y la respuesta mínima acordada. Registrar fecha, decisión, evidencia y condiciones en `specs/001-portfolio-optimization-api/research.md` según los principios VII y XI.
- [ ] T002 Inicializar Python 3.14.11 y el paquete `portfolio_optimizer` en `.python-version`, `pyproject.toml` y `src/portfolio_optimizer/__init__.py`. Verificar soporte y compatibilidad de los candidatos, incluido Clarabel 0.11.1 con SciPy y CPython 3.14, resolver `uv.lock` y comprobar `uv sync --locked`.
- [ ] T003 Configurar Ruff, mypy, pytest y coverage.py en `pyproject.toml`. Incluir todas las líneas ejecutables del paquete y medir ramas según RNF-003.
- [ ] T004 [P] Preparar datos sintéticos deterministas de 12 activos y el ejemplo analítico de dos activos en `tests/fixtures/assessment_like_returns.csv` y `tests/fixtures/two_asset_returns.csv`. Preservar el CSV completo de evaluación fuera del repositorio y documentar su uso local en `specs/001-portfolio-optimization-api/quickstart.md`.

## Fase 2 — Prerrequisitos comunes

- [ ] T005 [P] Definir límites externos, plazos, puerto y concurrencia en `src/portfolio_optimizer/infrastructure/config.py`. Validar la configuración al iniciar y mantener los valores D-04 como defaults.
- [ ] T006 [P] Definir errores de aplicación en `src/portfolio_optimizer/application/errors.py` y su traducción HTTP en `src/portfolio_optimizer/api/errors.py`, con mensajes correctivos en español conforme a FR-008.
- [ ] T007 [P] Configurar en `scripts/check_critical_coverage.py` el análisis de seis grupos del plan. Fallar si falta una fuente esperada en el informe o si un grupo tiene menos de 80 % de líneas. Publicar resultados de líneas y ramas y verificar el comportamiento del control en `tests/unit/test_critical_coverage.py` (AC-014).
- [ ] T008 Integrar formato, lint, tipos, suite, cobertura y auditoría del lockfile en `.github/workflows/ci.yml`. Conservar los informes y bloquear la publicación ante fallos o hallazgos altos/críticos sin excepción aprobada y vigente (SC-008, SC-010).
- [ ] T009 [P] Definir esquemas de solicitud y respuesta estricta con solo `optimal_portfolio` en `src/portfolio_optimizer/api/schemas.py`, alineados con `specs/001-portfolio-optimization-api/contracts/openapi.json` y `specs/001-portfolio-optimization-api/data-model.md`.

## Fase 3 — US-001 · Optimizar una cartera (P1)

**Objetivo** Obtener una asignación para un CSV válido de 12 activos.

**Prueba independiente** Enviar la muestra de 12 activos con `risk_level=1.0` y `max_weight=0.15`.
Esperar HTTP 200 y solo `optimal_portfolio`. Recalcular volatilidad con los pesos
y el CSV, y verificar suma, tope por activo y límite de volatilidad.
Verificar que una variante con encabezado de fecha vacío, filas desordenadas,
ceros y notación científica conserva los datos válidos (AC-001, AC-002).

- [ ] T010 [P] [US1] Escribir pruebas deterministas de orden, descarte inicial, fechas con saltos, notación científica, ceros e identificadores con espacios en `tests/unit/test_preprocessing.py` (AC-002, SC-002).
- [ ] T011 [P] [US1] Escribir la prueba HTTP de la carga de 12 activos y la respuesta exacta con solo `optimal_portfolio`, verificando los pesos y su volatilidad, en `tests/contract/test_optimization_success.py`, usando la muestra sintética local y el endpoint multipart (AC-001, SC-001).
- [ ] T012 [US1] Implementar decodificación, encabezados, retornos finitos y muestra común en `src/portfolio_optimizer/application/preprocessing.py` conforme a D-03 y FR-002–FR-004.
- [ ] T013 [P] [US1] Implementar media y covarianza muestral anualizadas y factor de riesgo G con QR reducida, sin truncamiento, comprobaciones de dimensión, finitud, simetría y PSD, y recálculo de métricas en `src/portfolio_optimizer/domain/finance.py` (RM-001, RM-002, RM-005).
- [ ] T014 [US1] Implementar validación decimal de límites, factibilidad previa e inspección de pesos en `src/portfolio_optimizer/domain/constraints.py`. Implementar maximización del retorno con Clarabel, cono de volatilidad para L>0, igualdad Gw=0 para L=0 y caso uniforme con verificación del riesgo, según D-02 en `src/portfolio_optimizer/domain/optimization.py`. Exigir terminación válida, factibilidad en unidades originales y brecha primal-dual aceptable antes de devolver pesos. Verificar la cota separadora antes de clasificar un límite de riesgo como inviable (RM-003, RM-004, RM-006).
- [ ] T015 [US1] Orquestar el cálculo en `src/portfolio_optimizer/application/optimize.py` e integrar `POST /optimize-portfolio` en `src/portfolio_optimizer/api/routes.py` y `src/portfolio_optimizer/api/main.py`. Implementar desde el primer flujo HTTP la ingesta multipart acotada en memoria en `src/portfolio_optimizer/api/multipart.py`, validación en `src/portfolio_optimizer/application/validation.py` y ejecución aislada en `src/portfolio_optimizer/infrastructure/execution.py`. Pasar T010 y T011 sin persistir cargas (FR-001, FR-006, FR-007, RNF-001, RNF-002).

## Fase 4 — US-003 · Limitar la concentración (P1)

**Objetivo** Aplicar el tope original y rechazar inviabilidad antes del solver.

**Prueba independiente** Enviar cinco activos con tope 0.15 y comprobar que el solver
no se invoca. Enviar cuatro activos con tope 0.25 y exigir cuatro pesos de 0.25.
Cubrir el tope 1 y parámetros fuera de dominio (AC-005, AC-006).

- [ ] T016 [P] [US3] Probar tope 1, valor cero, valor mayor que 1, no finitos, igualdad exacta y decimal inmediatamente inferior a la frontera en `tests/unit/test_constraints.py` (AC-006, SC-004).
- [ ] T017 [P] [US3] Probar rechazo HTTP 422 con `infeasible_constraints` antes de acceder al ejecutor y resolución uniforme en el límite cuando el riesgo lo permite en `tests/integration/test_concentration.py` (AC-005, AC-006).
- [ ] T018 [US3] Completar la integración de las restricciones y su traducción de errores en `src/portfolio_optimizer/application/optimize.py` y `src/portfolio_optimizer/api/errors.py`. Comprobar el peso tope solicitado, el presupuesto y el límite de volatilidad incluso cuando la cartera uniforme es la única candidata (FR-005, RM-004).

## Fase 5 — US-004 · Recibir errores corregibles (P1)

**Objetivo** Rechazar determinísticamente entradas inválidas o fuera de límites.

**Prueba independiente** Ejecutar un caso por categoría de FR-008 y verificar estado
HTTP, código estable, mensaje en español y ausencia de pesos, trazas y datos del CSV.
Forzar el agotamiento de tiempo y comprobar que no queda trabajo activo (AC-007–AC-009).

- [ ] T019 [P] [US4] Escribir pruebas parametrizadas por categoría de FR-008, precedencia D-03 y ejemplos del contrato en `tests/contract/test_optimization_errors.py`. Incluir campos duplicados, formatos no admitidos, CSV malformado, fechas o activos repetidos, observaciones insuficientes, límite de volatilidad negativo o no finito y `NaN` incluso en toda la primera fila (AC-007, SC-005).
- [ ] T020 [P] [US4] Probar límites de cuerpo con y sin Content-Length, tamaño de archivo, filas, activos, plazos, liberación del proceso y ausencia de persistencia o datos sensibles en respuestas y logs, en `tests/integration/test_resource_limits.py` y `tests/integration/test_upload_privacy.py` (AC-008, AC-009).
- [ ] T021 [US4] Completar precedencia de errores, validaciones multipart y CSV y respuestas seguras en `src/portfolio_optimizer/api/multipart.py`, `src/portfolio_optimizer/api/errors.py`, `src/portfolio_optimizer/application/validation.py` y `src/portfolio_optimizer/application/preprocessing.py` hasta pasar T019.
- [ ] T022 [US4] Verificar y ajustar plazos de recepción y trabajo, terminación y recolección del proceso, control de capacidad y señales operativas sin datos sensibles en `src/portfolio_optimizer/infrastructure/execution.py` y `src/portfolio_optimizer/api/routes.py` hasta pasar T020.

## Fase 6 — US-006 · Verificar la corrección matemática (P1)

**Objetivo** Demostrar que la asignación resuelve el problema declarado.

**Prueba independiente** Comparar con óptimos calculados por separado en casos de
covarianza singular, varianza cero, fronteras y empates. Forzar terminación inválida y
resultado incoherente. Repetir solicitudes equivalentes y verificar la cobertura
individual (AC-012–AC-015).

- [ ] T023 [P] [US6] Probar estimadores, varianza casi cero, precisión de salida, matrices singulares y resultados no finitos contra cálculos independientes en `tests/unit/test_finance.py` (RM-001, RM-002, RM-005, AC-012).
- [ ] T024 [P] [US6] Probar en `tests/unit/test_optimization.py` óptimos analíticos, volatilidad cero, pesos en límites, óptimos múltiples, cotas primal-dual y fallos de terminación. Incluir certificados inválidos o inconclusos y comprobar que no se clasifican como inviabilidad. Repetir solicitudes equivalentes en `tests/integration/test_reproducibility.py` (AC-012, AC-013, AC-015, SC-007).
- [ ] T025 [US6] Cerrar discrepancias de tolerancias, política para residuos, cálculo del objetivo y verificación independiente en `src/portfolio_optimizer/domain/finance.py` y `src/portfolio_optimizer/domain/optimization.py`. Documentar cualquier ajuste justificado y obtener aprobación en `specs/001-portfolio-optimization-api/research.md` (D-02, RM-006, RM-007).
- [ ] T026 [US6] Confirmar cobertura individual de seis grupos y publicación de ramas con `scripts/check_critical_coverage.py` y `.github/workflows/ci.yml`. Verificar que una medición ausente o inferior al umbral bloquea CI (AC-014, SC-008).

## Fase 7 — US-007 · Acceder al servicio desplegado (P1)

**Objetivo** Permitir evaluación sin instalación y verificar la revisión pública.

**Prueba independiente** Desde una red externa consultar salud y OpenAPI por HTTPS,
probar el flujo interactivo con teclado y enviar el CSV completo sin credenciales.
Verificar los límites y el estado de los controles de la candidata (AC-016–AC-019).

- [ ] T027 [P] [US7] Probar salud ligera y equivalencia del esquema publicado con el OpenAPI versionado en `tests/contract/test_service_discovery.py` (FR-009, FR-010, AC-017).
- [ ] T028 [US7] Implementar `GET /health`, `/openapi.json` y `/docs` en `src/portfolio_optimizer/api/routes.py` y `src/portfolio_optimizer/api/main.py`. Verificar que la documentación en español corresponde al contrato y permite ejecutar la carga con teclado (RNF-004).
- [ ] T029 [P] [US7] Preparar la imagen OCI Linux amd64 no root en `Dockerfile` y `.dockerignore`, fijar la base por digest y excluir caches, archivos privados y datasets del contexto de construcción.
- [ ] T030 [US7] Preparar controles de imagen, publicación reproducible y configuración de Cloud Run según D-04 en `.github/workflows/release.yml`. Documentar permisos, TLS, cuota de instancias, arranque en frío, salud y procedimiento de reversión en `docs/deployment.md`. Supeditar el despliegue real a T037–T039.

## Fase 8 — US-002 · Limitar el riesgo (P2)

**Objetivo** Maximizar el retorno esperado bajo el tope de volatilidad anualizada.

**Prueba independiente** Usar los casos analíticos de D-02 con tope activo, riesgo
cero factible e inviabilidad por riesgo. Verificar la cota y el retorno máximo
esperado. Al ampliar el tope en los mismos datos, el retorno óptimo no disminuye
dentro de la tolerancia (AC-003, AC-004).

- [ ] T031 [P] [US2] Preparar el caso analítico de D-02 en `tests/fixtures/risk_tradeoff_returns.csv`. Probar el óptimo con límite activo, la monotonía del retorno al ampliar el límite, el cero factible con la muestra de retornos opuestos y el 422 por inviabilidad comprobada en `tests/integration/test_risk_limit.py` (AC-003, AC-004, SC-003).
- [ ] T032 [US2] Verificar el cumplimiento del límite de riesgo y la certificación de inviabilidad de D-02 en `src/portfolio_optimizer/domain/optimization.py`, `src/portfolio_optimizer/application/validation.py` y `src/portfolio_optimizer/api/errors.py`. Tratar una certificación inconclusa como error de optimización y documentar unidades y tolerancias en `docs/methodology.md` (FR-006, FR-008, RM-003, RM-007).

## Fase 9 — US-005 · Interpretar la asignación (P2)

**Objetivo** Entregar todos los pesos por ticker y documentar sus unidades y limitaciones.

**Prueba independiente** Usar una muestra con un activo de peso cero y exigir que el
único campo raíz sea `optimal_portfolio` con todos los activos. Recalcular métricas
a partir de los pesos y los retornos. Consultar unidades, limitaciones de muestra
pequeña y carácter estimado de los resultados en la documentación (AC-010, AC-011).

- [ ] T033 [P] [US5] Probar la forma exacta del JSON, el activo de peso cero y el recálculo independiente de retorno y volatilidad con los pesos serializados en `tests/contract/test_optimization_metrics.py` (AC-010, SC-006).
- [ ] T034 [US5] Serializar únicamente `optimal_portfolio` con el identificador original y el peso decimal sin redondeos de presentación en `src/portfolio_optimizer/application/optimize.py` y `src/portfolio_optimizer/api/schemas.py`. Verificar internamente métricas, objetivo, restricciones y consistencia con los pesos publicados (FR-007, RM-005, RM-006).
- [ ] T035 [US5] Verificar que `docs/methodology.md` y `specs/001-portfolio-optimization-api/contracts/openapi.json` reflejan fórmulas, unidades, límites estadísticos, el carácter estimado de las métricas y el ejemplo de éxito mínimo (FR-010, AC-011).

## Fase final — Verificación y publicación

- [ ] T036 [P] Consolidar en español requisitos locales, ejecución y validación en `README.md` y `specs/001-portfolio-optimization-api/quickstart.md`. Verificar los comandos en un entorno limpio y comprobar la política de idioma de las superficies modificadas.
- [ ] T037 [P] Medir tiempo y memoria en el contenedor con `scripts/benchmark_api.py` según D-04/D-05. Verificar p95 de 2 s para 20 cargas calientes de 12 activos por 550 filas, pico de 384 MiB y manejo de excesos. Registrar entorno, revisión y resultados en `docs/release-validation.md` (AC-008, AC-018, SC-010).
- [ ] T038 Registrar resultados de CI, auditorías del lockfile e imagen, aprobaciones y trazabilidad AC/SC en `docs/release-validation.md`. Comprobar disponibilidad del CSV completo y permisos del proyecto Cloud Run antes de publicar (AC-019). Registrar cualquier bloqueo con su evidencia.
- [ ] T039 Publicar la candidata de `v0.0.1` por digest mediante `.github/workflows/release.yml` tras satisfacer los controles aplicables. Verificar HTTPS, salud, OpenAPI, teclado y optimización con el CSV completo. Comprobar que el único campo raíz es `optimal_portfolio` y recalcular la volatilidad para verificar el límite, y registrar la URL y los resultados en `docs/release-validation.md` (AC-001, AC-016, AC-017, SC-009).

## Dependencias y orden de ejecución

```text
Preparación → Prerrequisitos comunes → US1
US1 → US3 → US4 → US6
US1 → US2 → US5
US1 → US7 (salud, documentación e imagen)
US3 + US4 + US6 + US7 + US2 + US5 → Verificación → Publicación HTTPS
```

T001 precede a la incorporación de decisiones que requieren aprobación. T002 precede
a T003 y al trabajo que requiera instalar el paquete. T004 puede hacerse durante
T002–T003 una vez definida la política de datos. T005–T007 y T009 pueden avanzar por
separado. T008 consume T003 y T007. La configuración de CI deberá detectar el código
y las pruebas que se añaden en las fases de historia. Los controles de publicación
se verifican con la candidata completa.

T010 y T011 pueden escribirse a la vez. T013 puede avanzar con T012 porque opera
sobre su interfaz matricial. T014 requiere T013 y T015 integra el conjunto.
T016 y T017 pueden escribirse juntas antes de T018. T019 y T020 cubren superficies
distintas antes de T021 y T022, que son secuenciales porque comparten la ingesta
y rutas. T023 y T024 pueden ejecutarse en paralelo antes de T025–T026.
Para US7, T027 y T029 no comparten archivos. T030 depende de T028 y T029.
Los casos de US2 (T031) y US5 (T033) pueden prepararse en paralelo una vez estable
el contrato de US1. T034 se ejecuta después de T032. T036 y T037 pueden avanzar
en paralelo con la candidata estable. T038 reúne sus resultados antes de T039.

### Estrategia incremental

El primer incremento verificable es US1 con el flujo local de 12 activos, el tope de volatilidad y la salida mínima.
El segundo completa concentración, errores, validación matemática y métricas.
La primera entrega pública `v0.0.1` requiere las siete historias, CI y evidencia
de aceptación. Verificar cada historia con la prueba indicada y registrar su
evidencia antes de marcarla completa.
