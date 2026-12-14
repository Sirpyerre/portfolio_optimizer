# Plan de implementación — Panel de optimización de carteras

**Rama** `main` | **Fecha** 2026-12-14 | **Especificación** [spec.md](spec.md)

## Resumen

Completar un panel en español para cargar CSV, configurar restricciones, ejecutar el servicio, visualizar asignaciones y exportar resultados. La API sigue siendo la entrega obligatoria de la evaluación. El panel consume pesos del contrato vigente y concluye con los activos de mayor peso para la solicitud. El parámetro de riesgo mantiene el significado de límite anualizado en decimal. El estado de revisión humana de la especificación y de las decisiones mayores debe quedar trazado antes de incorporarlas.

## Contexto técnico

- Monorepo GitHub con `frontend/` estático en Astro, React, TypeScript, Tailwind y ECharts. Versiones candidatas, compatibilidad declarada, avisos y decisiones en [investigación y ADR](research.md).
- API FastAPI y motor Clarabel existentes con Pydantic para esquemas, NumPy y parser CSV vigente. Solicitud multipart sin autenticación, estado efímero y contratos vigentes. Única integración de backend prevista, si hace falta, configuración explícita de CORS en transporte. [Arquitectura](architecture.md) · [Metodología y evaluación de SLSQP](methodology.md).
- GitHub Actions, Docker para API y sitio estático. Render Web Service Free es candidato para la API de evaluación, condicionado a carga, memoria y arranque. El panel se publica por un flujo independiente de GitHub Actions hacia Cloudflare Pages Direct Upload. Una etiqueta protegida y aprobada identifica la revisión y el flujo promueve automáticamente el mismo artefacto tras CI y la verificación HTTPS de la candidata. [Inicio local y despliegue](quickstart.md) · [Contrato de publicación](contracts/dashboard-release.md).
- Probar localmente 4 MiB por archivo, 5 MiB en la petición, 10 000 filas, 64 activos, 10 s de recepción, 5 s de trabajo y concurrencia de cálculo uno. Referencias de rendimiento propuestas, p95 ≤5 s en caliente con el ejemplo bajo 0,1 CPU, pico ≤400 MiB y espera de cliente de hasta 90 s en Render. [Validación](validation.md).
- Mantener suite matemática y de contrato del servicio y agregar Vitest, Testing Library y Playwright para el panel. Especificar tolerancias, comprobar datos sin redondeo, cubrir fallos e incluir revisiones de privacidad y accesibilidad. [Validación](validation.md).

## Control constitucional

**Antes del diseño.** Se verificó la especificación con la [lista de requisitos](checklists/requirements.md), la [constitución 1.0.0](../../.specify/memory/constitution.md) y el [contrato API](../001-portfolio-optimization-api/contracts/openapi.json). La restricción de riesgo y el esquema de pesos prevalecen sobre los conceptos de aversión y métricas adicionales de la petición inicial. Se conserva la autoridad del servicio y se comprueban las pruebas obligatorias, el idioma y el alcance complementario. Se revisaron la aclaración del 2026-12-14, RNF-006 y SC-008 antes de revisar el diseño de publicación.

**Después del diseño.** Revisión documental registrada en la tabla. La evidencia de código, pruebas, aprobaciones, carga y despliegue está prevista para la revisión candidata.

| Principio | Estado | Evidencia disponible o verificación prevista | Excepción aprobada |
|-----------|--------|----------------------------------------------|---------------------|
| I | Diseñado | Responsabilidades por archivo, interfaces explícitas, tipos, lint y formato en CI. | Ninguna |
| II | Diseñado | Arquitectura y ADR con cálculo exclusivamente en el dominio backend. | Ninguna |
| III | Diseñado | Grupos backend preservados y dos grupos frontend de cobertura individual, pruebas deterministas y referencias analíticas. | Ninguna |
| IV | Diseñado | CORS, límites, datos transitorios, errores seguros, HTTPS, no root y escaneos, con pruebas. | Ninguna |
| V | Candidatas verificadas | Registro de motores, pares y avisos. Instalación limpia, locks y auditoría pendientes. | Ninguna |
| VI | Presupuestos definidos | Cargas caliente, límite y arranque, CPU, memoria y tiempos documentados. Medición pendiente. | Ninguna |
| VII | Diseñado | Metodología, tolerancias y verificación del servicio; presentación fiel y sin cálculos del dominio. | Ninguna |
| VIII | Diseñado | Estados, unidades, WCAG 2.2 AA, teclado, tamaños, foco y equivalentes textuales comprobables. | Ninguna |
| IX | Diseñado | Documentación y experiencia en español; código y nombres técnicos en inglés. | Ninguna |
| X | Diseñado | Etiqueta protegida, CI sobre su SHA, candidata HTTPS, promoción del mismo artefacto, salud y reversión. [Contrato de publicación](contracts/dashboard-release.md). | Ninguna |
| XI | Revisión humana pendiente | Registrar las aprobaciones de arquitectura, dependencias mayores y configuración de seguridad antes de incorporar decisiones. | Ninguna |
| XII | Diseñado | Incrementos verificables y trazabilidad de SC-001 a SC-008. | Ninguna |

- **Cobertura** Los seis grupos numéricos, de validación y contrato conservan sus rutas de backend. El frontend mide por separado integración y validación, con bloqueo ante medición ausente o inferior al 80 % de líneas. [Rutas y medición](validation.md#pruebas-y-cobertura)
- **Validación** Vincular las tareas y sus cambios a los criterios de aceptación y a las evidencias por escenario. Ejecutar contrato, casos matemáticos de referencia, recorrido local y prueba pública separada. [Matriz de evidencias](validation.md)
- **Publicación** Demostrar el bloqueo por etiqueta sin aprobar, CI fallido, evidencia ausente, revisión discordante o artefacto distinto. Repetir el control constitucional sobre la revisión candidata. Adjuntar resultado de CI, tiempos, memoria, accesibilidad, escaneos, identificador de artefacto, salud, prueba HTTPS y aprobaciones aplicables. [Estrategia de publicación](quickstart.md#publicación-candidata)

## Estructura del proyecto

### Documentación de la funcionalidad

- [research.md](research.md) — investigación, comparación tecnológica y ADR.
- [architecture.md](architecture.md) y [methodology.md](methodology.md) — límites de módulos y modelo financiero.
- [data-model.md](data-model.md) y [contrato del panel](contracts/dashboard-integration.md) — entidades, estados e integración.
- [validation.md](validation.md) y [quickstart.md](quickstart.md) — pruebas, seguridad, rendimiento, desarrollo local y despliegue.
- [Contrato de publicación](contracts/dashboard-release.md) — disparador, evidencias, promoción y reversión.
- Regenerar `tasks.md` con la política por etiqueta y las dependencias ajustadas.

### Código fuente

Ubicar el panel y sus pruebas en `frontend/`, mantener el servicio y sus pruebas en sus rutas actuales. `frontend/src/pages/` y `frontend/src/components/` consumen la capa de coordinación en `frontend/src/optimization/`; el transporte usa solo el contrato público. El cálculo puede importarse y ejecutarse desde el dominio Python sin FastAPI. Las rutas detalladas y las responsabilidades están en [arquitectura](architecture.md).

### Incrementos verificables

1. Configuración, CSV y solicitud con estados de carga y error. Demostrar SC-001, SC-002 y la parte de errores de SC-004.
2. Resultado, comparación con respuesta, accesibilidad, exportación y enlaces. Demostrar SC-003–SC-005 y controles locales de SC-006.
3. Verificación de CI y publicación por etiqueta. Demostrar SC-006–SC-008 en la candidata, promover los mismos archivos, comprobar el destino público y adjuntar evidencia constitucional.

En la regeneración de tareas, revisar compatibilidad y aprobación antes de incorporar la base y ejecutar después la compilación limpia del proyecto. Preparar el comprobador de cobertura temprano y habilitarlo para las rutas comprometidas en cada incremento. La integración de la entrega y el flujo de publicación exigen todos los archivos y los dos grupos completos del frontend, además de los grupos del backend. Asignar tareas explícitas para cabeceras CSP, bloqueo de promoción y verificación de la prueba observada de SC-001.

## Justificación de complejidad y excepciones

La isla interactiva permite mantener un sitio estático y la biblioteca de visualización responde a dos gráficos financieros con comportamiento accesible comprobable. La alternativa textual es parte del producto. Las decisiones sobre compilación, solver existente y opciones de alojamiento se documentan en los [ADR](research.md). No se aplicaron excepciones constitucionales.

Antes de implementar, confirmar el árbol de dependencias y la aprobación aplicable. Antes de publicar, confirmar URLs, revisión del contrato desplegado, comportamiento de CORS, capacidad de alojamiento y resultados con el CSV completo de la evaluación si está disponible. El panel admite cambios de URL como configuración. Los datos financieros adicionales dependen de una ampliación contractual aprobada por separado.
