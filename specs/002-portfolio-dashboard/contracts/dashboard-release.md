# Contrato de publicación del panel

**Requisitos** RNF-006, SC-007 y SC-008. **Alcance** Artefacto estático del panel. El servicio de optimización tiene su propio despliegue.

| Registro | Identidad y verificación |
|----------|--------------------------|
| Autorización | Etiqueta `dashboard-v*` protegida, creada por un responsable autorizado, con destino inmutable a un SHA elegible de `main`. La protección de la etiqueta y su destino deben seguir vigentes al promover. |
| Candidata | SHA, identificador de ejecución CI, configuración pública fijada, digest SHA-256 del paquete estático y manifiesto con hashes de los archivos. Incluir en la salida un marcador público con la revisión de Git para verificarla por HTTPS. |
| Evidencia | Misma etiqueta, SHA, digest y ejecución. Controles de CI aprobados, URL e identificador del despliegue de vista previa, y resultados de las comprobaciones HTTPS. |
| Producción | Despliegue Pages con los mismos archivos verificados, identificado por etiqueta, SHA y digest. Guardar URL e identificador del despliegue vigente y de su predecesor. |

## Secuencia

1. El workflow previsto `.github/workflows/dashboard-release.yml` responde al evento de creación de la etiqueta protegida. Resuelve el SHA de commit, verifica reglas y elegibilidad y ejecuta CI para esa revisión. Una ejecución de rama, una etiqueta movida o una etiqueta fuera de la política quedan excluidas de la promoción. Los controles se ejecutan sin credenciales de despliegue.
2. Con CI exitoso, compilar con dependencias fijadas y configuración pública validada. Guardar el paquete y registrar el digest. En el trabajo de despliegue, verificar el digest antes de extraer y cargar los archivos con Wrangler a la rama de vista previa `candidate`. Usar una sola ejecución de publicación activa para que el alias de la candidata no cambie entre carga y verificación. Restringir las credenciales a los trabajos de despliegue autorizados.
3. Verificar por HTTPS el alias aprobado de la candidata, su marcador de revisión y la identidad del despliegue en Pages. Probar el formulario con el CSV sintético, pesos, enlaces, salud de la API y cabeceras CSP y CORS. La API permite explícitamente el origen fijo de la candidata y el de producción. Guardar los resultados con su SHA y digest. Los destinos de vista previa y producción usan la misma configuración pública del panel.
4. Con evidencia válida de esa ejecución, comprobar de nuevo la etiqueta y el artefacto y cargar los mismos archivos a la rama de producción configurada. La publicación se ejecuta sin recompilar. Verificar la revisión, salud y recorrido HTTPS en producción. Registrar el resultado y conservar el despliegue aprobado anterior para reversión ante fallos posteriores.

## Resultados de control

| Caso | Resultado esperado |
|------|--------------------|
| Etiqueta aprobada, CI exitoso, candidata HTTPS verificada y mismo artefacto | Promoción automática una vez y registro del despliegue. |
| Etiqueta sin aprobar, ausente o movida | No se promueve. |
| CI fallido, cancelado o sin evidencia completa | No se promueve. |
| Verificación HTTPS fallida, ausente o de otra revisión o ejecución | No se promueve. |
| Paquete o manifiesto con digest diferente | No se promueve. |
| Reintento de una promoción ya completada | Verificar el despliegue registrado y evitar una segunda promoción del mismo artefacto. |
| Verificación pública posterior fallida | Restaurar el despliegue aprobado anterior y comprobarlo por HTTPS. |

[Reglas de etiquetas de GitHub](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets) · [Vistas previas de Pages](https://developers.cloudflare.com/pages/configuration/preview-deployments/) · [Wrangler para Pages](https://developers.cloudflare.com/workers/wrangler/commands/pages/).
