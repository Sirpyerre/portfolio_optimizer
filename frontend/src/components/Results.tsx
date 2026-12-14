import { lazy, Suspense } from 'react';
import { ResultDownloads } from './ResultDownloads';
import {
  allocationView,
  decimalWeight,
  percent,
} from '../optimization/allocation-view';
import type { OptimizationResult } from '../optimization/types';

const AllocationCharts = lazy(() => import('./AllocationCharts'));
export function Results({
  result,
  previous,
}: {
  result: OptimizationResult;
  previous: boolean;
}) {
  const { configuration, allocations } = result;
  const maximum = Number(configuration.maxWeight);
  const { rows, total } = allocationView(allocations, maximum);
  const assigned = rows.filter(({ weight }) => weight > 0);
  const cutoff = assigned[2]?.weight;
  const leading =
    cutoff === undefined
      ? assigned
      : assigned.filter(
          ({ weight }) =>
            weight >= cutoff ||
            percent.format(weight) === percent.format(cutoff),
        );
  const unassignedCount = rows.length - assigned.length;

  return (
    <section aria-labelledby="results-heading" className="results">
      <header className="results-title">
        <h2 id="results-heading">Resultados del portafolio</h2>
        <p role="status">
          {previous
            ? 'Resultado de una solicitud anterior'
            : 'Optimización completada'}
        </p>
      </header>
      <div className="summary-grid">
        <div className="panel summary">
          <span>Capital asignado</span>
          <strong>{percent.format(total)}</strong>
        </div>
        <div className="panel summary">
          <span>Número de activos</span>
          <strong>{rows.length}</strong>
        </div>
      </div>
      <Suspense fallback={<p role="status">Cargando gráficos…</p>}>
        <AllocationCharts rows={rows} maximum={maximum} />
      </Suspense>
      <div className="panel table-panel">
        <h3 id="allocation-heading">Detalle de asignación</h3>
        <div
          className="table-scroll"
          role="region"
          aria-labelledby="allocation-heading"
          tabIndex={0}
        >
          <table>
            <thead>
              <tr>
                <th scope="col">Activo</th>
                <th scope="col">Peso</th>
                <th scope="col">Asignación</th>
                <th scope="col">Peso máximo</th>
                <th scope="col">Cumplimiento del tope</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((asset) => (
                <tr key={asset.assetId}>
                  <th scope="row">{asset.assetId}</th>
                  <td>{decimalWeight.format(asset.weight)}</td>
                  <td>{percent.format(asset.weight)}</td>
                  <td>{percent.format(maximum)}</td>
                  <td>{asset.compliant ? 'Cumple' : 'Supera el tope'}</td>
                </tr>
              ))}
            </tbody>
            <tfoot>
              <tr>
                <th scope="row">Total</th>
                <td>{decimalWeight.format(total)}</td>
                <td>{percent.format(total)}</td>
                <td colSpan={2}></td>
              </tr>
            </tfoot>
          </table>
        </div>
        <p>
          Los valores visibles están redondeados. El total usa los pesos
          originales del servicio.
        </p>
      </div>
      <details className="panel facts">
        <summary>Información de la optimización</summary>
        <p>
          El modelo de Markowitz maximiza el retorno esperado bajo los topes de
          volatilidad anualizada y de peso por activo. Parte de retornos
          históricos y genera una estimación.
        </p>
        <dl>
          <div>
            <dt>Archivo enviado</dt>
            <dd>
              {configuration.fileName} · {configuration.fileSize} bytes
            </dd>
          </div>
          <div>
            <dt>Volatilidad anualizada máxima enviada</dt>
            <dd>{configuration.riskLevel} en decimal</dd>
          </div>
          <div>
            <dt>Peso máximo enviado</dt>
            <dd>{percent.format(maximum)}</dd>
          </div>
          <div>
            <dt>Solución</dt>
            <dd>Verificada por el servicio</dd>
          </div>
        </dl>
      </details>
      <ResultDownloads result={result} previous={previous} />
      <section className="panel facts" aria-labelledby="conclusions-heading">
        <h3 id="conclusions-heading">Conclusiones de la optimización</h3>
        {leading.length > 0 ? (
          <>
            <p>
              Para el archivo y los límites de esta solicitud, el modelo destinó
              las mayores proporciones del capital a estos activos:
            </p>
            <ul className="legend-list">
              {leading.map(({ assetId, weight }) => (
                <li key={assetId}>
                  <strong>{assetId}</strong> · {percent.format(weight)}
                </li>
              ))}
            </ul>
          </>
        ) : (
          <p>El resultado no contiene activos con peso positivo.</p>
        )}
        {unassignedCount > 0 && (
          <p>Activos con peso cero en esta asignación: {unassignedCount}.</p>
        )}
        <p>
          Consulta la tabla para ver la distribución completa. La asignación
          depende de los retornos históricos del CSV y de los límites enviados.
        </p>
      </section>
    </section>
  );
}
