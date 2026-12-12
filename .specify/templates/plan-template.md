# Plan de implementación — [FUNCIONALIDAD]

**Rama** `[###-feature-name]` | **Fecha** [FECHA] | **Especificación** [ENLACE]

## Resumen

[Requisito principal, alcance obligatorio de la evaluación y enfoque de implementación]

## Contexto técnico

- [Lenguaje y plataformas, versiones verificadas, dependencias mayores y evidencia de selección]
- [Almacenamiento, interfaces externas, configuración y entorno de despliegue]
- [Estrategia de pruebas, casos matemáticos con resultados independientes y tolerancias]
- [Presupuestos de tiempo, memoria y otros recursos, carga, entorno y método de medición]
- [Límites de entrada y ejecución, tratamiento de datos, controles y fallos previstos]

Use `NEEDS CLARIFICATION` para incógnitas que requieran resolución.

## Control constitucional

Antes de iniciar el plan, registre la revisión de la especificación. Repita el control
al terminar el diseño y antes de publicar con evidencia de la revisión candidata.
Resuelva los conflictos antes de desarrollar. Justifique toda falta de aplicabilidad.

| Principio | Estado | Evidencia disponible o verificación prevista | Excepción aprobada |
|-----------|--------|------------------------------------------------|---------------------|
| I–XII (una fila por principio) | [Estado] | [Referencia o método] | [ID si aplica] |

- **Cobertura**. Identifique los componentes críticos presentes del principio III,
  sus rutas y su medición individual. Defina el bloqueo de CI con menos del 80 % de
  líneas por componente o medición ausente. Defina el informe de ramas cuando exista soporte.
- **Validación**. Vincule reglas y restricciones a pruebas, incluya casos límite y
  verificación independiente, y relacione cada criterio de aceptación con su evidencia.
- **Publicación**. Identifique los controles CI, escaneos, aprobaciones humanas, versión
  del artefacto y verificaciones reproducibles de configuración, despliegue y salud.

## Estructura del proyecto

### Documentación de la funcionalidad

- `specs/[###-feature-name]/research.md` — decisiones, fuentes y compromisos.
- `specs/[###-feature-name]/data-model.md` y `contracts/` — modelo y contratos aplicables.
- `specs/[###-feature-name]/quickstart.md` — verificación reproducible.
- `specs/[###-feature-name]/tasks.md` — tareas generadas en la fase posterior.

### Código fuente

[Indique rutas reales o previstas, responsabilidades, dirección de dependencias y pruebas.
Explique cómo se ejecutan los cálculos y la optimización sin HTTP ni interfaz de usuario.]

## Justificación de complejidad y excepciones

[Enlace a las decisiones arquitectónicas. Para cada excepción, enlace al registro con
principio, alcance, justificación, riesgos, mitigaciones, responsable, aprobación fechada,
vencimiento y condición de cierre.]
