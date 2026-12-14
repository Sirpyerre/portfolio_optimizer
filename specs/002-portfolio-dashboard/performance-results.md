# Resultados de rendimiento del panel

Mediciones del 14 de diciembre de 2026 sobre el árbol de trabajo basado en `ad737d4`. El insumo utilizado es el CSV sintético del repositorio, de 12 activos y 25 observaciones. La evaluación con el CSV completo queda pendiente.

| Escenario | Resultado observado |
|-----------|---------------------|
| Chromium móvil simulado, CPU 4× más lenta, 1,6 Mbps y 150 ms | Cinco cargas con caché deshabilitada entre 1,75 s y 1,90 s hasta la hidratación. Presupuesto de 3 s cumplido en la muestra. |
| Veinte respuestas controladas de 64 activos | p95 de 13,5 ms desde la respuesta hasta la actualización comprobada de la tabla. Se midió el DOM, con los gráficos cargados bajo demanda. |
| Cinco reemplazos de archivo y resultado | Heap de JavaScript tras recolección de basura entre 3,14 y 3,76 MB. La muestra es breve y no demuestra ausencia de retención. Los recursos registrados sumaron 776 621 bytes de transferencia en la sesión medida. |
| API Linux amd64 bajo Docker Desktop y emulación, 0,1 CPU y 512 MiB | Dos intentos agotaron el plazo inicial de 30 s. Con 90 s para alcanzar salud, el contenedor respondió a esa comprobación y el ejemplo devolvió HTTP 503 con `resource_limit_exceeded` durante el calentamiento. Latencia p95, pico de memoria, carga límite y recuperación pendientes para este presupuesto. |

Imagen local `sha256:d488d32e74ffcf52116ab28599f01110e08f633fb75c91f3f0d1a36795e3485e`. La emulación forma parte del entorno medido. Se requiere una repetición en Linux nativo o en el destino candidato para tomar la decisión de alojamiento y verificar arranque en frío, capacidad y CORS.

Para repetir desde la raíz, construir la imagen con `docker build --platform linux/amd64 --tag portfolio-optimizer:dashboard-local .` y ejecutar `.venv/bin/python scripts/benchmark_api.py --dashboard --image portfolio-optimizer:dashboard-local`. Desde `frontend/`, ejecutar `DASHBOARD_BENCHMARK=1 npm run test:e2e -- performance.spec.ts`.
