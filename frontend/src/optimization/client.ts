import { decodeResponse } from './response';
import { OptimizationError } from './types';
import type { Configuration } from './types';

export async function requestOptimization(
  baseUrl: string,
  configuration: Configuration,
  signal: AbortSignal,
  fetcher = fetch,
) {
  const form = new FormData();
  form.append('file', configuration.file);
  form.append('risk_level', configuration.riskLevel);
  form.append('max_weight', configuration.maxWeight);
  let response: Response;
  try {
    response = await fetcher(new URL('/optimize-portfolio', baseUrl), {
      method: 'POST',
      credentials: 'omit',
      redirect: 'error',
      body: form,
      signal,
    });
  } catch {
    throw new OptimizationError(
      'network',
      'No se pudo establecer comunicación con el servicio. Revisa tu conexión y vuelve a intentar.',
    );
  }
  const result = await decodeResponse(response);
  const { file, ...parameters } = configuration;
  return {
    ...result,
    configuration: { ...parameters, fileName: file.name, fileSize: file.size },
  };
}
