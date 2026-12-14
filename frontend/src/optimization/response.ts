import { OptimizationError } from './types';
import type { OptimizationResult } from './types';

const corrections = new Map([
  ['invalid_parameters', 'Revisa los valores de volatilidad y peso máximo.'],
  ['invalid_csv', 'Revisa el encabezado y las fechas del CSV.'],
  [
    'invalid_numeric_data',
    'Revisa los retornos decimales y las celdas vacías del CSV.',
  ],
  [
    'insufficient_data',
    'Incluye al menos dos activos y dos observaciones completas.',
  ],
  ['duplicate_observation', 'Elimina las fechas duplicadas del CSV.'],
  ['duplicate_asset', 'Usa un identificador único para cada activo.'],
  [
    'infeasible_constraints',
    'Aumenta el peso máximo o el límite de volatilidad y vuelve a intentar.',
  ],
  [
    'resource_limit_exceeded',
    'Reduce el tamaño del archivo o la cantidad de filas o activos.',
  ],
]);

function object(value: unknown): value is Record<string, unknown> {
  return value !== null && typeof value === 'object' && !Array.isArray(value);
}

export async function decodeResponse(
  response: Response,
): Promise<Pick<OptimizationResult, 'allocations' | 'responseText'>> {
  if ([502, 503, 504].includes(response.status)) {
    throw new OptimizationError(
      'unavailable',
      'El servicio está temporalmente no disponible. Intenta de nuevo en unos momentos.',
    );
  }
  if (response.status >= 500) {
    throw new OptimizationError(
      'optimization',
      'El servicio no pudo completar la optimización. Vuelve a intentar.',
    );
  }

  const responseText = await response.text().catch(() => '');
  let body: unknown;
  try {
    body = JSON.parse(responseText);
  } catch {
    body = undefined;
  }
  if ([400, 413, 415, 422].includes(response.status)) {
    const error = object(body) ? body.error : undefined;
    const code =
      object(error) && typeof error.code === 'string' ? error.code : '';
    const message =
      response.status === 413
        ? 'Selecciona un CSV más pequeño.'
        : response.status === 415
          ? 'Selecciona un archivo CSV en UTF-8.'
          : (corrections.get(code) ??
            'Revisa el archivo y los parámetros de optimización.');
    throw new OptimizationError('validation', message);
  }

  if (
    response.status === 200 &&
    object(body) &&
    Object.keys(body).length === 1 &&
    object(body.optimal_portfolio)
  ) {
    const entries = Object.entries(body.optimal_portfolio);
    if (
      entries.length >= 2 &&
      entries.every(
        ([, weight]) =>
          typeof weight === 'number' &&
          Number.isFinite(weight) &&
          weight >= 0 &&
          weight <= 1,
      )
    ) {
      // The validated response contains only the outer key and string/number pairs.
      // Read the numeric tokens from the source to avoid rounding during export.
      const tokens = responseText.matchAll(
        /"(?:[^"\\]|\\.)*"|-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?/g,
      );
      tokens.next();
      const weightTexts = new Map<string, string>();
      for (const [key] of tokens) {
        const literal = tokens.next().value?.[0];
        if (literal !== undefined) weightTexts.set(JSON.parse(key), literal);
      }
      return {
        responseText,
        allocations: entries.map(([assetId, weight]) => ({
          assetId,
          weight: weight as number,
          weightText: weightTexts.get(assetId) ?? String(weight),
        })),
      };
    }
  }
  throw new OptimizationError(
    'invalidResponse',
    'La respuesta del servicio no tiene el formato esperado. Vuelve a intentar.',
  );
}
