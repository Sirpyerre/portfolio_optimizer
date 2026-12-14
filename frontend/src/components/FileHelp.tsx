export function FileHelp() {
  return (
    <aside className="panel guide">
      <h2>Formato del CSV</h2>
      <p>
        Usa UTF-8, separa las columnas con comas y escribe las fechas como
        AAAA-MM-DD.
      </p>
      <p>
        La primera columna se llama <code>Date</code> o tiene encabezado vacío.
        Después, agrega una columna por activo con un identificador único.
      </p>
      <p>
        Incluye al menos dos activos y dos observaciones completas. Expresa los
        retornos diarios como decimales con punto. Por ejemplo,{' '}
        <code>0.01</code> equivale a 1 %.
      </p>
      <details>
        <summary>Ejemplo de estructura</summary>
        <pre>
          {
            'Date,ACTIVO_A,ACTIVO_B\n2025-05-06,0.01,-0.02\n2025-05-07,0.00,0.01'
          }
        </pre>
      </details>
      <a
        className="download"
        href="/examples/assessment_like_returns.csv"
        download
      >
        Descargar CSV de ejemplo
      </a>
    </aside>
  );
}
