---
description: "Plantilla de tareas para la implementación de una funcionalidad"
---

# Tareas — [FUNCIONALIDAD]

**Entrada** `/specs/[###-feature-name]/`

**Prerrequisitos** `plan.md`, `spec.md` y artefactos de diseño aplicables.

**Pruebas** Las tareas de pruebas automatizadas son obligatorias. Derívelas de las
reglas críticas, restricciones, contratos y criterios de aceptación.

## Formato

`- [ ] T001 [P] [US1] Descripción con ruta y referencias FR/SC cuando correspondan`

- Use IDs consecutivos y rutas concretas. Use `[P]` solo para tareas independientes.
- Use `[US1]`, `[US2]`, etc., solo en las fases de historias.
- Sustituya los ejemplos por tareas reales. Declare las dependencias entre tareas.

## Fase 1 — Preparación

- [ ] T001 Configurar la estructura y la configuración externa según el plan.
- [ ] T002 Configurar formato, lint y análisis estático según soporte.

## Fase 2 — Prerrequisitos comunes

- [ ] T003 Configurar CI para ejecutar pruebas, bloquear ante cobertura ausente o
  inferior al 80 % de líneas en cualquier componente crítico y reportar cobertura
  de ramas donde exista soporte.
- [ ] T004 Configurar el escaneo de dependencias e imágenes aplicables y el bloqueo
  de publicación ante hallazgos altos o críticos sin excepción aprobada y vigente.

## Fase 3 — Historia de usuario 1 (P1)

**Objetivo** [Resultado entregable]

**Prueba independiente** [Preparación, acción y resultado esperado]

### Pruebas de la historia

- [ ] T005 [US1] Verificar las reglas y restricciones asociadas a [FR/SC] mediante
  pruebas deterministas. Cubrir éxito, límites, entradas inválidas, precisión,
  inviabilidad y fallos aplicables. Incluir una referencia matemática independiente
  y tolerancias documentadas cuando corresponda.
- [ ] T006 [US1] Verificar los contratos, la integración y las validaciones aplicables
  a [FR/SC], incluida accesibilidad, seguridad y regresión cuando corresponda.

### Implementación de la historia

- [ ] T007 [US1] Implementar [FR] en [ruta] conforme a los límites del plan.
- [ ] T008 [US1] Verificar los criterios [SC] y vincular cambios y resultados de pruebas.

Repita la fase para cada historia, en orden de prioridad de la evaluación.

## Fase final — Verificación y publicación

- [ ] T009 Actualizar documentación funcional, matemática, de arquitectura y despliegue
  aplicable. Verificar el idioma de las superficies modificadas.
- [ ] T010 Medir rendimiento, memoria y límites de ejecución con la carga del plan.
- [ ] T011 Verificar la configuración, el artefacto versionado y el mecanismo de salud.
- [ ] T012 Registrar evidencia de CI, aceptación y trazabilidad, y obtener las aprobaciones
  humanas aplicables. Verificar alcance y vigencia de las excepciones antes de publicar.

## Dependencias y orden de ejecución

[Identifique las dependencias entre fases y tareas. Cada historia debe pasar sus pruebas
y criterios de aceptación antes de cerrarse. Condicione la publicación a los controles
constitucionales y a las excepciones expresamente aprobadas.]
