import { useId, useRef, useState } from 'react';

interface Props {
  file?: File;
  error?: string;
  onSelect: (file?: File) => void;
}

export function UploadField({ file, error, onSelect }: Props) {
  const id = useId();
  const input = useRef<HTMLInputElement>(null);
  const [dragging, setDragging] = useState(false);

  return (
    <div className="field">
      <label htmlFor={id}>Archivo de retornos</label>
      <div
        className={`dropzone ${dragging ? 'is-dragging' : ''}`}
        onDragOver={(event) => {
          event.preventDefault();
          setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={(event) => {
          event.preventDefault();
          setDragging(false);
          const dropped = event.dataTransfer.files[0];
          if (dropped) onSelect(dropped);
        }}
      >
        <input
          ref={input}
          id={id}
          type="file"
          accept=".csv,text/csv"
          aria-describedby={error ? `${id}-help ${id}-error` : `${id}-help`}
          aria-invalid={Boolean(error)}
          onChange={(event) => {
            const selected = event.currentTarget.files?.[0];
            if (selected) onSelect(selected);
            event.currentTarget.value = '';
          }}
        />
        <p id={`${id}-help`}>Selecciona un CSV o arrástralo a esta área.</p>
        {file && (
          <div className="file-info">
            <span>
              <strong>{file.name}</strong> ·{' '}
              {new Intl.NumberFormat('es-MX').format(file.size)} bytes
            </span>
            <button
              type="button"
              className="text-button"
              onClick={() => {
                onSelect();
                input.current?.focus();
              }}
            >
              Quitar archivo
            </button>
          </div>
        )}
      </div>
      {error && (
        <p id={`${id}-error`} className="error-text">
          {error}
        </p>
      )}
    </div>
  );
}
