# Lista de verificación — Calidad de la especificación · Panel de optimización de carteras

**Propósito** Verificar alcance, contrato, criterios de aceptación y preparación para planificar.

**Creada** 2026-12-14

**Funcionalidad** [Especificación del panel](../spec.md)

## Calidad del contenido

- [x] CHK001 La selección de tecnologías, herramientas y arquitectura se difiere al plan. La referencia a la API corresponde a la integración exigida. [FR-004, Supuestos]
- [x] CHK002 Las historias expresan el valor para el evaluador y usan términos comprensibles. [US-001–US-006]
- [x] CHK003 Las secciones obligatorias de la plantilla están completas y redactadas en español. [Especificación completa, principio IX]

## Integridad de los requisitos

- [x] CHK004 Las discrepancias se resuelven conforme al contrato de referencia y el alcance compatible carece de aclaraciones pendientes. [FR-002, FR-006, FR-007, Supuestos]
- [x] CHK005 Los requisitos expresan resultados verificables y vinculan escenarios o criterios. [FR-001–FR-010, RNF-001–RNF-006]
- [x] CHK006 Los criterios de éxito se pueden medir sin elegir tecnologías de frontend. [SC-001–SC-008]
- [x] CHK007 Los escenarios cubren flujo normal, alternativo y fallos con condiciones y resultados observables. [AC-001–AC-012]
- [x] CHK008 Los casos límite cubren formatos, valores, precisión, inviabilidad, fallos y cambios durante la espera. [Casos límite]
- [x] CHK009 Las exclusiones y dependencias son explícitas. [Supuestos]
- [x] CHK010 El contrato sostiene la semántica y los valores enviados y delimita la respuesta que puede mostrar el panel. [FR-002–FR-007, FR-009]

## Preparación y control constitucional previo al plan

- [x] CHK011 Cada historia tiene una prueba independiente y todos los requisitos funcionales remiten a escenarios. [US-001–US-006, FR-001–FR-010, principio XII]
- [x] CHK012 Los criterios vinculan evidencia de resultados, errores, accesibilidad, seguridad y publicación. Su ejecución corresponde a implementación y verificación. [SC-001–SC-008, principios III, IV, VIII, X]
- [x] CHK013 Se conserva la autoridad del backend sobre modelo, factibilidad y métricas. [FR-004–FR-007, RNF-004, principios II, VII]
- [x] CHK014 Se exige cobertura de líneas por componente y pruebas automatizadas aisladas. [RNF-005, principio III]
- [x] CHK015 Las decisiones de mantenibilidad, dependencias y presupuestos técnicos corresponden al plan. Los requisitos ya identifican el contrato, los límites y los controles que deberán concretarse. [FR-004, RNF-002, RNF-005, Supuestos, principios I, V, VI]
- [x] CHK016 La especificación registra los supuestos, las dependencias pendientes y las aprobaciones aplicables, sin declarar evidencia de implementación. [RNF-006, Supuestos, principio XI]

## Hallazgos

- El contrato define `risk_level` como «Volatilidad anualizada máxima en decimal» y limita el éxito a `optimal_portfolio`. La revisión verificó que la especificación use esa semántica y que la disponibilidad de los datos adicionales quede condicionada a un cambio contractual independiente.
- El alcance compatible está listo para planificación. El plan debe registrar por principio la revisión constitucional antes y después del diseño, rutas de los componentes críticos, método de medición, decisiones y aprobaciones aplicables. La evidencia de aceptación y cumplimiento debe verificarse antes de publicar. No se aplicaron excepciones.
