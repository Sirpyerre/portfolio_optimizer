# Modelo de datos transitorio

| Entidad | Campos previstos | Validación y relación |
|---------|------------------|-----------------------|
| `SelectedFile` | `file`, `name`, `size`, `assetCountHint` opcional | El archivo original es la entrada. El conteo orientativo solo existe si se pudo interpretar el encabezado. |
| `DraftConfiguration` | `selectedFile`, `riskLimitInput`, `maxWeightPercentInput` | Mantener los textos durante edición. Riesgo finito ≥0 y porcentaje finito en (0, 100]. Convertir unidades sin redondeo visual. |
| `OptimizationAttempt` | `requestId`, `file`, `riskLevel`, `maxWeight`, `startedAt` | Captura inmutable. Un intento pendiente por panel. |
| `OptimizationResult` | `requestId`, `fileName`, `fileSize`, `riskLevel`, `maxWeight`, `responseText`, `allocations` | Un resultado por respuesta válida. El resultado retiene metadatos del archivo y descarta la referencia al contenido de la solicitud al finalizar. |
| `AssetAllocation` | `assetId`, `weight` | Identificador literal y peso decimal finito; conservar el cero. La vista deriva porcentaje, orden y comparación de presentación. |
| `OptimizationError` | `kind`, `code` opcional, `message` | Categorías internas `input`, `validation`, `optimization`, `network`, `unavailable`, `invalidResponse`. Solo mensajes aptos para usuario. |

Sin persistencia. La configuración y el último éxito tienen ciclos de vida independientes. El panel pasa de vacío a seleccionado, luego a inválido o pendiente. Pendiente puede anunciar demora, y termina en éxito o fallo. Divergencia entre la captura y los controles actuales marca el resultado anterior, incluida una sustitución por otro archivo del mismo nombre. En un nuevo éxito se sustituyen juntos respuesta, datos y contexto.
