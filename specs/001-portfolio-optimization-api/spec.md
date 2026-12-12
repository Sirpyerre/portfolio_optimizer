# Especificación de funcionalidad — API de optimización de carteras

**Rama** `main` al redactar la especificación

**Creada** 2026-12-12

**Estado** Borrador

**Entrada** Requisitos proporcionados para la evaluación técnica de Portfolio Optimizer.

El evaluador podrá enviar retornos diarios históricos a una API pública y obtener una
asignación que maximice el retorno esperado bajo las restricciones solicitadas.
El entregable principal es una URL HTTPS operativa. El modelo estima resultados a partir
de una muestra histórica para fines analíticos y de evaluación. El dashboard tendrá su
propia especificación después de completar la API.

## Aclaraciones

### Sesión 2026-12-12

- **Pregunta** ¿Qué cuenta como ausencia para descartar la primera observación?
  **Respuesta** Solo las celdas vacías. Se rechaza `NaN` en cualquier fila.

- **Pregunta** ¿Qué significa `risk_level`?
  **Respuesta** Tope de volatilidad anualizada en decimal. La inviabilidad
  comprobada devuelve un error.

- **Pregunta** ¿Qué campos devuelve una respuesta exitosa?
  **Respuesta** Solo `optimal_portfolio`, con todos los tickers y sus pesos.

## Escenarios de usuario y pruebas

Todas las historias son obligatorias para la entrega final. P1 cubre el flujo de
evaluación y sus protecciones esenciales. P2 amplía la comprobación e interpretación
del mismo contrato. Cada historia tiene su propia entrada y resultado observable.

### US-001 — Optimizar una cartera (P1)

El evaluador quiere obtener una asignación óptima enviando un CSV y parámetros.

- **AC-001** — **Dado** un CSV válido de 12 activos, **cuando** se envía al endpoint con
  `risk_level=1.0` y `max_weight=0.15`, **entonces** se recibe HTTP 200 con un peso
  finito por activo, suma unitaria y pesos dentro del intervalo permitido y volatilidad bajo el tope, dentro de tolerancia.
- **AC-002** — **Dado** un CSV con primera columna sin nombre, activos con espacios,
  fechas desordenadas y discontinuas, valores cero y notación científica, y la fecha
  más antigua con todos los retornos vacíos, **cuando** se procesa, **entonces** se
  ordenan las fechas, se omite solo esa primera observación y se conservan los nombres,
  los ceros y el valor decimal de los retornos en el cálculo y el conteo.

### US-002 — Limitar el riesgo (P2)

El evaluador quiere maximizar el retorno esperado bajo un límite de volatilidad.

- **AC-003** — **Dado** un CSV con óptimo analítico, **cuando** se solicita un
  tope factible, **entonces** la respuesta maximiza el retorno esperado y respeta
  el tope dentro de tolerancia. Un tope cero exige volatilidad cero.
- **AC-004** — **Dado** un tope inferior a la mínima volatilidad alcanzable,
  **cuando** se optimiza, **entonces** se devuelve HTTP 422 con
  `infeasible_constraints`. Elevar el tope con los mismos datos no disminuye
  el máximo retorno factible más allá de la tolerancia.

### US-003 — Limitar la concentración (P1)

El evaluador quiere fijar un tope uniforme y conocer si es compatible con la inversión total.

- **AC-005** — **Dados** cinco activos, **cuando** se solicita un tope de 0.15,
  **entonces** la entrada se rechaza como inviable antes de invocar la optimización.
- **AC-006** — **Dados** cuatro activos y un tope de 0.25, **cuando** se optimiza,
  **entonces** se devuelve 0.25 por activo dentro de la tolerancia. Un tope de 1
  también es válido. Los topes iguales a 0, superiores a 1 o no finitos se rechazan.

### US-004 — Recibir errores corregibles (P1)

El evaluador quiere identificar la causa de una solicitud rechazada.

- **AC-007** — **Dadas** entradas malformadas, incompletas, no numéricas, no finitas,
  duplicadas, insuficientes o de formato no admitido, **cuando** se envían,
  **entonces** se devuelve la categoría de error correspondiente y un mensaje en español
  que indica la corrección, con el estado HTTP documentado. Una fila inicial con todos
  los retornos escritos como `NaN` devuelve HTTP 422 y `invalid_numeric_data`.
- **AC-008** — **Dado** el exceso de un límite, un fallo de optimización o un fallo
  interno, **cuando** se procesa la solicitud, **entonces** se devuelve un error
  controlado de la categoría correspondiente, sin pesos de sustitución ni datos internos.
- **AC-009** — **Dado** contenido o nombres de archivo no confiables, **cuando** se
  procesan, **entonces** el contenido se trata como datos, el nombre no determina
  rutas y el CSV no aparece en almacenamiento persistente ni en logs.

### US-005 — Interpretar la asignación (P2)

- **AC-010** — **Dado** un óptimo con un activo de peso cero, **cuando** la petición
  se acepta, **entonces** `optimal_portfolio` es el único campo raíz y contiene
  todos los tickers. El recálculo con el CSV y los pesos verifica las métricas
  internas y el tope de riesgo.
- **AC-011** — **Dada** la documentación, **cuando** se consulta el método,
  **entonces** se indican unidades, límites estadísticos y carácter estimado.

### US-006 — Verificar la corrección matemática (P1)

El evaluador quiere comprobar que los resultados resuelven el problema definido.

- **AC-012** — **Dados** conjuntos pequeños con óptimos verificables analíticamente,
  **cuando** se ejecutan las pruebas automatizadas, **entonces** el retorno óptimo y
  las métricas coinciden con sus referencias independientes. Se incluyen covarianza
  singular, pesos en el límite, varianza cero y el caso de tope de volatilidad cero.
- **AC-013** — **Dadas** solicitudes válidas equivalentes sobre la misma configuración,
  **cuando** se repiten, **entonces** las soluciones son factibles y equivalentes
  dentro de las tolerancias. Si el óptimo es único, coinciden los pesos y métricas.
  Si hay varios óptimos, coinciden el retorno esperado óptimo y la factibilidad y cada conjunto
  de métricas es coherente con sus propios pesos.
- **AC-014** — **Dada** una revisión candidata, **cuando** CI verifica la suite,
  **entonces** bloquea la entrega si algún componente crítico carece de medición o
  queda por debajo del 80 % de líneas y publica cobertura de ramas si hay soporte.
- **AC-015** — **Dado** un cálculo con dimensiones inválidas, covarianza fuera de
  tolerancia o terminación inválida, **cuando** se valida el resultado,
  **entonces** se devuelve un fallo controlado. Una terminación favorable con
  pesos infactibles o métricas inconsistentes también se rechaza.

### US-007 — Acceder al servicio desplegado (P1)

El evaluador quiere probar el servicio sin instalarlo.

- **AC-016** — **Dada** la URL pública HTTPS, **cuando** se consulta `GET /health`
  y se envía la solicitud de AC-001, **entonces** el servicio sano y la solicitud
  válida devuelven HTTP 200 sin credenciales.
- **AC-017** — **Dada** la documentación OpenAPI interactiva, **cuando** el evaluador
  ejecuta el ejemplo o sigue las instrucciones locales en español, **entonces**
  puede reproducir el contrato, identificar sus límites y verificar la respuesta.
  Se comprueba el flujo con teclado donde aplique.
- **AC-018** — **Dados** los límites y la carga de referencia documentados,
  **cuando** se verifica el servicio para la publicación, **entonces** los casos dentro
  del presupuesto completan según lo previsto, los excesos reciben un fallo controlado
  y se registra el consumo frente a los objetivos de tiempo y memoria.
- **AC-019** — **Dada** una revisión candidata, **cuando** se publicaría el servicio,
  **entonces** se comprueban los controles de calidad y seguridad, la versión del
  artefacto y las aprobaciones aplicables según la constitución.

### Casos límite

| Caso | Comportamiento esperado | Aceptación |
|------|-------------------------|------------|
| Dos activos y dos filas completas | Se procesa si es factible. La covarianza singular por sí sola es admisible. | AC-012 |
| Menos de dos activos o de dos observaciones completas después del preprocesamiento | Se rechaza por datos insuficientes. | AC-007 |
| Fila más antigua parcialmente vacía o cualquier fila posterior con valores faltantes | Se rechaza por datos numéricos inválidos. | AC-007 |
| Fila inicial con todos los retornos igual a cero | Se conserva como observación completa. | AC-002 |
| Fechas repetidas, encabezados de activos repetidos, o fecha inválida incluso en una fila vacía | Se rechaza con la categoría correspondiente. | AC-007 |
| Retornos negativos, texto `NaN` o valores infinitos | Los negativos finitos se admiten. `NaN` e infinitos se rechazan incluso en la primera fila. | AC-002, AC-007 |
| Tope justo en el límite de factibilidad | La asignación uniforme es la única factible. | AC-006 |
| Activos idénticos, varianza cero o máximos empatados | Se acepta una solución válida y óptima según las reglas de equivalencia. | AC-012, AC-013 |
| Datos finitos que exceden la capacidad numérica o cálculo no fiable | Error controlado, sin asignación fabricada. | AC-008, AC-015 |
| Archivo o petición por encima de los límites publicados | Error de límite de recursos. | AC-008, AC-018 |

## Requisitos

### Requisitos funcionales

- **FR-001** — Exponer `POST /optimize-portfolio` sin autenticación. Recibir
  `multipart/form-data` con `file` (CSV), `risk_level` y `max_weight`, todos
  requeridos. Los parámetros numéricos deben ser finitos. El contrato conserva
  los nombres obligatorios de la evaluación.
- **FR-002** — Validar la estructura del CSV. La primera columna DEBE llamarse
  `Date` o tener encabezado vacío y contener fechas válidas únicas. Las siguientes
  columnas DEBEN tener identificadores únicos, conservar su texto original y
  admitir espacios. El universo se obtiene del encabezado y puede variar por solicitud.
- **FR-003** — Ordenar las fechas de menor a mayor. Omitir únicamente la primera
  observación cronológica cuando todas sus celdas de retorno estén vacías. Usar el mismo
  conjunto de filas completas para todos los activos. Los saltos de calendario
  se conservan. Se rechazan las demás ausencias. Se requieren dos activos y dos
  observaciones completas como mínimo.
- **FR-004** — Interpretar los retornos como números decimales ya calculados.
  Aceptar positivos, negativos, cero y notación científica. Rechazar texto inválido,
  `NaN` e infinitos en cualquier fila. Un cero cuenta como dato observado. Se prohíbe imputar
  retornos, recalcular cambios porcentuales o aplicar una división adicional por 100.
- **FR-005** — Aplicar las reglas de parámetros y factibilidad de RM-003 y RM-004.
  Rechazar restricciones inviables antes de ejecutar la optimización y mantener
  las restricciones originales durante todo el cálculo.
- **FR-006** — Calcular una solución de Markowitz para cada solicitud según los
  requisitos matemáticos. Un fallo de resolución o validación genera un error.
- **FR-007** — Devolver HTTP 200 y un objeto JSON con `optimal_portfolio`
  como único campo raíz. El mapa incluye todos los tickers originales y sus
  pesos decimales, incluidos ceros. Verificar métricas y convergencia internamente.
  Los errores mantienen el contrato FR-008.

- **FR-008** — Devolver errores sin respuestas de éxito parciales, con código estable
  en inglés y mensaje en español. En errores corregibles, indicar la corrección
  sin exponer datos sensibles. Se propone el siguiente contrato de proyecto,
  con envoltorio JSON `error.code` y `error.message`.

  | Causa | HTTP | Código |
  |-------|------|--------|
  | Campos faltantes, repetidos o parámetros inválidos | 400 | `invalid_parameters` |
  | CSV malformado, encabezado o fecha inválidos | 422 | `invalid_csv` |
  | Número malformado, ausente fuera de la excepción o no finito | 422 | `invalid_numeric_data` |
  | Menos de dos activos o menos de dos observaciones válidas | 422 | `insufficient_data` |
  | Fecha repetida | 422 | `duplicate_observation` |
  | Identificador de activo repetido | 422 | `duplicate_asset` |
  | Tope válido que impide la inversión total o una cartera dentro del límite de riesgo | 422 | `infeasible_constraints` |
  | Tipo de solicitud o archivo no admitido | 415 | `unsupported_format` |
  | Tamaño de solicitud o archivo excedido | 413 | `resource_limit_exceeded` |
  | Cantidad de filas o activos excedida | 422 | `resource_limit_exceeded` |
  | Presupuesto de ejecución agotado | 503 | `resource_limit_exceeded` |
  | Optimización o validación numérica fallida | 500 | `optimization_failed` |
  | Error interno inesperado | 500 | `internal_error` |

- **FR-009** — Publicar la URL HTTPS y `GET /health`. La verificación de salud es
  ligera y funciona sin cargar datos financieros ni ejecutar una optimización.
- **FR-010** — Proporcionar OpenAPI interactivo y documentación en español para
  ejecutar el servicio localmente, enviar el ejemplo, interpretar campos, errores,
  fórmulas, limitaciones y tolerancias, y verificar el despliegue y sus limitaciones.

### Entidades clave

| Entidad | Datos y relación |
|---------|------------------|
| Solicitud de optimización | Un archivo CSV y dos parámetros efectivos. Cada solicitud se resuelve de forma independiente. |
| Activo | Una columna de retornos y su identificador textual original. La respuesta contiene un peso por activo. |
| Observación histórica | Una fecha única y los retornos decimales diarios del universo completo después del preprocesamiento. |
| Muestra | Matriz común de T observaciones por N activos y metadatos de conteo. Datos transitorios de la solicitud. |
| Problema de optimización | Medias, covarianza, tope de volatilidad y tope de asignación, derivados de una solicitud. |
| Resultado | Mapa de pesos o error controlado. Métricas y convergencia de uso interno. |

### Restricciones y requisitos no funcionales

- **RNF-001** — Operar sin estado, sin base de datos ni autenticación. Tratar toda
  entrada como no confiable, sin ejecutar su contenido o usar nombres de archivo
  como rutas. Los CSV y sus retornos se procesan de forma transitoria y no se
  persisten ni se registran. Las respuestas excluyen trazas, credenciales, rutas
  internas y detalles sensibles.
- **RNF-002** — Establecer límites configurables y verificables para tamaño de
  solicitud y archivo, número de filas y activos, y recursos de ejecución. El
  plan fijará tiempo y memoria medibles, carga y entorno de referencia, manejo al
  alcanzar límites y verificación reproducible. El tamaño admisible debe permitir
  la entrada válida de la evaluación. La documentación publica los límites efectivos.
- **RNF-003** — Las pruebas automatizadas de cálculos, optimización, validación de
  entradas y restricciones, preprocesamiento y contratos DEBEN ser deterministas,
  aisladas y sin red externa. Se exige al menos 80 % de líneas por componente
  crítico, con bloqueo de CI ante cobertura insuficiente o ausente y medición e
  informe de ramas donde haya soporte. Las reglas y restricciones críticas requieren
  pruebas explícitas. La prueba pública de despliegue es una verificación separada.
- **RNF-004** — Usar nombres de campos, rutas, códigos y logs técnicos en inglés.
  Redactar mensajes, descripciones de OpenAPI e instrucciones para el evaluador en
  español. La documentación interactiva debe poder operarse con teclado donde
  aplique y seguir WCAG 2.2 AA en lo pertinente.
- **RNF-005** — Publicar un artefacto versionado y reproducible con configuración
  externa. La publicación requiere verificaciones de CI, escaneo de dependencias
  e imágenes aplicables, y aprobación humana trazable de fórmulas, arquitectura,
  cambios sensibles y dependencias mayores. Un control fallido requiere una
  excepción constitucional aprobada y vigente para publicar.

### Requisitos matemáticos

- **RM-001 — Estimación de retornos.** Para T filas completas y N activos en la
  matriz R, calcular `μ_diaria[i] = Σ_t R[t,i] / T` y
  `μ_anual[i] = 252 × μ_diaria[i]`. Es una estimación aritmética anualizada.
- **RM-002 — Covarianza muestral.** Calcular
  `Σ_diaria[i,j] = Σ_t ((R[t,i] − μ_diaria[i]) × (R[t,j] − μ_diaria[j])) / (T − 1)`
  y `Σ_anual = 252 × Σ_diaria`. La matriz DEBE ser N × N, finita, simétrica y
  semidefinida positiva dentro de tolerancias documentadas. Cualquier corrección
  numérica o regularización requiere justificación documentada y revisión humana.
  Una matriz singular o de rango deficiente es admisible si se verifica la solución.
- **RM-003 — Objetivo y límite de riesgo.** Maximizar `wᵀμ_anual` sujeto a
  RM-004 y a `√(wᵀΣ_anual w) ≤ risk_level`. El límite es finito y no negativo,
  en volatilidad anualizada decimal (0.15 representa 15 %). Verificar que no
  existe una cartera que satisfaga el límite antes de declarar inviabilidad.
  Una comprobación inconclusa se trata como fallo de optimización.
- **RM-004 — Factibilidad.** Con `w_max = max_weight`, exigir `0 < w_max ≤ 1`
  y verificar `N × w_max ≥ 1` antes de optimizar. La cartera satisface
  `Σ_i w[i] = 1` y `0 ≤ w[i] ≤ w_max`; los pesos son continuos, sin ventas en
  corto ni apalancamiento. La política numérica del límite debe distinguir error
  de representación de una infracción real.
- **RM-005 — Métricas.** Calcular `retorno = wᵀμ_anual`,
  `varianza = wᵀΣ_anual w` y `volatilidad = √varianza`. La volatilidad es la
  métrica de riesgo informada y la varianza determina la volatilidad que acota la cartera. Calcular todas
  las métricas con pesos sin redondear. Documentar precisión de salida, reglas
  de redondeo y tratamiento de varianza cercana a cero.
- **RM-006 — Verificación.** Comprobar dimensiones y finitud, generar una asignación
  inicial factible si el método lo exige, verificar la terminación, y verificar
  de forma independiente los pesos contra todas las restricciones originales y
  la coherencia del objetivo y las métricas. Usar tolerancias publicadas para factibilidad,
  estimadores, métricas y equivalencia. Ante terminación o verificación fallida,
  responder con error sin relajar restricciones ni sustituir los pesos.
- **RM-007 — Reproducibilidad.** Validar con muestras deterministas de resultado
  conocido o obtenido por cálculo independiente. En óptimos múltiples, comprobar
  factibilidad y retorno esperado equivalente, y recalcular las métricas para los pesos
  de cada respuesta. Cubrir topes activos, inviabilidad por riesgo y fallos de optimización.

El modelo estima medias y covarianza de la muestra. El objetivo es lineal y
la región factible es convexa con covarianza semidefinida positiva. [Markowitz, *Portfolio Selection*, 1952](https://doi.org/10.1111/j.1540-6261.1952.tb01525.x).

#### Caso de referencia para el contrato

Con `risk_level=0` y `max_weight=0.60`, el siguiente CSV tiene dos medias diarias
iguales a 0.001 y retornos centrados opuestos.

```csv
Date,ASSET_A,ASSET_B
2025-05-05,0.011,-0.009
2025-05-06,-0.009,0.011
```

Si `x` es el peso de ASSET_A, la varianza anual es
`252 × 0.0002 × (2x − 1)²`; el retorno anual esperado permanece en 0.252.
La única cartera factible bajo riesgo cero corresponde a `x=0.5`. Ambos pesos respetan el tope, la suma es 1,
la varianza y la volatilidad son 0 y el valor objetivo es 0.252. Para el ejemplo
de 12 activos, el contrato conserva los parámetros `risk_level=1.0` y
`max_weight=0.15` y calcula los resultados con su CSV correspondiente.

Respuesta de referencia para el CSV de dos activos.

```json
{
  "optimal_portfolio": {
    "ASSET_A": 0.5,
    "ASSET_B": 0.5
  }
}
```

Solicitud para el archivo de 12 activos de la evaluación, una vez publicada la URL.

```bash
curl -X POST "https://YOUR_SERVICE_URL/optimize-portfolio" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@returns.csv" \
  -F "risk_level=1.0" \
  -F "max_weight=0.15"
```

## Criterios de éxito

### Resultados medibles

La evidencia de aceptación se producirá durante la implementación y la verificación
del despliegue. La tabla vincula requisitos, criterios y escenarios.

| Criterio | Resultado verificable | Requisitos | Escenarios |
|----------|-----------------------|------------|------------|
| SC-001 | El evaluador obtiene HTTP 200 y 12 pesos finitos bajo el tope 0.15 con el ejemplo de evaluación. | FR-001, FR-005, FR-006, FR-007, RM-004, RM-006 | AC-001 |
| SC-002 | El conteo excluye solo la primera fila completamente ausente y los cálculos conservan ceros, retornos decimales e identificadores válidos. | FR-002, FR-003, FR-004 | AC-002 |
| SC-003 | Se obtiene el máximo retorno bajo el límite de volatilidad o se devuelve inviabilidad comprobada. Elevar el límite no reduce el máximo retorno. | RM-003, RM-007 | AC-003, AC-004 |
| SC-004 | Se rechaza el caso inviable antes de optimizar y se obtienen los pesos uniformes en el límite de factibilidad. | FR-005, RM-004 | AC-005, AC-006 |
| SC-005 | Las categorías de error devuelven el código, HTTP y mensaje documentados. Ninguna prueba de error devuelve asignaciones inventadas ni detalles sensibles. | FR-008, RNF-001, RNF-002, RM-006 | AC-007, AC-008, AC-009, AC-015 |
| SC-006 | La respuesta contiene solo el mapa de todos los activos, incluidos pesos cero. Se verifican las métricas internas y se documentan las limitaciones estadísticas. | FR-007, FR-010, RM-001, RM-002, RM-005, RM-006 | AC-010, AC-011 |
| SC-007 | Los casos analíticos coinciden con el óptimo y las solicitudes equivalentes cumplen los criterios numéricos de equivalencia. | FR-006, RM-001, RM-002, RM-003, RM-005, RM-006, RM-007 | AC-012, AC-013, AC-015 |
| SC-008 | Cada componente crítico registra al menos 80 % de líneas y se publica cobertura de ramas donde exista soporte. | RNF-003 | AC-014 |
| SC-009 | Desde una red externa se comprueba salud, optimización y acceso a OpenAPI por HTTPS. Los ejemplos documentados reproducen los resultados previstos. | FR-001, FR-009, FR-010, RNF-004 | AC-016, AC-017 |
| SC-010 | Se verifican los límites publicados, presupuestos y bloqueos de calidad y seguridad de la revisión candidata. | RNF-002, RNF-005 | AC-008, AC-018, AC-019 |

## Supuestos

- Se modela una asignación estática, totalmente invertida, sin ventas en corto ni
  apalancamiento. La unidad de tiempo es el día de negociación y la anualización
  usa 252 días. No se infieren precios, calendarios ni series adicionales.
- Los resultados se estiman a partir de retornos históricos, sin garantía de
  rendimiento futuro ni asesoramiento. Una muestra pequeña en relación con el
  universo puede producir estimaciones inestables o covarianza de rango deficiente.
  La documentación explica esta limitación.
- Se toma ISO `AAAA-MM-DD` como formato de fecha base, CSV con comas y punto
  decimal, y celdas vacías como representación de ausencia. «Inicial» se interpreta
  como la fecha cronológicamente más antigua, aun si el archivo llega desordenado.
  El período de mayo de 2023 a mayo de 2025 describe el insumo de la evaluación
  y no limita las fechas admitidas.
- Las propiedades y códigos JSON, el mapeo HTTP y el formato base del CSV son
  convenciones del proyecto. Debe revisarse con el archivo real de la evaluación
  si requiere codificaciones, variantes de fechas o convenciones adicionales.
- La documentación señala la limitación si `T ≤ N`, ya que el rango de la covarianza
  muestral centrada es como máximo `T − 1`. Esta condición no amplía el
  mínimo de datos ni garantiza estabilidad cuando `T > N`.
- La entrega no depende de fuentes externas de mercado. La comprobación del CSV
  completo y de la URL pública queda como evidencia de aceptación.

### Notas del enunciado y decisiones del proyecto

- La evaluación permite elegir la métrica de riesgo (volatilidad, VaR, CVaR, beta u
  otra), el criterio de optimalidad y el modelo (Markowitz, Black-Litterman,
  Rockafellar–Uryasev u otro). Esta funcionalidad elige volatilidad anualizada
  como métrica, máximo retorno esperado bajo el tope de riesgo como criterio y
  Markowitz como modelo.
- La respuesta exitosa contiene únicamente `optimal_portfolio`.

### Decisiones abiertas para planificación

- Fijar tolerancias diferenciadas para factibilidad, simetría y semidefinitud,
  varianza cercana a cero, optimalidad y coherencia de métricas, así como precisión
  de salida. Determinar con qué evidencia se acepta la optimalidad fuera de las
  muestras analíticas.
- Confirmar variantes de CSV requeridas por el insumo real y cerrar la política
  ante solicitudes con varios errores simultáneos. Confirmar los detalles de la respuesta de salud.
- Dimensionar límites, presupuesto y carga de referencia con el insumo de 12 activos
  y el entorno de evaluación. Seleccionar framework, organización del proyecto,
  método y configuración de optimización, dependencias y versiones, y configuración
  de despliegue en el plan. Registrar precedencia y justificación de las decisiones.

### Exclusiones explícitas

Quedan fuera el registro y la autenticación, bases de datos, persistencia de carteras,
datos de mercado en tiempo real, integración con brókeres, ejecución de inversiones,
Black-Litterman, CVaR, rebalanceo automático, costes de transacción, impuestos,
restricciones de liquidez o rotación, conversión de divisas, recomendaciones de inversión,
backtesting y generación de frontera eficiente. El dashboard gráfico se entregará como
una funcionalidad separada. Los controles de frontend propios del dashboard se aplicarán
en esa funcionalidad. Aquí se evalúa únicamente la interfaz OpenAPI aplicable.
