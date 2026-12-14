# Arquitectura del panel

El HTML estático contiene título, ayuda y enlaces. Una isla React coordina archivo, configuración, estado, respuesta y exportación. La dirección es componentes de presentación → orquestación de la solicitud → cliente HTTP y validación de contrato → API pública. Los gráficos reciben un modelo de presentación derivado del resultado y se cargan tras el éxito. Las reglas financieras permanecen en el dominio Python y sus pruebas se ejecutan sin FastAPI ni interfaz gráfica.

| Límite | Responsabilidad prevista |
|--------|--------------------------|
| `frontend/src/pages/` | Página estática Astro, idioma español y enlaces externos. |
| `frontend/src/components/` | Formulario, estados accesibles, tabla, gráficos y descargas. |
| `frontend/src/optimization/` | `client.ts` transporte y aborto, `response.ts` validación y errores, `validation.ts` campos y advertencia, `state.ts` coordinación, `export.ts` serialización. Mantener dependencias en una dirección. |
| `src/portfolio_optimizer/api/` | HTTP y serialización. Integración CORS acotada a esta capa y a la configuración. |
| `src/portfolio_optimizer/application/` | Validación e ingestión del CSV y orquestación existentes. |
| `src/portfolio_optimizer/domain/` | Estimadores, restricciones y solución matemática existentes e independientes de HTTP. |
| `src/portfolio_optimizer/infrastructure/` | Límites, ejecución aislada, configuración y entorno existentes. |

El selector usa un objeto `File` transitorio. El reconocimiento opcional del encabezado lee un prefijo acotado y muestra una advertencia solo si identifica un encabezado completo e inequívoco, compatible con CSV con comillas. Se envía el archivo original. Cada envío captura parámetros y archivo antes de abrir la petición; el controlador conserva un intento activo y descarta una finalización que ya no corresponde a ese intento. Al desmontar o expirar, cancela el cliente, sin prometer que el servidor haya cancelado su trabajo. El plazo de servidor sigue siendo independiente.

La representación del resultado retiene el cuerpo JSON recibido y una vista validada para gráficos y exportación. Los gráficos y alertas reciben texto, con tooltip de texto enriquecido sin HTML. Se evita convertir identificadores en propiedades de prototipo durante la transformación. El CSV debe preservar valores e identificadores con las comillas y escapes propios del formato. Indicar al descargar que se importe «Activo» como texto cuando se use una hoja de cálculo, pues el consumidor podría interpretar un identificador como fórmula. Prefijar caracteres cambiaría el dato exportado. Revocar las URL de objeto tras completar las descargas.

La compilación toma `PUBLIC_API_BASE_URL` y `PUBLIC_REPOSITORY_URL` de configuración externa pública. La URL de documentación deriva de la base y `/docs`. Validar HTTPS en producción y origen HTTP local únicamente en desarrollo. Los cambios de configuración pública requieren recompilar. La [especificación de integración](contracts/dashboard-integration.md) define los comportamientos observables.
