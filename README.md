# Portfolio Optimizer

API REST para una evaluación técnica. A partir de un CSV de retornos diarios,
estima la asignación que maximiza el retorno esperado dentro de los límites de
volatilidad anualizada y de peso por activo. Los resultados son estimaciones
históricas para análisis.

## Ejecutar en local

Instala Python 3.14.11 y uv. Desde la raíz del repositorio ejecuta:

```sh
uv sync --locked
uv run --locked uvicorn portfolio_optimizer.api.main:app --host 127.0.0.1 --port 8000
```

Consulta `http://127.0.0.1:8000/docs` o prueba la API con el CSV sintético del
repositorio:

```sh
curl -fsS http://127.0.0.1:8000/optimize-portfolio \
  -F 'file=@tests/fixtures/two_asset_returns.csv;type=text/csv' \
  -F 'risk_level=0' -F 'max_weight=0.60'
```

`POST /optimize-portfolio` recibe `multipart/form-data` y no exige autenticación.
La primera columna del CSV contiene fechas ISO. Las demás columnas contienen tickers
y retornos diarios en decimales. `risk_level` es la volatilidad anualizada máxima
en decimal y `max_weight` es el máximo peso por activo. La respuesta exitosa
contiene únicamente `optimal_portfolio`, con un peso decimal por ticker.

## Referencias del proyecto

- [Guía de validación, cobertura y pruebas manuales](specs/001-portfolio-optimization-api/quickstart.md)
- [Contrato OpenAPI](specs/001-portfolio-optimization-api/contracts/openapi.json)
- [Formulación matemática y limitaciones](docs/methodology.md)
- [Imagen OCI, configuración y despliegue](docs/deployment.md)
