# Contrato de integración y presentación

La [API OpenAPI vigente](../../001-portfolio-optimization-api/contracts/openapi.json) es la referencia canónica para esquemas, parámetros y códigos. El panel no publica endpoints propios.

| Interfaz | Garantía |
|----------|----------|
| `POST /optimize-portfolio` | `multipart/form-data` generado por el navegador con `file` original, `risk_level` decimal y `max_weight` decimal. Se omiten credenciales y cabeceras personalizadas. 15 % se serializa como `0.15`, y el valor inicial de riesgo como `1.0`. |
| HTTP 200 | Cuerpo JSON con la única propiedad `optimal_portfolio`. Validar un mapa con al menos dos pesos finitos antes de aceptar. Conservar el cuerpo original para la descarga JSON. |
| 400, 413, 415, 422 | Traducir el código contractual a mensaje en español y corrección. Para `resource_limit_exceeded`, distinguir tamaño o dimensiones. |
| 500, 503 | Distinguir fallo del servicio o de optimización y servicio temporalmente no disponible. Para 502/504 de plataforma, mostrar indisponibilidad aun si el cuerpo es HTML. |
| Transporte y cuerpo inválido | Un fallo de fetch sin respuesta visible se trata como comunicación, sin atribuirlo a CORS o suspensión. Un 200 con cuerpo fuera de contrato es fallo de respuesta. Nunca presentar su cuerpo como HTML. |
| Espera | Tras cinco segundos, anunciar posible arranque. Plazo de cliente de 90 segundos para el candidato Render. Al vencer, habilitar un nuevo intento manual. Mantener la configuración y el último éxito. |
| Exportación | JSON con el cuerpo de éxito. CSV UTF-8 con «Activo» y «Peso» y una fila por activo, en decimal sin redondeo de presentación. Preservar el identificador exacto con escape CSV y conservar pesos cero. |
| Recursos públicos | `GET /health` para validación de despliegue y `GET /docs` para evaluadores. El panel no sondea en segundo plano ni reenvía automáticamente datasets. |

La respuesta de plataforma puede carecer de CORS durante el inicio. Verificar arranque en el proveedor y ofrecer reintento claro si una solicitud no alcanza la aplicación. El panel no infiere éxito ni disponibilidad a partir del tiempo transcurrido.
