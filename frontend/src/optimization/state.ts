import { OptimizationError, type OptimizationResult } from './types';
import { configurationValues } from './validation';

export function isPreviousResult(
  result: OptimizationResult,
  selectionId: number,
  risk: string,
  weight: string,
) {
  const values = configurationValues(risk, weight);
  return (
    result.configuration.selectionId !== selectionId ||
    Number(result.configuration.riskLevel) !== Number(values.riskLevel) ||
    result.configuration.maxWeight !== values.maxWeight
  );
}

export async function runAttempt<T>(
  controller: AbortController,
  run: (signal: AbortSignal) => Promise<T>,
  announceDelay: () => void,
): Promise<T> {
  const notice = setTimeout(announceDelay, 5_000);
  let deadline: ReturnType<typeof setTimeout> | undefined;
  try {
    const timeout = new Promise<never>((_, reject) => {
      deadline = setTimeout(() => {
        reject(
          new OptimizationError(
            'network',
            'Se agotó el tiempo de espera. Vuelve a intentar.',
          ),
        );
        controller.abort();
      }, 90_000);
    });
    return await Promise.race([run(controller.signal), timeout]);
  } finally {
    clearTimeout(notice);
    clearTimeout(deadline);
  }
}
