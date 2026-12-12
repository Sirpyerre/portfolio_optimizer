<!--
Informe de impacto y sincronización
Versión: plantilla sin versión → 1.0.0 (primera edición).
Principios modificados: los cinco ejemplos genéricos se sustituyen por los principios I–XII.
Secciones incorporadas: I–XII, Interpretación y alcance, y Evidencias y puntos de control.
Se conserva Gobernanza. Se retiran las instrucciones y los marcadores de la plantilla.
Plantillas actualizadas:
- .specify/templates/plan-template.md
- .specify/templates/spec-template.md
- .specify/templates/tasks-template.md
- .specify/templates/checklist-template.md
Guía actualizada: AGENTS.md, con precedencia explícita para las pruebas obligatorias
y equivalencia de encabezados en español en las habilidades instaladas.
Plantillas pendientes: ninguna.
Seguimiento opcional: alinear la redacción genérica de .agents/skills/speckit-tasks/SKILL.md
si el entorno permite editarla. La regla del proyecto consta en AGENTS.md.
Seguimiento: TODO(RATIFICATION_DATE), registrar la fecha de aprobación del propietario.
-->
# Constitución de Portfolio Optimizer

## Principios fundamentales

### I. Código limpio y calidad del software

- El código DEBE ser legible, mantenible y consistente. La revisión DEBE comprobar que cada
  función y clase tenga una responsabilidad definida y que variables, funciones, clases,
  módulos e interfaces usen nombres descriptivos. Las interfaces públicas DEBEN declarar
  entradas, salidas, errores y garantías del contrato.
- Se DEBEN aplicar SOLID, KISS, DRY y YAGNI según el problema. Se DEBE preferir composición
  cuando reduzca el acoplamiento. La revisión DEBE detectar lógica de negocio duplicada,
  abstracciones sin uso justificado, números sin significado explícito, código muerto y
  complejidad sin un requisito que la justifique.
- El proyecto DEBE automatizar el formato y las comprobaciones de lint y calidad. Se DEBEN
  usar anotaciones de tipo y análisis estático donde exista soporte. Las pruebas y los
  contratos vigentes DEBEN demostrar que toda refactorización preserva el comportamiento,
  salvo cambios exigidos por una especificación aprobada.

### II. Arquitectura y separación de responsabilidades

- El plan DEBE identificar las responsabilidades y dependencias entre presentación,
  orquestación de aplicación, dominio, infraestructura e interfaces externas. Los cálculos
  financieros y la optimización DEBEN poder ejecutarse y probarse sin HTTP ni interfaz
  de usuario. Los controladores, rutas y componentes de interfaz DEBEN delegar las reglas
  de negocio.
- Los módulos DEBEN agrupar responsabilidades relacionadas y depender de contratos
  explícitos. Las integraciones externas DEBEN aislarse cuando ello facilite pruebas o
  mantenimiento. Cada división en servicios, patrón o componente de infraestructura
  relevante DEBE responder a una necesidad demostrable del alcance.
- El registro de decisiones de arquitectura DEBE documentar el problema, las opciones
  consideradas, la decisión, su justificación y sus compromisos. La revisión DEBE comprobar
  que las dependencias del código respeten los límites registrados.

### III. Pruebas y corrección matemática

- Las pruebas automatizadas son obligatorias. El plan DEBE mapear a rutas medibles todos
  los componentes críticos existentes: cálculos financieros, optimización matemática,
  validación de entradas, validación de restricciones, preprocesamiento de datos,
  contratos de API e integración y validación críticas del frontend.
- CI DEBE bloquear si cualquiera de esos componentes registra menos de **80 % de cobertura
  de líneas** o carece de medición. El porcentaje se calcula por componente sobre todas sus
  líneas ejecutables, incluidas las de archivos sin ejecutar. CI DEBE medir y publicar
  cobertura de ramas donde exista soporte y registrar cualquier limitación del instrumento.
- Cada regla crítica y cada restricción matemática DEBE tener una prueba explícita. La suite
  DEBE cubrir resultados correctos, límites, entradas inválidas, precisión numérica,
  restricciones inviables y fallos de optimización. Los resultados matemáticos DEBEN
  contrastarse con conjuntos pequeños y deterministas cuyos resultados esperados se
  conozcan o puedan derivarse analíticamente, de forma independiente del código probado.
  Las comparaciones de punto flotante DEBEN usar tolerancias documentadas.
- Las pruebas DEBEN ser deterministas, aisladas, reproducibles e independientes de servicios
  de red externos. Cada defecto reproducible DEBE incluir una prueba de regresión cuando
  corresponda. Cualquier eliminación o cambio que reduzca las garantías de una prueba DEBE
  justificarse por un cambio aprobado del contrato o por cobertura equivalente. Para cerrar
  una funcionalidad DEBEN pasar las pruebas y todos sus criterios de aceptación.

### IV. Seguridad desde el diseño

- La especificación, el diseño, la implementación, las pruebas y el despliegue DEBEN
  registrar y verificar los controles aplicables a las entradas y activos que afectan.
  Toda entrada externa se DEBE tratar como no confiable. Se DEBEN validar cargas de
  archivos, parámetros, tamaños de payload, tipos y valores numéricos. El plan DEBE fijar
  límites comprobables de tamaño, tiempo y consumo de recursos para prevenir agotamiento.
- El sistema NO DEBE ejecutar contenido aportado por usuarios ni usar los nombres de
  archivos subidos como rutas. Las pruebas DEBEN cubrir, donde aplique, el rechazo de
  entradas que causen inyección, XSS, manejo inseguro de archivos o acceso no autorizado
  al sistema de archivos.
- Los secretos NO DEBEN estar en el control de versiones. Se DEBEN inyectar mediante
  variables de entorno o un mecanismo aprobado de gestión de secretos. Producción DEBE
  usar HTTPS y, cuando requiera CORS, una lista explícita de orígenes permitidos. El
  despliegue DEBE aplicar privilegio mínimo, incluidos usuarios no root en contenedores
  donde sea técnicamente viable. Cualquier impedimento DEBE quedar documentado y aprobado.
- Las respuestas al cliente NO DEBEN exponer trazas internas, credenciales, rutas ni datos
  sensibles de depuración. Los datasets financieros subidos NO DEBEN persistirse ni
  registrarse sin un requisito explícito y autorización documentada. Las pruebas DEBEN
  comprobar estas condiciones en las rutas afectadas.
- CI DEBE escanear dependencias e imágenes de contenedor, cuando existan. Un hallazgo
  conocido de severidad alta o crítica DEBE bloquear la publicación salvo excepción
  documentada, aprobada y vigente conforme a Gobernanza.

### V. Gestión de dependencias y selección tecnológica

- Se DEBEN elegir versiones estables, aptas para producción y con soporte oficial. Antes
  de adoptar o actualizar una versión, el responsable DEBE registrar el propósito de cada
  dependencia mayor y la evidencia de estabilidad, compatibilidad, mantenimiento y
  seguridad consultada en documentación oficial, registros de paquetes y avisos de
  seguridad pertinentes. La novedad de una versión es insuficiente para justificarla.
- Se DEBEN evitar dependencias alfa, beta, candidatas a lanzamiento, obsoletas,
  abandonadas o fuera de soporte. Se DEBE justificar cualquier desviación y comprobar que
  las dependencias directas y transitivas respondan a necesidades del proyecto. Para
  algoritmos matemáticos complejos se DEBEN preferir bibliotecas establecidas. Una
  implementación propia DEBE quedar justificada.
- Las dependencias DEBEN declararse explícitamente y bloquearse mediante un mecanismo de
  resolución reproducible. Las actualizaciones DEBEN pasar pruebas y controles de
  seguridad. Toda versión citada y todo resultado declarado DEBEN tener evidencia
  verificable de la comprobación realizada.

### VI. Rendimiento y eficiencia de recursos

- Cada plan DEBE fijar objetivos medibles de rendimiento y memoria, con carga, entorno,
  métrica y método de verificación representativos del despliegue con recursos limitados.
  Las rutinas de optimización DEBEN tener límites verificables de ejecución y un resultado
  controlado al agotar el presupuesto o fallar.
- La revisión DEBE comprobar que las operaciones numéricas y las estructuras de datos
  sean apropiadas para la carga, incluida la vectorización cuando proceda, y que se
  eviten copias, cálculos, asignaciones de memoria y procesamiento redundantes.
- Los cambios motivados por rendimiento DEBEN presentar perfiles, benchmarks u otra
  evidencia reproducible cuando aplique. Su aceptación DEBE comprobar primero la
  corrección matemática y conservar las garantías de seguridad, legibilidad y mantenimiento.

### VII. Integridad matemática y reproducibilidad

- La documentación DEBE identificar fórmulas, supuestos estadísticos, objetivos,
  restricciones, unidades, convenciones de anualización, precisión, tolerancias y
  redondeo. DEBE usar terminología financiera consistente y citar fuentes académicas
  fiables u oficiales. Todo cambio de supuesto DEBE quedar trazado a una decisión revisada
  y a sus pruebas.
- El sistema DEBE validar cada solución contra las restricciones originales antes de
  presentarla como válida, incluso cuando el solver indique convergencia. Los casos de
  incumplimiento DEBEN producir un resultado de fallo controlado y comprobable.
- Entradas y configuración idénticas DEBERÍAN producir resultados equivalentes dentro de
  las tolerancias documentadas. Si existen soluciones múltiples, la verificación DEBE
  definir los criterios de equivalencia. La presentación DEBE identificar qué datos son
  históricos y qué métricas son estimaciones, sin prometer rendimientos futuros.

### VIII. Experiencia de usuario y accesibilidad

- Cada flujo aplicable DEBE tener estados comprobables de carga, éxito, ausencia de
  resultados y error. Los resultados financieros DEBEN mostrar etiquetas comprensibles
  y unidades. Los errores de validación DEBEN indicar qué corregir y cómo hacerlo.
- Se DEBE verificar que los flujos sean adaptables a los tamaños previstos de pantalla,
  operables con teclado y que los gráficos comuniquen su contenido por medios adicionales
  al color. Los criterios de aceptación DEBERÍAN seguir WCAG 2.2 nivel AA en lo aplicable
  y documentar cualquier desviación.
- Las mejoras visuales DEBEN priorizarse después de la corrección y de los requisitos
  obligatorios de la evaluación.

### IX. Idioma y documentación

- Se DEBE usar inglés en código fuente, identificadores, variables, funciones, clases,
  interfaces, tipos, nombres de archivos y directorios, comentarios, docstrings, nombres
  de pruebas, rutas de API, propiedades JSON, códigos de error legibles por máquina,
  mensajes de commit y logs técnicos internos.
- Se DEBE usar español en el contenido de los README, la constitución, las
  especificaciones, planes, tareas y listas de verificación de Spec Kit, la documentación
  funcional, de arquitectura y matemática, los ADR, las descripciones de API y la
  documentación para usuarios. También se DEBE usar español en etiquetas, mensajes de
  error y validación para usuarios, ayudas y descripciones de accesibilidad. En la
  documentación en español se DEBEN conservar los términos técnicos establecidos en
  inglés cuando su traducción reduzca la claridad.
- La revisión DEBE comprobar el idioma de cada superficie modificada y exigir que los
  cambios de comportamiento y su documentación se entreguen juntos.

### X. Integración continua y despliegue

- El proyecto DEBE documentar y verificar procedimientos reproducibles de desarrollo
  local y despliegue. La configuración DEBE estar externalizada. Los artefactos de
  despliegue DEBEN poder reconstruirse desde insumos fijados y llevar una versión trazable
  al código fuente.
- CI DEBE comprobar formato, lint, análisis estático según el soporte previsto en I,
  pruebas, umbrales de cobertura por componente y seguridad de dependencias e imágenes.
  La publicación DEBE quedar bloqueada ante controles fallidos salvo excepción
  constitucional aprobada y vigente.
- Producción DEBE exponer un mecanismo ligero de comprobación de salud. La documentación
  DEBE indicar configuración, limitaciones y pasos para verificar el despliegue y su
  salud. Se DEBEN preferir flujos automatizados y documentar los pasos manuales requeridos.

### XI. Desarrollo asistido por IA y responsabilidad humana

- La IA puede asistir en investigación, análisis, implementación, pruebas, documentación
  y refactorización. El propietario DEBE revisar y validar el código y las recomendaciones
  generados con IA mediante evidencia pertinente. Compilar o parecer plausible es
  insuficiente como evidencia.
- Las fórmulas, decisiones de arquitectura, cambios sensibles de seguridad y dependencias
  mayores DEBEN tener aprobación humana explícita y trazable en el registro de revisión.
  Las decisiones significativas DEBEN registrar su justificación.
- El agente DEBE declarar supuestos, incertidumbres, riesgos y compromisos en los
  artefactos correspondientes. NO DEBE inventar resultados de pruebas, benchmarks,
  referencias, hallazgos de seguridad ni estados de despliegue. El propietario conserva
  la responsabilidad final por las decisiones técnicas y los resultados entregados.

### XII. Gestión del alcance y prioridades de entrega

- La especificación DEBE identificar los requisitos obligatorios de la evaluación y
  vincularlos a entregas incrementales que puedan probarse y entregarse de forma
  independiente. Las tareas opcionales NO DEBEN retrasar el servicio esencial.
- Cada requisito nuevo DEBE quedar en una especificación aprobada o un cambio documentado
  y aprobado antes de implementarse. La revisión de alcance DEBE justificar cualquier
  incremento de complejidad con un requisito vigente.
- Cada incremento DEBE contar con evidencia de aceptación. Los criterios pendientes
  DEBEN impedir su cierre.

## Interpretación y alcance

Esta constitución rige el ciclo de vida de Portfolio Optimizer, servicio de optimización
de carteras financieras desarrollado para una evaluación técnica. DEBE y NO DEBE indican
obligaciones. DEBERÍA indica una expectativa cuya desviación requiere justificación
documentada. Cuando un control dependa de la naturaleza de la funcionalidad o del soporte
técnico, el artefacto correspondiente DEBE justificar cualquier falta de aplicabilidad.

## Evidencias y puntos de control

- Antes de iniciar el plan, se DEBE verificar la especificación frente a la constitución.
  Después del diseño, se DEBE repetir el control con las decisiones e insumos de prueba
  concretos. El plan DEBE registrar para cada principio el estado, la evidencia o
  verificación prevista y el identificador de cualquier excepción.
- Antes de publicar, se DEBE revisar la evidencia para la revisión candidata y el
  artefacto versionado. Se DEBEN conservar resultados de CI, mediciones de cobertura,
  criterios de aceptación, verificaciones de despliegue aplicables y aprobaciones.
- La trazabilidad DEBE permitir seguir cada requisito desde el criterio de aceptación
  hasta la decisión aplicable, la tarea, el cambio implementado y la prueba o verificación
  asociada.

## Gobernanza

- Esta constitución es la máxima autoridad de ingeniería del proyecto. Toda
  especificación, plan, lista de tareas, revisión de código y publicación DEBE cumplirla.
  Los conflictos con un plan DEBEN resolverse antes de iniciar el desarrollo.
- El propietario DEBE aprobar explícitamente toda excepción antes de aplicarla. El
  registro DEBE identificar el principio, alcance, justificación, riesgos, mitigaciones,
  responsable, fecha de aprobación, vencimiento y condición de cierre. Una excepción
  vencida pierde su validez.
- Cada enmienda DEBE registrar la justificación, los principios afectados, el impacto
  de migración, la fecha de aprobación del propietario y las actualizaciones requeridas
  en los artefactos dependientes.
- El versionado semántico de la constitución usa MAJOR para cambios incompatibles de
  principios o gobernanza, MINOR para principios nuevos o ampliaciones sustanciales
  compatibles y PATCH para aclaraciones o correcciones sin cambio normativo.

**Versión** 1.0.0 | **Ratificación** TODO(RATIFICATION_DATE): registrar la fecha ISO de aprobación del propietario | **Última modificación** 2026-12-12
