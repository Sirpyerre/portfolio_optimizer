# Plan de implementación — API de optimización de carteras

**Rama** `main` | **Fecha** 2026-12-12 | **Especificación** [spec.md](spec.md)

## Resumen

Entregar una API REST pública por HTTPS que valida retornos diarios, resuelve la
máximo retorno esperado sujeto a topes de volatilidad anualizada y de peso por
activo. La respuesta pública contiene solo `optimal_portfolio`. Las métricas y
la certificación son internas.
La entrega incremental comienza con el flujo completo y sus validaciones básicas,
continúa con la aceptación matemática y del contrato, y cierra con evidencia de
publicación. El dashboard queda fuera de esta funcionalidad.

## Contexto técnico

- Python 3.14 y FastAPI para HTTP ASGI, NumPy para estimadores, SciPy para matrices dispersas y Clarabel para la resolución cónica y parser CSV estándar. [Investigación, versiones y justificación](research.md).
- Servicio sin persistencia, con una solicitud de cálculo por instancia y un
  proceso de cálculo aislado con fecha límite. OpenAPI interactivo en `/docs`
  y esquema JSON en `/openapi.json`. CORS no requerido para la documentación
  del mismo origen. Cualquier integración futura requiere orígenes explícitos.
- Imagen OCI no root, Linux amd64 y Cloud Run con HTTPS administrado. Validación
  reproducible en local y verificación externa con la revisión desplegada.
- Presupuestos iniciales de 4 MiB por archivo, 5 MiB por cuerpo, 10 000 filas,
  64 activos, 10 s de recepción y 5 s de trabajo. Ensayo y umbrales en D-04/D-05.
- Pruebas de cobertura de líneas por cada área crítica y de ramas, con casos
  analíticos, recálculo independiente, verificación de contrato y fallos controlados.

## Control constitucional

Se revisó la especificación y sus aclaraciones antes de resolver el diseño.
La revisión posterior al diseño identifica evidencia prevista por principio.
No se solicitaron excepciones. La aprobación humana y los resultados de
implementación son condiciones de sus respectivas etapas.

| Principio | Estado de diseño | Evidencia para verificación | Excepción |
|-----------|------------------|----------------------------|-----------|
| I | Cubierto | Contrato explícito, formato, lint, tipos y revisión. | Ninguna |
| II | Cubierto | Dominio importable sin ASGI. Límites de módulos y decisiones D-01/D-02. | Ninguna |
| III | Cubierto | Suite determinista, seis grupos medibles, bloqueo inferior al 80 % e informe de ramas. | Ninguna |
| IV | Cubierto | Ingesta acotada, no persistencia, procesos limitados, HTTPS, aislamiento de errores y escaneos. | Ninguna |
| V | Cubierto | Versiones candidatas verificadas, lock reproducible y auditoría previa a publicación. | Ninguna |
| VI | Cubierto | D-04/D-05, pruebas de excesos, plazos y medición p95 y memoria total del contenedor. | Ninguna |
| VII | Cubierto | Modelo documentado, política numérica, cotas primal-dual, evidencia de inviabilidad y referencias analíticas. | Ninguna |
| VIII | Aplicable a OpenAPI | Operación por teclado, estados de prueba, etiquetas y errores en español. Dashboard fuera de alcance. | Ninguna |
| IX | Cubierto | Documentación en español y nombres técnicos de contrato en inglés. | Ninguna |
| X | Cubierto | Quickstart, imagen versionada, configuración externa, salud y verificación HTTPS. | Ninguna |
| XI | Aprobación del diseño registrada en investigación | Registrar revisión del propietario sobre fórmulas, arquitectura, seguridad y dependencias mayores antes de incorporar decisiones. | Ninguna |
| XII | Cubierto | Incrementos trazados a SC-001–SC-010. Dashboard en especificación posterior. | Ninguna |

### Cobertura crítica

Mida cada grupo sobre todas sus líneas ejecutables, incluida la fuente no importada.

| Componente | Ruta prevista | Evidencia vinculada |
|------------|---------------|--------------------|
| Cálculos financieros | `src/portfolio_optimizer/domain/finance.py` | SC-006, SC-007 |
| Optimización | `src/portfolio_optimizer/domain/optimization.py` | SC-003, SC-007 |
| Validación de restricciones | `src/portfolio_optimizer/domain/constraints.py` | SC-001, SC-004 |
| Validación de entradas | `src/portfolio_optimizer/application/validation.py`, `src/portfolio_optimizer/api/multipart.py` | SC-002, SC-005 |
| Preprocesamiento | `src/portfolio_optimizer/application/preprocessing.py` | SC-002, SC-005 |
| Contratos API | `src/portfolio_optimizer/api/routes.py`, `src/portfolio_optimizer/api/schemas.py`, `src/portfolio_optimizer/api/errors.py` | SC-005, SC-006, SC-009 |

CI falla si un grupo carece de medición o queda debajo de 80 % de líneas.
Publicar ramas por grupo. Mantener SC-008 separado del criterio de un promedio total.
Para OpenAPI incluir pruebas de integración y revisión de accesibilidad en la interfaz
de documentación. Si se agrega código de integración o validación frontend crítico,
mapearlo como grupo adicional.

## Estructura del proyecto

### Documentación de la funcionalidad

- [Investigación y decisiones](research.md)
- [Modelo de datos](data-model.md)
- [Contrato OpenAPI](contracts/openapi.json)
- [Guía de validación](quickstart.md)

### Código fuente

- `src/portfolio_optimizer/api/` recibe, acota y traduce HTTP a la aplicación.
  El adaptador conserva el contrato de errores y el esquema de OpenAPI.
- `src/portfolio_optimizer/application/` valida, preprocesa y orquesta el caso de
  uso. Invoca funciones de dominio y el ejecutor acotado cuando se requiere.
- `src/portfolio_optimizer/domain/` contiene restricciones, estimadores y resolución,
  sin importar HTTP, configuración de despliegue ni el protocolo del ejecutor.
- `src/portfolio_optimizer/infrastructure/` implementa el aislamiento temporal y la
  configuración externa. El dominio se prueba con entradas en memoria.
- `tests/unit/`, `tests/integration/`, `tests/contract/` y `tests/fixtures/` contienen
  referencias deterministas y pruebas sin red. Verificación HTTPS por separado.

### Incrementos verificables

1. Flujo local con CSV de 12 activos, factibilidad, esquema de éxito y salud. SC-001,
   SC-002 y SC-004, con verificación del nuevo límite de riesgo.
2. Aceptación matemática y robustez del contrato, límites y controles CI. SC-003,
   SC-005, SC-006, SC-007, SC-008 y verificación local de SC-010.
3. Publicación candidata, prueba externa y verificación de documentación. SC-009 y
   evidencia final de SC-010. El cierre requiere todos los criterios.

## Justificación de complejidad y excepciones

Las decisiones D-01–D-05 documentan alternativas y compromisos. El proceso aislado
es necesario para interrumpir trabajo numérico nativo al vencer el presupuesto.
No se prevén servicios auxiliares. Antes de publicar, adjuntar evidencia de CI,
escaneo del lock y de la imagen, métricas de carga, cumplimiento de aceptación y
aprobaciones. Confirmar acceso al CSV completo y al proyecto habilitado para Cloud Run.
