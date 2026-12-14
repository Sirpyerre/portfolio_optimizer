# Validación de la candidata v0.0.1

Validación local del 2026-12-12. El árbol de trabajo evaluado parte de `ad737d4`
y contiene cambios pendientes de commit. La imagen local Linux amd64 se identifica
por `sha256:3a6a4f5a582ff7e9fc7c1b9a7cfdfa056f0e99dbc97eaf6c187c64409545dbcc`.
La ejecución se hizo en Docker 28.3.2 sobre ARM64 con cgroup v2. El digest del
artefacto publicado y la URL se registrarán una vez ejecutado el despliegue.

## Comprobaciones locales

| Control | Resultado |
|---|---|
| Entorno limpio | Python 3.14.11, uv 0.11.24 y `uv sync --locked`. 76 pruebas pasaron. |
| Calidad | Ruff, mypy, actionlint y `git diff --check` pasaron. |
| Cobertura | Cada grupo crítico supera el 80 % de líneas. Se midieron ramas en los seis grupos. |
| Auditoría del lockfile | pip-audit 2.10.1 con hashes y exportación bloqueada. Sin vulnerabilidades conocidas detectadas. |
| Contrato HTTP | Salud, esquema y carga por teclado en Swagger verificados en local. Casos curl de dos activos con HTTP 200 y 422 y muestra sintética de 12 activos con HTTP 200. |

| Grupo | Líneas | Ramas |
|---|---:|---:|
| Cálculos financieros | 36/41 | 9/14 |
| Optimización | 68/70 | 25/28 |
| Restricciones | 41/43 | 13/18 |
| Validación de entradas | 112/122 | 28/34 |
| Preprocesamiento | 61/64 | 28/30 |
| Contrato de API | 47/49 | 2/4 |

## Rendimiento y límites

`scripts/benchmark_api.py` usó un contenedor de 1 vCPU y 512 MiB sin swap.
Tras una solicitud de calentamiento, se midieron 20 peticiones secuenciales con
12 activos y 550 filas. El p95 por rango más próximo fue **1.037 s** frente al
límite de 2 s. El pico del cgroup durante esa serie fue **120.19 MiB**. La
solicitud con 64 activos y 10 000 filas ocupó 2 885 117 bytes de cuerpo, terminó en
**1.452 s** y elevó el pico acumulado a **176.14 MiB**, frente al objetivo de
384 MiB. Un archivo de 4 MiB más un byte devolvió HTTP 413 y 10 001 filas
devolvieron HTTP 422. Ambos devolvieron `resource_limit_exceeded`.

## Trazabilidad

| Criterios | Evidencia |
|---|---|
| AC-001 y SC-001 | Solicitud sintética local. Verificación con el CSV completo pendiente. |
| AC-002–AC-009 y SC-002–SC-005 | Pruebas de integración y contrato para datos válidos, límites de riesgo y peso, rechazos, plazos y privacidad. |
| AC-010–AC-011 y SC-006 | Prueba de pesos serializados con un ticker de peso cero y recálculo con estadística muestral. Metodología y OpenAPI cotejados. |
| AC-012–AC-015 y SC-007–SC-008 | Pruebas analíticas, reproducibilidad, certificados, cobertura y rechazo de informes incompletos o insuficientes. |
| AC-016–AC-017 y SC-009 | Salud, OpenAPI, carga con teclado y optimización verificadas en local. Verificación pública por HTTPS pendiente. |
| AC-018–AC-019 y SC-010 | Límites y presupuestos verificados en Docker local. Aprobación y controles del artefacto publicado pendientes. |

## Escaneo de la imagen

Trivy 0.77.0 bloqueó la imagen Debian Bookworm. Detectó 26 hallazgos altos
y 2 críticos, incluidos casos sin corrección publicada. Entre los hallazgos están
`CVE-2023-45853` en `zlib1g` y `CVE-2025-47273` en `setuptools` del
sistema base. La auditoría del lockfile y el escaneo de la imagen cubren
superficies distintas.

La comparación con una imagen temporal basada en Debian Trixie 13.8 y
Python 3.14.11 también falló. Con la misma base de datos y política de Trivy
se detectaron 48 hallazgos altos y ninguno crítico. La imagen temporal se descartó. [Selección de severidad en Trivy](https://trivy.dev/docs/v0.77/guide/scanner/vulnerability/#severity-selection).

La candidata actual usa Wolfi fijada por digest y el paquete Python 3.14.11
fijado por versión. La instalación de la aplicación conserva `uv.lock` y la
ejecución como UID 65532. El registro de Wolfi resuelve las dependencias del
sistema durante la compilación. Se conserva el bloqueo de Trivy para
hallazgos altos y críticos.

La imagen Linux amd64 con manifiesto
`sha256:9880ddf53faad9238683a5e0675828ddeb81cf709996f0cf856673020b4e7023`
pasó el escaneo local de Trivy 0.77.0 el 14 de diciembre de 2026, con cero
hallazgos altos o críticos en Wolfi y Python. También pasó el benchmark de
la API con 1 CPU y 512 MiB en Docker Desktop. En 20
solicitudes calientes obtuvo un p95 de 0,89 s, un pico de 180,29 MiB con
la carga límite y los rechazos esperados HTTP 413 y 422. Los resultados
corresponden al presupuesto de la API con 1 CPU. Queda por confirmar
el resultado de GitHub Actions para el commit candidato.
[Documentación de Wolfi](https://www.chainguard.dev/docs/open-source/wolfi).

## Condiciones pendientes de publicación

- El remoto de GitHub está configurado. La aprobación de la etiqueta de
  publicación y la verificación del commit candidato siguen pendientes.
- El proyecto y el entorno `production` de Cloud Run y sus permisos siguen
  sin verificarse. Los valores e identidades necesarios están en la
  [guía de despliegue](deployment.md).
- Solo se localizaron los CSV de prueba del repositorio. El CSV completo de
  evaluación se necesita para el recálculo final y la verificación HTTPS.
- Las decisiones D-01–D-05 tienen aprobación registrada en
  [research.md](../specs/001-portfolio-optimization-api/research.md).
  La aprobación humana de la candidata y la ratificación formal de la
  constitución siguen pendientes de registro.
