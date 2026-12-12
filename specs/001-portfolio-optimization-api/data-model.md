# Modelo de datos — API de optimización de carteras

| Entidad | Atributos y validación | Relación |
|---------|------------------------|----------|
| Solicitud | Cuerpo multipart con exactamente un `file`, un `risk_level` y un `max_weight`. Parámetros finitos. Volatilidad anualizada máxima ≥ 0 en decimal y peso máximo en (0, 1]. | Da origen a un solo cálculo sin estado. |
| Activo | Identificador textual no vacío, exacto y único. Índice estable en orden de encabezado. | Una columna de R y un peso de salida por activo. |
| Observación | Fecha ISO única y un retorno diario decimal por activo. | Cada fecha válida aporta una fila común a R. |
| Muestra | R de forma T × N, T≥2 y N≥2. Registrar T después del descarte y N a partir del encabezado. | Se ordena por fecha. Solo se descarta la observación inicial con todos los campos de retorno vacíos. |
| Estimadores | Vector μ anual de longitud N y matriz Σ anual N × N. Ambos finitos. Σ es simétrica y PSD dentro de tolerancia. | Derivados de R con covarianza muestral y factor 252. |
| Problema | Estimadores, límite de volatilidad, tope uniforme, vector continuo y presupuesto unitario. | Factibilidad de asignación previa según `N × max_weight ≥ 1`. Verificación posterior del límite de riesgo. |
| Resultado | El objeto público contiene únicamente pesos por ticker en `optimal_portfolio`. Las métricas y la evidencia primal-dual son internas. | Solo se emite tras verificar solución y coherencia. |
| Error | Tipo HTTP, código estable y mensaje en español. | Resultado alternativo sin asignación. |

La exactitud decimal del tope de entrada se conserva hasta comprobar la factibilidad.
Retornos y estimadores operan en binary64 con la política de [investigación](research.md).
Los identificadores se preservan incluso para peso cero. Las propiedades de API y la
forma exacta de respuesta están en [OpenAPI](contracts/openapi.json).

## Ciclo de vida

Recibida → acotada y validada → muestra normalizada → problema factible →
resultado verificado → respuesta. Un rechazo termina la solicitud en su etapa y
libera los recursos. No se guardan archivos ni resultados, y los logs internos
registran únicamente señales operativas como categoría de error y duración.
