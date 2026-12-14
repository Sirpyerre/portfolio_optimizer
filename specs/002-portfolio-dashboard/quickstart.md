# Inicio local y verificación

## Preparación

Desde la raíz del repositorio, tener el entorno Python definido por `uv.lock`, Docker para paridad de despliegue y la versión Node LTS fijada al implementar el panel. Los comandos locales de `frontend/` incluyen el flujo MVP.

```sh
uv sync --locked
uv run --locked uvicorn portfolio_optimizer.api.main:app --host 127.0.0.1 --port 8000
```

En desarrollo, Astro reenvía la optimización a la API local en `127.0.0.1:8000` desde el mismo origen del panel, incluso si cambia su puerto. Para una URL de API distinta o una compilación estática servida desde otro origen, configurar `CORS_ALLOWED_ORIGINS` con los orígenes exactos separados por coma. En otra terminal:

```sh
cd frontend
npm ci
PUBLIC_API_BASE_URL=http://127.0.0.1:8000 npm run dev -- --host 127.0.0.1
```

Para habilitar el enlace al repositorio, configurar `PUBLIC_REPOSITORY_URL` con la URL pública confirmada. Para validar la API sin panel, usar la [guía del servicio](../001-portfolio-optimization-api/quickstart.md). Para ejecutar el contenedor existente, seguir la sección local de [despliegue](../../docs/deployment.md). Compose puede incorporarse si se necesita repetir ambos procesos y su configuración; dos comandos bastan para el flujo previsto.

## Validación

1. Abrir el panel, confirmar idioma y navegar con teclado. Descargar el ejemplo y cargarlo con ambos mecanismos. Optimizar con 1.0 y 15 %, y cotejar el multipart con el [contrato](contracts/dashboard-integration.md).
2. Comparar la respuesta de red con el resumen, las barras, la dona, la tabla. Comprobar también las exportaciones JSON y CSV. Cambiar el archivo y confirmar el etiquetado del resultado anterior. Probar 15 % con seis activos y verificar que el aviso conserva carácter orientativo.
3. Ejecutar `npm run check`, `npm run lint`, `npm run test:coverage`, `npm run build` y `npm run test:e2e` desde `frontend/`. Instalar previamente Chromium con `npx playwright install chromium`. La prueba de navegador inicia la API local y el sitio estático, y requiere que `uv sync --locked` se haya ejecutado en la raíz. Ejecutar la suite backend documentada. La [estrategia de validación](validation.md) define escenarios, cobertura, seguridad y medición.
4. Desde una red externa, abrir el panel y las dos referencias públicas, verificar `GET /health` y ejecutar el ejemplo. Hacer la prueba de arranque en frío según el entorno objetivo.

## Publicación candidata y promoción

1. Aprovisionar Cloudflare Pages Direct Upload con rama de producción `main` y alias fijo de vista previa `candidate`. Configurar en GitHub las variables públicas del proyecto y el token de despliegue únicamente en el entorno del workflow de publicación. Deshabilitar rutas de publicación por cambios de rama. Autorizar por CORS el origen HTTPS exacto de la candidata y el del sitio final. [Direct Upload con CI](https://developers.cloudflare.com/pages/how-to/use-direct-upload-with-continuous-integration/).
2. Configurar la API en el servicio ya validado. Para probar Render, usar el Dockerfile de raíz, `0.0.0.0:$PORT`, usuario no root y `/health`. Si Render falla los criterios, registrar el resultado y usar Cloud Run si cumple. Confirmar la URL antes de compilar el panel. [Render Docker](https://render.com/docs/docker) · [Comprobaciones de salud](https://render.com/docs/health-checks).
3. Tras revisar la revisión elegible y su evidencia, el responsable autorizado crea una etiqueta `dashboard-v*` protegida que apunta al SHA aprobado. Comprobar que GitHub Actions ejecuta CI sobre ese SHA, conserva el artefacto de `frontend/dist` con su manifiesto, despliega la candidata HTTPS y prueba el flujo del CSV sintético y los enlaces antes de subir los mismos archivos a producción. Correlacionar etiqueta, SHA, digest, verificación y despliegues conforme al [contrato](contracts/dashboard-release.md).
4. En la prueba del flujo de publicación, simular CI fallido, etiqueta no aprobada y evidencia ausente o ajena para confirmar que producción conserva su despliegue. Tras la promoción válida, verificar desde fuera el sitio, la optimización y el identificador de revisión. Ante fallo posterior a la promoción, restaurar el despliegue aprobado anterior y repetir salud, CORS y optimización. [Reversión en Pages](https://developers.cloudflare.com/pages/configuration/rollbacks/).
