import { useId } from 'react';

interface Props {
  risk: string;
  weight: string;
  setRisk: (value: string) => void;
  setWeight: (value: string) => void;
  riskError?: string;
  weightError?: string;
  infeasible: boolean;
}

export function OptimizationForm(props: Props) {
  const id = useId();
  return (
    <>
      <div className="parameter-grid">
        <div className="field">
          <label htmlFor={`${id}-risk`}>Volatilidad anualizada máxima</label>
          <input
            id={`${id}-risk`}
            type="text"
            inputMode="decimal"
            value={props.risk}
            aria-invalid={Boolean(props.riskError)}
            aria-describedby={`${id}-risk-help${props.riskError ? ` ${id}-risk-error` : ''}`}
            onChange={(event) => props.setRisk(event.target.value)}
          />
          <p id={`${id}-risk-help`}>
            Límite directo de volatilidad expresado como decimal. 0.15 equivale
            a 15 %.
          </p>
          {props.riskError && (
            <p id={`${id}-risk-error`} className="error-text">
              {props.riskError}
            </p>
          )}
        </div>
        <div className="field">
          <label htmlFor={`${id}-weight`}>Peso máximo por activo</label>
          <div className="input-unit">
            <input
              id={`${id}-weight`}
              type="text"
              inputMode="decimal"
              value={props.weight}
              aria-invalid={Boolean(props.weightError)}
              aria-describedby={`${id}-weight-help${props.weightError ? ` ${id}-weight-error` : ''}`}
              onChange={(event) => props.setWeight(event.target.value)}
            />
            <span aria-hidden="true">%</span>
          </div>
          <p id={`${id}-weight-help`}>
            Cada activo queda sujeto a este porcentaje del capital.
          </p>
          {props.weightError && (
            <p id={`${id}-weight-error`} className="error-text">
              {props.weightError}
            </p>
          )}
        </div>
      </div>
      {props.infeasible && (
        <p className="notice" role="status">
          Con los activos detectados, el tope parece insuficiente para asignar
          el 100 %. Aumenta el peso máximo o incluye más activos. El servicio
          verifica la factibilidad.
        </p>
      )}
    </>
  );
}
