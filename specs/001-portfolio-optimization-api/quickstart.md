# Guía de validación — API de optimización de carteras

El flujo local de optimización requiere Python 3.14.11, uv y curl. Ejecute los
comandos desde la raíz del proyecto.

```bash
uv sync --locked
uv run --locked ruff format --check src tests scripts
uv run --locked ruff check src tests scripts
uv run --locked mypy src
uv run --locked coverage erase
uv run --locked coverage run -m pytest
uv run --locked coverage combine --keep
uv run --locked coverage report --show-missing
uv run --locked coverage json -o coverage.json
uv run --locked python scripts/check_critical_coverage.py coverage.json
uv run --locked uvicorn portfolio_optimizer.api.main:app --host 127.0.0.1 --port 8000
```

El informe local facilita la inspección. CI aplica el mínimo de 80 % de líneas
a cada grupo del [plan](plan.md) y publica ramas. La suite utiliza datos locales.
Para el flujo manual, use `tests/fixtures/two_asset_returns.csv`, que reproduce
el ejemplo de la especificación. Para comprobar 12 activos en local, use
`tests/fixtures/assessment_like_returns.csv` con los parámetros de evaluación.
Mantenga el CSV completo de la evaluación fuera del repositorio y proporcione
su ruta local al ejecutar la comprobación externa.

```bash
curl -fsS http://127.0.0.1:8000/optimize-portfolio \
  -F 'file=@tests/fixtures/two_asset_returns.csv;type=text/csv' \
  -F 'risk_level=0' -F 'max_weight=0.60'
curl -isS http://127.0.0.1:8000/optimize-portfolio \
  -F 'file=@tests/fixtures/two_asset_returns.csv;type=text/csv' \
  -F 'risk_level=1.0' -F 'max_weight=0.15'
```

- El caso válido devuelve HTTP 200 y únicamente `optimal_portfolio` con 0.5 por activo dentro de la tolerancia.
  Como comprobación independiente con el CSV, el retorno es 0.252 y la
  volatilidad es cero dentro de las tolerancias.
- La segunda solicitud devuelve HTTP 422 y `infeasible_constraints`. Probar además
  una fila inicial con `NaN`, que debe devolver `invalid_numeric_data`.
- Use también los ejemplos de límite activo e inviabilidad por riesgo de
  [D-02](research.md#d-02--maximización-de-retorno-con-límite-de-volatilidad).
  Recalcule la volatilidad con el CSV y los pesos de la respuesta.
- En la validación de US-007, ejecutar en `/docs` el caso válido con teclado y cotejar campos, estados y
  mensajes con el [contrato](contracts/openapi.json). Verificar la correspondencia
  entre el esquema expuesto por el servicio y el contrato versionado.
- Ejecutar la carga y las pruebas de límites de D-04/D-05 en el contenedor.
  Registrar revisión, configuración, límites, latencias y pico de memoria.
  Comprobar que el proceso interrumpido termina realmente y libera capacidad.

```bash
docker build --platform linux/amd64 --tag portfolio-optimizer:local .
uv run --locked python scripts/benchmark_api.py --image portfolio-optimizer:local
```

La medición requiere Docker con cgroup v2. El script arranca un contenedor de
1 vCPU y 512 MiB, hace una solicitud de calentamiento, mide 20 solicitudes
de referencia y consulta el pico de memoria del cgroup. También prueba 64 activos
por 10 000 filas y comprueba el rechazo de excesos. El contenedor de prueba
se elimina al terminar.

## Verificación de la revisión pública

Usar la URL HTTPS de la revisión candidata. Desde fuera del entorno de despliegue,
abrir `/docs`, comprobar `/health` y enviar el CSV completo de la evaluación.
Asignar a `PORTFOLIO_API_URL` la URL sin barra final y usar `assessment-returns.csv`
como ruta local al CSV. La prueba se realiza sin credenciales.

```bash
curl -fsS "${PORTFOLIO_API_URL}/health"
curl -fsS "${PORTFOLIO_API_URL}/optimize-portfolio" \
  -F 'file=@assessment-returns.csv;type=text/csv' \
  -F 'risk_level=1.0' -F 'max_weight=0.15'
```

Confirmar que la respuesta contiene solo `optimal_portfolio` con 12 pesos finitos,
suma unitaria, peso por activo ≤0.15 y volatilidad anualizada ≤1.0 dentro de las
tolerancias. Recalcular las métricas desde el CSV para SC-001 y SC-006. Conservar evidencia de revisión y estado de CI sin adjuntar
datasets privados ni sus retornos. Registrar el efecto del arranque en frío y los
posibles errores generados por la plataforma fuera de la aplicación.
