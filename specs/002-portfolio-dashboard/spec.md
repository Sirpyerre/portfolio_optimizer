# Especificación de funcionalidad — Panel de optimización de carteras

**Rama** `main`

**Creada** 2026-12-14

**Estado** Borrador listo para planificación del alcance compatible

**Entrada** Panel público en español para que evaluadores y personas sin experiencia técnica carguen retornos históricos, configuren una optimización de Markowitz y consulten y exporten su asignación.

## Aclaraciones

### Sesión 2026-12-14

- **Pregunta** ¿Qué condición debe activar la publicación del panel? → **Respuesta** La publicación se activa automáticamente con una etiqueta de versión aprobada si la misma revisión supera CI y su candidata se verifica por HTTPS.

## Escenarios de usuario y pruebas

### Historia de usuario 1 — Cargar retornos históricos (US-001, prioridad P1)

Como evaluador, quiero cargar un CSV desde el panel para usar el servicio sin la línea de comandos.

**Justificación de prioridad** Es el punto de entrada al flujo de evaluación.

**Prueba independiente** Usar el selector y arrastrar un archivo en un navegador, sin ejecutar ninguna optimización.

**Escenarios de aceptación**

- **AC-001.** **Dado** el panel inicial, **cuando** se selecciona o arrastra un CSV, **entonces** se muestran su nombre y tamaño. Al reemplazarlo se actualiza la información y al quitarlo vuelve el estado sin archivo.
- **AC-002.** **Dado** que el evaluador desconoce el formato, **cuando** consulta la ayuda y descarga el ejemplo, **entonces** entiende cómo expresar retornos diarios decimales y puede seleccionar el ejemplo para probarlo con los valores predeterminados.

### Historia de usuario 2 — Configurar y ejecutar la optimización (US-002, prioridad P1)

Como evaluador, quiero configurar el límite de riesgo y el peso máximo por activo para probar distintas restricciones.

**Justificación de prioridad** Permite usar el caso de evaluación y explorar configuraciones admitidas.

**Prueba independiente** Capturar una solicitud con el CSV de ejemplo y con parámetros predeterminados y editados.

**Escenarios de aceptación**

- **AC-003.** **Dado** un CSV seleccionado y los valores iniciales, **cuando** se pulsa «Optimizar portafolio», **entonces** se envía el archivo original con `risk_level=1.0` y `max_weight=0.15`. Pulsaciones adicionales durante la espera generan una sola solicitud en total.
- **AC-004.** **Dado** un recuento conocido de seis activos y un tope de 15 %, **cuando** se revisa la configuración, **entonces** se advierte que el máximo total sería 90 % y se indica cómo corregirlo. El servicio conserva la decisión de factibilidad. Con un recuento desconocido se omite el aviso.

### Historia de usuario 3 — Visualizar el resultado (US-003, prioridad P1)

Como evaluador, quiero entender cómo se distribuye el portafolio y bajo qué restricciones se obtuvo.

**Justificación de prioridad** La interpretación fiel de los resultados es el valor central del panel.

**Prueba independiente** Presentar una respuesta controlada que incluya un identificador con espacios, un peso cero y un peso en el tope.

**Escenarios de aceptación**

- **AC-005.** **Dada** una respuesta válida, **cuando** el resultado aparece, **entonces** el gráfico circular representa los pesos positivos y las barras ordenan todos los activos de mayor a menor con una referencia del tope enviado. La tabla incluye todos los identificadores originales, pesos, porcentajes, tope, cumplimiento y total. Los gráficos tienen equivalentes textuales y el circular identifica activo y porcentaje en sus etiquetas emergentes.
- **AC-006.** **Dada** una respuesta del contrato vigente, **cuando** se consulta el resumen, **entonces** se muestra la asignación como proporción y el número de activos devueltos. La sección final destaca los activos con mayor peso y sus porcentajes y, cuando corresponda, indica cuántos activos quedaron con peso cero. La metodología describe el modelo, el riesgo y el criterio vigentes.
- **AC-007.** **Dado** un resultado exitoso, **cuando** se cambia archivo o parámetro o se inicia otra solicitud, **entonces** el resultado anterior identifica su configuración original y conserva sus gráficos, tope y exportaciones hasta que llegue un nuevo éxito. Si la nueva solicitud falla, el resultado anterior sigue identificado.

### Historia de usuario 4 — Entender la espera y los errores (US-004, prioridad P1)

Como evaluador, quiero mensajes en español que me indiquen si debo esperar, corregir la entrada o reintentar.

**Justificación de prioridad** Permite recuperar el flujo frente a entradas inválidas y fallos del servicio.

**Prueba independiente** Simular una espera prolongada, errores de entrada, un fallo de optimización, un error de red y una indisponibilidad.

**Escenarios de aceptación**

- **AC-008.** **Dado** un archivo ausente o un parámetro inválido, **cuando** se intenta enviar, **entonces** el panel identifica el campo y la corrección sin realizar la solicitud. Una comprobación local favorable solo indica que se puede intentar el envío.
- **AC-009.** **Dada** una solicitud pendiente, **cuando** supera cinco segundos, **entonces** el panel mantiene la indicación de actividad y avisa que el servicio puede estar iniciándose. El estado se anuncia de forma accesible, se muestra sin porcentajes de progreso y el resultado nuevo se presenta únicamente tras una respuesta válida.
- **AC-010.** **Dada** una solicitud rechazada o interrumpida, **cuando** termina el intento, **entonces** el panel distingue validación del servicio, fallo de optimización, error de comunicación e indisponibilidad. Muestra una acción pertinente en español y vuelve a permitir el envío con la configuración seleccionada.

### Historia de usuario 5 — Exportar resultados (US-005, prioridad P2)

Como evaluador, quiero descargar la respuesta y las asignaciones para revisarlas con herramientas externas.

**Justificación de prioridad** Facilita verificar y reutilizar un resultado ya obtenido.

**Prueba independiente** Exportar una respuesta controlada, abrir ambos archivos y cotejar sus datos con el resultado original.

**Escenarios de aceptación**

- **AC-011.** **Dado** un resultado exitoso, **cuando** se exporta en JSON o CSV, **entonces** el JSON conserva el contenido de la respuesta y el CSV incluye una fila por activo, con identificador original y peso decimal sin redondeo de presentación, incluso para pesos cero. Si los controles ya cambiaron, la exportación identifica el resultado anterior como origen.

### Historia de usuario 6 — Acceder a la documentación técnica (US-006, prioridad P2)

Como evaluador, quiero acceder a la documentación pública de la API y al repositorio para inspeccionar la implementación.

**Justificación de prioridad** Mejora la trazabilidad de la evaluación y puede verificarse independientemente de una optimización.

**Prueba independiente** Seguir ambos enlaces desde el panel público sin seleccionar un archivo.

**Escenarios de aceptación**

- **AC-012.** **Dado** el panel público, **cuando** se activan por teclado los enlaces de documentación y código, **entonces** se puede abrir la documentación interactiva de la API publicada y el repositorio público del proyecto.

### Casos límite

| Caso | Resultado esperado | Escenario |
|------|--------------------|-----------|
| CSV vacío, encabezado o fecha inválidos, filas incompletas, activos o fechas duplicados, datos insuficientes, número no finito | El servicio decide la validez y el panel indica cómo corregir la categoría recibida. | AC-008, AC-010 |
| Primera observación cronológica completamente vacía o retornos de cero | Se envía el CSV original. El servicio omite la fila vacía conforme al contrato y conserva los ceros válidos. | AC-002, AC-003 |
| `risk_level` igual a cero o superior a 1, o peso máximo de 100 % | Se aceptan como parámetros válidos para enviar. Los valores no finitos, un riesgo negativo o un peso fuera de (0 %, 100 %] se identifican localmente. | AC-003, AC-008 |
| Tope exactamente en el umbral de factibilidad o inviabilidad por volatilidad | El aviso por concentración solo aparece si el máximo total es inferior al 100 %, con la tolerancia publicada. El servicio decide la factibilidad global. | AC-004, AC-010 |
| Empate, pesos cero, peso positivo que se redondea a cero o total de porcentajes visualmente distinto de 100 % | Se ordena con estabilidad ante empates, se grafican pesos positivos sin redondearlos antes y se calcula el total desde los pesos originales. Se explica el redondeo visible cuando afecte la lectura. | AC-005, AC-011 |
| Identificador con comas, comillas o texto que parece código | Se conserva el identificador, se presenta como texto y se escapa como campo CSV cuando corresponde. | AC-005, AC-011 |
| Respuesta exitosa malformada, respuesta de error sin formato esperado o expiración | Se muestra un mensaje seguro de fallo de respuesta, indisponibilidad o comunicación según la evidencia. Se conserva el último resultado exitoso, si existe. | AC-007, AC-010 |
| Se cambia la configuración durante la espera | El resultado que llegue queda vinculado a la configuración enviada y se marca como anterior si ya difiere de la visible. | AC-007, AC-009 |
| Archivo o solicitud sobre el límite, exceso de filas o activos, o agotamiento del presupuesto | Se distingue el exceso de tamaño o datos, que requiere corregir la entrada, de la indisponibilidad temporal, que permite reintentar. | AC-010 |

## Requisitos

### Requisitos funcionales

- **FR-001** — Permitir seleccionar, arrastrar, reemplazar y retirar un CSV y mostrar nombre y tamaño. Ofrecer un ejemplo descargable, sintético y compatible con los valores predeterminados. La ayuda en español describe UTF-8, comas, primera columna `Date` o encabezado vacío, fechas ISO, columnas de activos con identificadores únicos y retornos diarios decimales con punto. Ejemplo, `0.01` representa 1 %. Explicar los mínimos de dos activos y dos observaciones completas y remitir a la documentación para detalles y límites. [AC-001, AC-002]
- **FR-002** — Mostrar un campo numérico «Volatilidad anualizada máxima», con valor predeterminado `1.0` y ayuda en español que explica que el valor se expresa en decimal, es un límite directo y que `0.15` equivale a 15 %. Admitir todo valor finito no negativo admisible por el contrato. Un control deslizante, si se incorpora, es complementario y conserva el rango disponible en el campo numérico. [AC-003, AC-008]
- **FR-003** — Mostrar el peso máximo por activo como porcentaje, con valor predeterminado 15 %. Admitir valores finitos mayores que 0 y hasta 100, explicar que cada activo queda sujeto a ese tope y convertirlo a decimal al enviar. Si se conoce el número de activos y el producto por el tope decimal indica concentración inviable, mostrar un aviso orientativo. [AC-003, AC-004, AC-008]
- **FR-004** — «Optimizar portafolio» envía `POST /optimize-portfolio` con `multipart/form-data` y los campos `file`, `risk_level` y `max_weight`. Los controles locales comprueban presencia y valores de entrada y ofrecen orientación. El servicio es la autoridad sobre el CSV, los límites y la factibilidad. Solo se permite un envío pendiente y se asocia cada resultado con el archivo y parámetros efectivos de su solicitud. [AC-003, AC-007, AC-008]
- **FR-005** — Tras un HTTP 200 compatible con el contrato, usar `optimal_portfolio` como fuente de la asignación. Mostrar gráfico de dona o circular, omitiendo segmentos con peso cero, y barras descendentes, incluidos ceros, con referencia al tope original. Proporcionar etiquetas emergentes accesibles con identificador y porcentaje y alternativas textuales. Mostrar tabla con identificador original, peso decimal, peso porcentual, tope original, indicador de cumplimiento por activo y total. El indicador expresa la comparación del peso recibido con el tope enviado dentro de la tolerancia publicada y el servicio conserva la certificación de la solución. [AC-005, AC-007]
- **FR-006** — Mostrar el capital asignado como porcentaje total de los pesos recibidos y el número de activos como conteo del mapa recibido. Cerrar los resultados con una interpretación de la asignación para el archivo y los límites enviados. Destacar hasta tres activos con mayor peso positivo más los que empaten con el tercero a la precisión visible. Indicar cuántos activos quedaron con peso exactamente cero cuando los haya. Vincular la interpretación con la tabla completa y explicar su dependencia de los datos históricos y restricciones. [AC-005, AC-006]
- **FR-007** — Explicar que el servicio aplica Markowitz con volatilidad anualizada como riesgo y maximiza el retorno esperado sujeto a topes de volatilidad y peso. Mostrar ambos límites enviados, nombre y tamaño del CSV y que el servicio verificó la solución cuando se recibe un éxito contractual. [AC-006, AC-007]
- **FR-008** — Distinguir los estados inicial, archivo seleccionado, entrada inválida, optimización en curso, éxito, validación del servicio, fallo de optimización, error de red e indisponibilidad temporal. Tratar 400, 413, 415 y 422 según la causa documentada, 500 como fallo del servicio u optimización, y 503 como indisponibilidad temporal. Usar mensajes seguros en español cuando falte un error contractual. Indicar espera prolongada sin atribuir una causa confirmada ni inventar progreso. Permitir reintentar tras la resolución o al vencer el plazo de espera documentado. [AC-001, AC-007–AC-010]
- **FR-009** — Descargar JSON fiel a la respuesta exitosa y CSV con columnas «Activo» y «Peso» y los datos completos de su asignación. Mantener la precisión de los valores recibidos y preservar identificadores y ceros en ambos formatos. [AC-011]
- **FR-010** — Ofrecer enlaces identificables a la documentación interactiva pública del servicio y al repositorio fuente público. [AC-012]

### Entidades clave

| Entidad | Datos, unidades y relación |
|---------|----------------------------|
| Archivo seleccionado | Nombre, tamaño y contenido CSV con observaciones históricas. Existe de forma transitoria en el panel. |
| Configuración enviada | Referencia al archivo seleccionado, límite de volatilidad anualizada en decimal y tope de peso convertido a decimal. Identifica una solicitud. |
| Resultado exitoso | Respuesta del servicio y configuración asociada. El mapa contiene identificadores originales y pesos decimales, incluidos ceros. |
| Presentación y exportación | Vistas del resultado y descargas iniciadas por el usuario. El formato visual puede redondear. Las exportaciones conservan los valores. |
| Error del servicio | Categoría contractual y mensaje en español. El panel traduce la categoría a una acción comprensible y presenta contenido seguro. |

### Restricciones y requisitos no funcionales

- **RNF-001** — El panel y su flujo de optimización deben ser públicos por HTTPS y operar sin registro, autenticación ni almacenamiento persistente de portafolios. Enviar datasets únicamente al servicio autorizado de optimización. Mantener archivos y resultados en memoria de la sesión del panel, sin guardar datasets en almacenamiento del navegador ni en logs. Las descargas se inician explícitamente. El código cliente carecerá de credenciales y secretos. [SC-006, SC-007]
- **RNF-002** — Tratar archivos, nombres, identificadores y respuestas como datos no confiables. Presentar texto sin ejecutar HTML, omitir trazas, rutas y detalles sensibles, y validar la estructura de una respuesta antes de mostrarla como éxito. Respetar límites publicados de archivo, solicitud, filas y activos. El plan fijará presupuesto medible de espera y uso de recursos con carga y entorno de referencia. [AC-010, SC-006]
- **RNF-003** — Toda la interfaz y sus anuncios serán en español. Aplicar WCAG 2.2 AA en lo pertinente, con etiquetas descriptivas, operación completa por teclado, foco visible, contraste de AA, alternativas a arrastrar y soltar, avisos accesibles y gráficos legibles sin depender del color. Entre 320 y 1280 píxeles CSS, los controles y resultados serán utilizables sin desplazamiento horizontal de página. La tabla puede tener desplazamiento propio accesible. Priorizar jerarquía visual, unidades legibles y una presentación sobria, sin animación decorativa. [SC-005]
- **RNF-004** — El servicio existente conserva la responsabilidad exclusiva del modelo, las métricas financieras y la validación matemática de la solución. El panel aplica conversiones de unidades, comparaciones informativas y agregaciones de presentación de pesos recibidos. Respeta las tolerancias del servicio y usa pesos sin redondear para comparaciones, orden y sumas. La anualización y sus supuestos se remiten a la [metodología vigente](../../docs/methodology.md). [AC-005, AC-006, SC-003]
- **RNF-005** — Exigir pruebas automatizadas deterministas, aisladas y sin red externa para integración y validación críticas del frontend, con al menos 80 % de cobertura de líneas por componente sobre todas sus líneas ejecutables. CI bloquea si falta medición o el umbral. Medir e informar cobertura de ramas donde exista soporte y registrar limitaciones. Cubrir explícitamente unidades, límites, precisión, respuestas inválidas, errores, privacidad, resultados anteriores y exportación. La comprobación pública se realiza por separado. [SC-008]
- **RNF-006** — La publicación del panel se activa automáticamente con una etiqueta de versión aprobada. Solo se promueve el artefacto trazable a la revisión exacta de la etiqueta después de que esa revisión supere los controles exigidos por CI y se verifique su candidata por HTTPS. Se conserva evidencia de aceptación, accesibilidad, seguridad, configuración reproducible y aprobaciones humanas aplicables según la constitución. Cuando haya CORS, usar una lista explícita de orígenes permitidos. [SC-006–SC-008]

## Criterios de éxito

### Resultados medibles

| Criterio | Resultado verificable | Requisitos y evidencia |
|----------|-----------------------|------------------------|
| SC-001 | Un evaluador puede descargar, seleccionar y optimizar el ejemplo sin ayuda ni terminal en menos de dos minutos de interacción, excluida la espera del servicio. La prueba registra tiempo y cualquier asistencia necesaria. | FR-001–FR-004, AC-001–AC-004 |
| SC-002 | El ejemplo con valores iniciales produce un único envío con los tres campos y valores esperados, incluso al repetir la acción mientras está pendiente. A los cinco segundos de espera, la prueba observa el aviso de posible arranque. | FR-002–FR-004, FR-008, AC-003, AC-009 |
| SC-003 | En una respuesta de prueba con peso cero y un peso en el tope, aparecen todos los activos en tabla y barras, solo pesos positivos en segmentos y coincidencia con los pesos originales. La conclusión coincide con los pesos devueltos y el resultado anterior conserva su contexto. | FR-005–FR-007, RNF-004, AC-005–AC-007 |
| SC-004 | Cada categoría contractual de error y cada fallo simulado tiene estado y mensaje en español. Las dos exportaciones conservan el 100 % de identificadores y pesos del resultado de prueba. | FR-008, FR-009, AC-008–AC-011 |
| SC-005 | Los flujos principales se completan a 320 y 1280 píxeles CSS y mediante teclado. Se comprueban foco, contraste, anuncios y equivalentes textuales de ambos gráficos. | FR-001, FR-005, FR-008–FR-010, RNF-003, AC-001, AC-005, AC-009, AC-012 |
| SC-006 | Las pruebas observan cero persistencias del CSV, cero envíos fuera del servicio y cero ejecuciones de contenido externo al probar entradas y respuestas maliciosas. | RNF-001, RNF-002, RNF-006, AC-005, AC-010 |
| SC-007 | Desde una red externa se abre el panel, se obtiene un resultado de ejemplo por HTTPS sin autenticación y se comprueban los dos enlaces públicos. | FR-004, FR-010, RNF-001, RNF-006, AC-003, AC-012 |
| SC-008 | CI demuestra el bloqueo por cobertura ausente o inferior al 80 % de líneas en cualquiera de los componentes críticos. La revisión candidata aporta la medición por componente y la evidencia constitucional de publicación. Una prueba del flujo demuestra promoción automática con etiqueta aprobada, CI superado y candidata verificada por HTTPS para la misma revisión. También demuestra que una etiqueta sin aprobar, un control fallido, evidencia ausente o evidencia de otra revisión bloquean la promoción. | RNF-005, RNF-006 |

## Supuestos

- La API es la entrega obligatoria de la evaluación. El panel es complementario y sus historias P1 componen el flujo básico. Exportación y acceso técnico son incrementos del mismo alcance y se pueden aceptar por separado.
- Para resolver la discrepancia con la descripción inicial, prevalecen [RM-003 y FR-007 de la especificación del servicio](../001-portfolio-optimization-api/spec.md) y el [contrato OpenAPI](../001-portfolio-optimization-api/contracts/openapi.json). El servicio admite un tope directo de volatilidad en decimal y devuelve exclusivamente `optimal_portfolio`. La ayuda sobre aversión al riesgo y el coeficiente de penalización requerirían otro modelo y quedan fuera del alcance. Publicar las métricas internas, observaciones, detalles de convergencia o advertencias requiere una ampliación contractual independiente. No se presume aprobada.
- Se toma el [CSV sintético de 12 activos del repositorio](../../tests/fixtures/assessment_like_returns.csv) como candidato para la descarga. Su éxito con los parámetros iniciales forma parte de la aceptación.
- Las URL públicas exactas de servicio, documentación y repositorio deben confirmarse antes de publicar el panel. El aviso a los cinco segundos, los anchos de prueba y la meta de dos minutos son criterios de aceptación propuestos para completar los requisitos de experiencia.
- La planificación resolverá framework, librerías de gráficos, estilos, compilación, arquitectura de despliegue, presupuestos de recursos y verificación de tolerancias. El alcance excluye cuentas, autenticación, historial persistente, integración con brókeres, ejecución de inversiones, recomendaciones, mercado en tiempo real, backtesting, frontera eficiente, matriz de correlación, modelos alternativos y comparación de carteras.
