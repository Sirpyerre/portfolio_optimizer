import { allocationCsv } from '../optimization/export';
import type { OptimizationResult } from '../optimization/types';

export function ResultDownloads({
  result,
  previous,
}: {
  result: OptimizationResult;
  previous: boolean;
}) {
  function download(format: 'json' | 'csv') {
    const json = format === 'json';
    const blob = new Blob(
      [json ? result.responseText : allocationCsv(result.allocations)],
      {
        type: json ? 'application/json' : 'text/csv;charset=UTF-8',
      },
    );
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `portafolio${previous ? '-anterior' : ''}.${format}`;
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  return (
    <section className="panel facts" aria-labelledby="download-heading">
      <h3 id="download-heading">Exportar resultados</h3>
      {previous && <p>Las descargas corresponden a la solicitud anterior.</p>}
      <div className="download-actions">
        <button
          type="button"
          className="text-button"
          onClick={() => download('json')}
        >
          Descargar JSON
        </button>
        <button
          type="button"
          className="text-button"
          onClick={() => download('csv')}
        >
          Descargar CSV
        </button>
      </div>
      <p>
        Si abres el CSV en una hoja de cálculo, importa la columna «Activo» como
        texto.
      </p>
    </section>
  );
}
