# Despliegue de Portfolio Optimizer

La candidata se construye como imagen OCI Linux amd64 para Cloud Run. El contenedor
ejecuta el servicio como usuario 65532, escucha en `0.0.0.0:$PORT` y usa el puerto
8080 por defecto. Cloud Run termina TLS y proporciona la URL HTTPS. La prueba de
arranque consulta `GET /health`; devuelve `{"status":"ok"}` cuando responde la API.
[Contrato del contenedor](https://docs.cloud.google.com/run/docs/container-contract)
· [Sondas de Cloud Run](https://docs.cloud.google.com/run/docs/configuring/instances/healthchecks).

## Verificación local de la imagen

```sh
docker build --platform linux/amd64 -t portfolio-optimizer:local .
docker run --rm --platform linux/amd64 -p 127.0.0.1:8080:8080 portfolio-optimizer:local
```

En otra terminal, comprueba `curl -fsS http://127.0.0.1:8080/health` y abre
`http://127.0.0.1:8080/docs`. Usa Tab para enfocar la operación de optimización y
Enter para expandirla. Activa **Try it out**, adjunta el CSV, completa los dos
parámetros y activa **Execute**. Los nombres de campos y la forma de la respuesta
se pueden cotejar en `/openapi.json`.

## Configuración de producción

- Un administrador habilita Cloud Run, Artifact Registry y la facturación. Configura
  el repositorio OCI, el acceso público sin autenticación del servicio y las
  identidades del flujo. Mantén el repositorio en la misma región del servicio.
- Crea el entorno protegido `production` en GitHub. Limita su uso a las etiquetas de
  publicación aprobadas. Configura `GCP_PROJECT`, `GCP_REGION`,
  `GCP_ARTIFACT_REPOSITORY`, `CLOUD_RUN_SERVICE`, `GCP_WORKLOAD_IDENTITY_PROVIDER`,
  `GCP_DEPLOY_SERVICE_ACCOUNT` y `CLOUD_RUN_RUNTIME_ACCOUNT` como variables del entorno.
- Vincula Workload Identity Federation al repositorio y al entorno `production`.
  Concede a la identidad de despliegue permiso de escritura en el repositorio OCI,
  permiso de desplegar en Cloud Run y permiso de actuar como la identidad de
  ejecución. La identidad de ejecución no requiere permisos de proyecto para los
  cálculos. La identidad de despliegue no administra la política pública del servicio.
  [Autenticación desde GitHub Actions](https://github.com/google-github-actions/auth#setting-up-workload-identity-federation)
  · [Permisos de despliegue](https://docs.cloud.google.com/run/docs/deploying#required_roles).
- Configuración inicial de Cloud Run con 1 vCPU, 512 MiB, concurrencia 1, mínimo 0,
  máximo 2 instancias y timeout de 30 s. Un servicio escalado a cero puede tener
  latencia de arranque. Cloud Run puede generar errores de plataforma con su propio
  formato antes de que la solicitud llegue a la API.
- La aplicación lee `MAX_FILE_BYTES`, `MAX_BODY_BYTES`, `MAX_ROWS`, `MAX_ASSETS`,
  `RECEIVE_TIMEOUT_SECONDS`, `WORK_TIMEOUT_SECONDS` y
  `WORKER_STARTUP_TIMEOUT_SECONDS`. Los valores iniciales son 4 MiB, 5 MiB,
  10 000 filas, 64 activos, 10 s, 5 s y 25 s, respectivamente. La primera
  optimización inicia un proceso aislado y carga las dependencias científicas.
  Las solicitudes posteriores reutilizan ese proceso de forma secuencial.
  El servicio destruye el proceso si vence el plazo de trabajo y lo vuelve
  a iniciar en la siguiente solicitud.

## Publicación y reversión

Tras completar las comprobaciones de la candidata y registrar sus evidencias,
ejecuta manualmente el workflow **Release** sobre la etiqueta de versión. El workflow
repite CI, escanea la imagen y bloquea la publicación si el análisis falla o
encuentra vulnerabilidades altas o críticas. Publica la imagen versionada, despliega
el digest de esa imagen y consulta la salud por HTTPS sin credenciales. Guarda el
digest, la URL y la revisión de Cloud Run junto con la evidencia de aceptación.
Completa la prueba externa con el CSV íntegro siguiendo la
[guía de validación](../specs/001-portfolio-optimization-api/quickstart.md).

Antes de desplegar, registra la revisión que recibe tráfico. Si una revisión requiere
reversión, vuelve a asignar el tráfico a la revisión anterior y confirma salud y
optimización por HTTPS.

```sh
gcloud run services update-traffic "$SERVICE" --project "$PROJECT" --region "$REGION" \
  --to-revisions="$PREVIOUS_REVISION=100"
```

[Gestión de tráfico y reversión en Cloud Run](https://docs.cloud.google.com/run/docs/rollouts-rollbacks-traffic-migration).
