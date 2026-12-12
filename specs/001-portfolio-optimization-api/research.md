# Investigación y decisiones — API de optimización de carteras

Estas decisiones se proponen para revisión del propietario. La verificación del archivo
completo, los artefactos, el rendimiento y la publicación corresponde a la implementación.

## D-01 — Aplicación modular y dependencias

**Decisión** Python 3.14.11, FastAPI, Uvicorn, python-multipart, NumPy, SciPy y Clarabel. Usar uv
para resolver y fijar dependencias, pytest y coverage.py para pruebas y cobertura, Ruff
para formato y lint, mypy para análisis estático. Limitar el dominio a la biblioteca
estándar y las dependencias numéricas. Versionar el lockfile y fijar la imagen y las
herramientas de compilación. Validar ruedas binarias para Linux amd64 y el desarrollo
local, ejecutar la instalación bloqueada y auditar el árbol resuelto y la imagen antes
de aprobar la selección.

**Justificación** FastAPI ofrece contratos OpenAPI y documentación interactiva. NumPy
permite calcular la covarianza vectorizada y SciPy aporta estructuras dispersas para la formulación cónica de Clarabel.
Usar el módulo estándar `csv` preserva encabezados sin renombrarlos automáticamente
y evita una dependencia tabular adicional.

**Alternativas** Flask requeriría integrar documentación de contrato por separado.
pandas no es necesario para el flujo de lectura y cálculo acordado.
[FastAPI — archivos y formularios](https://fastapi.tiangolo.com/tutorial/request-files/).
[uv — sincronización y bloqueo](https://docs.astral.sh/uv/concepts/projects/sync/).

## D-02 — Maximización de retorno con límite de volatilidad

**Decisión** Usar Clarabel mediante su API Python para resolver el problema cónico
sin una capa de modelado adicional. SciPy aporta las matrices dispersas. La
función objetivo es lineal y minimiza `−μᵀw`. El límite de volatilidad anualizada
es L = risk_level en decimal. Mantener las restricciones presupuestarias y el
tope individual originales.

A partir de la matriz de retornos centrados C, formar
`B = √(252/(T−1)) C` y aplicar QR reducida a B para obtener el factor G tal que
`GᵀG = Σ_anual`. El cono impone `‖Gw‖₂ ≤ L`. No truncar el rango, añadir
regularización ni imponer una cota artificial al parámetro de riesgo. Para L=0,
modelar `Gw = 0` con un cono de igualdades. Si el producto decimal exacto
`N × max_weight = 1`, la única cartera candidata es uniforme. Aun en ese
caso se comprueba el riesgo; si lo excede de forma verificable, se rechaza.

**Justificación** Un solver cónico devuelve pesos y variables duales. La
formulación evita elevar L al cuadrado, trata la covarianza singular y permite
comprobar contradicciones y cotas independientemente del estado del solver.
[Clarabel — interfaz Python](https://clarabel.org/stable/python/getting_started_py/).
[Clarabel — parámetros](https://clarabel.org/stable/api_settings/).

### Verificación independiente

- En éxito, exigir estado Solved (o solución analítica para el caso unitario)
  y comprobar en unidades originales finitud, suma, límites y riesgo del vector
  que se serializa. Recalcular retorno, varianza y volatilidad. Comprobar la
  consistencia entre la forma cuadrática de la covarianza y el factor de riesgo.
- Comprobar optimalidad sobre el simplex acotado S. Para L>0, tomar el dual
  del cono (α, v) con α≥‖v‖₂. Todo punto factible cumple αL + vᵀGw≥0, así que
  `αL + max_{u∈S}(μ + Gᵀv)ᵀu` acota por arriba el retorno óptimo. Para L=0,
  usar el multiplicador libre v de la igualdad y omitir αL. Computar el máximo
  lineal llenando por coeficiente decreciente hasta alcanzar el presupuesto,
  con desempate por orden del encabezado. Validar signo y cono antes de usar
  el dual; un ajuste conservador al cono solo se admite dentro de tolerancia.
  Comparar la cota con el retorno de los pesos verificados.
- Declarar inviabilidad por riesgo solo con estado PrimalInfeasible y una cota
  independiente que separe los conjuntos. Del dual del cono obtener una
  dirección normalizada y con `‖y‖₂≤1`, orientada para minimizar `yᵀGu`
  sobre S y obtener una cota inferior de `min_{u∈S} ‖Gu‖₂`. Para L=0, obtener
  la dirección del multiplicador de igualdad y verificar la misma cota.
  Si la cota excede L con margen numérico, devolver HTTP 422. La inviabilidad
  de `N × max_weight < 1` se comprueba exactamente antes del solver.
- Un estado inexacto, una cota insuficiente o una comprobación marginal de
  inviabilidad produce optimization_failed, salvo vencimiento del plazo
  de ejecución, que corresponde a resource_limit_exceeded. Evitar declarar
  una cartera válida solo por obtener un estado favorable.

### Política numérica inicial

| Propiedad | Criterio |
|-----------|----------|
| Factibilidad previa | Comparar exactamente el decimal recibido de max_weight con el presupuesto antes de convertir a binary64. |
| Peso y suma | Tolerancia absoluta 1e-9. Reparar solo residuos de redondeo dentro de ese margen y volver a verificar todas las condiciones con los pesos finales. |
| Simetría y PSD | Con s=max(abs(Σ_ij)), error de simetría ≤1e-12·s y autovalor mínimo ≥−1e-10·s. Con s=0, comparar con cero. |
| Riesgo | Tolerancia 1e-10 + 1e-8·max(L, riesgo calculado), en volatilidad decimal. Usar la misma escala de margen para separar inviabilidad. El caso L=0 comprueba además el residuo de Gw. |
| Varianza casi cero | Solo una varianza negativa de magnitud ≤1e-12·s se lleva a cero. Fuera de tolerancia, devolver error. No alterar la matriz. |
| Optimalidad | Brecha entre la cota superior y el retorno de la cartera ≤1e-9 + 1e-8·max(abs(cota), abs(retorno)). Una brecha negativa material invalida la certificación. |
| Ejecución | Máximo inicial de 200 iteraciones. Usar tolerancias estrictas iniciales de 1e-9 para factibilidad y brecha del solver, y pasarle el tiempo restante del proceso aislado. |
| Equivalencia | En óptimo único comprobar pesos con 1e-7 absoluto. En óptimos múltiples comprobar factibilidad y retorno equivalente; las asignaciones y las volatilidades pueden diferir. Serializar pesos con precisión de ida y vuelta. |

Probar el límite activo con dos activos: A tiene retornos 0.02 y 0, B tiene
0 y 0. Con tope por activo 1 y L=√0.0504/2, el peso de A es 0.5
y el retorno anual esperado es 1.26. Con tope por activo 0.60 y L=0,
la restricción de riesgo es inviable porque A debe pesar al menos 0.40.
Para riesgo cero factible usar el CSV de retornos centrados opuestos de la
especificación. Ampliar la tolerancia requiere evidencia y aprobación humana.

**Alternativas** SLSQP con restricción cuadrática exigiría una verificación
adicional de infeasibilidad y manejo especial de la frontera de riesgo cero.
CVXPY modelaría el cono directamente con más dependencias. Se mantiene el
modelo de Markowitz y cambia la formulación del problema según la aclaración.

## D-03 — Entrada CSV y contrato HTTP

**Decisión** UTF-8 con BOM opcional, delimitador coma, comillas CSV convencionales,
saltos LF o CRLF, fecha estricta `AAAA-MM-DD` y punto decimal. Identificadores exactos
y únicos, sin normalizar espacios. Rechazar encabezados de activo vacíos o solo espacios,
anchos inconsistentes y fechas duplicadas. Al ordenar y validar, descartar solo la
fecha inicial con todas las celdas literalmente vacías. `NaN` e infinitos siempre
generan error. Admitir notación científica en retornos y parámetros. Documentar
`T ≤ N` como condición de limitación estadística.

**Precedencia** Tipo y límites de transporte mientras se recibe el cuerpo, estructura
multipart y campos, parámetros, estructura y límites CSV, fechas y duplicados,
retornos, mínimos de datos, factibilidad, cálculo. Para errores del mismo tipo
informar el primer hallazgo en orden de lectura. Mantener el mapeo de FR-008. Aceptar
partes de archivo CSV con tipo `text/csv`, `application/octet-stream` o sin tipo
explícito si el contenido puede validarse. El nombre del archivo carece de autoridad.
La muestra del enunciado encaja con esta política. El CSV completo aún debe comprobarse
en SC-001. Cualquier variante requerida se registra mediante cambio aprobado.

**Alternativas** Autodetectar separadores y fechas ampliaría la entrada a formatos
ambiguos. Inferir por extensión rechazaría cargas válidas y confiaría en metadatos
controlados por el cliente.

## D-04 — Ejecución acotada y despliegue HTTPS

**Decisión** Imagen OCI Linux amd64, usuario no root, servicio público en Cloud Run,
puerto `PORT` y TLS del proveedor. Configuración inicial propuesta de 1 vCPU, 512 MiB,
concurrencia 1 por instancia, 0 a 2 instancias y timeout exterior de 30 s. La
publicación requiere un proyecto con facturación habilitada, permisos de despliegue
y política que permita acceso público. Documentar el límite de instancias y los
arranques en frío. Mantener imagen y servicio portables a otro host OCI si cambia
la disponibilidad del proveedor.

Configurar 4 MiB para el archivo, 5 MiB para el cuerpo total, 10 000 filas de datos
antes de descartar ausencias y 64 activos. Aplicar conteo de bytes durante la recepción
aun sin Content-Length. Usar un parser multipart acotado en memoria, sin temporales
para el CSV. Limitar a una optimización por instancia y a un hilo numérico por proceso.
Acotar el ciclo de recepción de la aplicación a 10 s y el trabajo aislado a 5 s,
incluido el inicio del proceso. Terminar y recoger el proceso de trabajo ante plazo
agotado antes de liberar capacidad. El límite del proveedor es un respaldo exterior.
Los errores que produzca el proveedor antes de entregar la solicitud pueden tener
su propio formato, incluidos arranque, saturación o interrupción de plataforma.

**Alternativas** Un VPS exigiría administrar TLS y sistema. Un timeout HTTP sin parar
el trabajo permitiría que el cálculo continuara consumiendo recursos.
[Cloud Run — contrato del contenedor](https://docs.cloud.google.com/run/docs/container-contract).
[Cloud Run — tiempo límite](https://docs.cloud.google.com/run/docs/configuring/request-timeout).

## D-05 — Validación de entrega

**Decisión** Comprobar la suite sin red y efectuar una prueba HTTPS separada de la
revisión candidata. Carga de referencia inicial de 12 activos por 550 filas y
20 peticiones secuenciales después de calentar, p95 ≤ 2 s en el contenedor de 1 vCPU
y 512 MiB. Medir pico de memoria del contenedor completo ≤ 384 MiB durante dicho
ensayo y durante una carga válida en el límite publicado. Casos superiores al límite
deben fallar de manera controlada. Estas son metas del proyecto por verificar.

**Alternativas** Una media global ocultaría regresiones de módulos críticos. Un
ensayo de red dentro de la suite de CI haría depender la corrección de infraestructura
externa. Registrar resultados, entorno, revisión y datos de prueba por separado.

## Versiones candidatas verificadas

Se verificó en los registros que existen las siguientes versiones estables. La
compatibilidad de metadatos y la disponibilidad de ruedas numéricas se comprobaron
para CPython 3.14, Linux amd64 y macOS arm64. Clarabel publica ruedas abi3
compatibles para ambas plataformas. La resolución y el escaneo completos
quedan como controles de implementación.

| Uso | Versión propuesta | Fuente |
|-----|-------------------|--------|
| CPython | 3.14.11 | [Ciclo de soporte](https://www.python.org/doc/versions/) |
| FastAPI | 0.165.2 | [PyPI](https://pypi.org/project/fastapi/0.165.2/) |
| Uvicorn | 0.56.0 | [PyPI](https://pypi.org/project/uvicorn/0.56.0/) |
| python-multipart | 0.0.34 | [PyPI](https://pypi.org/project/python-multipart/0.0.34/) |
| NumPy | 2.5.5 | [PyPI](https://pypi.org/project/numpy/2.5.5/) |
| SciPy | 1.18.1 | [PyPI](https://pypi.org/project/scipy/1.18.1/) |
| Clarabel | 0.11.1 | [PyPI](https://pypi.org/project/clarabel/0.11.1/) |
| uv | 0.13.14 | [PyPI](https://pypi.org/project/uv/0.13.14/) |

FastAPI 0.165.2 se elige como parche estable con más tiempo de publicación que la
versión más reciente consultada. Su mínimo declarado para Starlette es 1.6.0 y para
Pydantic es 2.9.0. SciPy admite NumPy desde 2.0 y por debajo de 2.8. Revisar los
avisos del árbol exacto, incluidos Starlette y python-multipart. El aviso
GHSA-pp6c-gr5w-3c5g de python-multipart se corrigió en 0.0.27. Esto verifica ese
aviso particular. El lock completo, las herramientas de desarrollo y la imagen
deben verificarse y aprobarse al preparar la implementación.
[Avisos de Starlette](https://github.com/Kludex/starlette/security/advisories).
[Aviso de python-multipart](https://github.com/Kludex/python-multipart/security/advisories/GHSA-pp6c-gr5w-3c5g).

## Aprobación del propietario

El 2026-12-12 el propietario aprobó explícitamente D-01–D-05 en la conversación
de implementación de US-001 y US-002. La aprobación incluye formulación,
tolerancias, arquitectura, dependencias mayores y controles de seguridad y
ejecución. El resultado de las pruebas, auditorías y mediciones se verificará
por separado.
