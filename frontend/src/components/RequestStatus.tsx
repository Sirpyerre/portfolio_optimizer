import type { OptimizationError } from '../optimization/types';

export function RequestStatus({
  pending,
  slow,
  invalid,
  error,
}: {
  pending: boolean;
  slow: boolean;
  invalid: boolean;
  error?: OptimizationError;
}) {
  const labels = {
    validation: 'Datos rechazados por el servicio',
    optimization: 'Falló la optimización',
    network: 'Error de comunicación',
    unavailable: 'Servicio temporalmente no disponible',
    invalidResponse: 'Respuesta inválida del servicio',
  };
  return (
    <>
      <div role="status" aria-live="polite">
        {pending && (
          <p className="notice">
            {slow
              ? 'La optimización sigue en curso. El servicio puede estar iniciándose.'
              : 'Optimizando portafolio…'}
          </p>
        )}
      </div>
      {invalid && (
        <p className="error-text" role="alert">
          Revisa los campos indicados para continuar.
        </p>
      )}
      {error && (
        <div className="notice error-text" role="alert">
          <strong>{labels[error.kind]}</strong>
          <p>{error.message}</p>
        </div>
      )}
    </>
  );
}
