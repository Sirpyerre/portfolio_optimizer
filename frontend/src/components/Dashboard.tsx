import { useEffect, useRef, useState, type SubmitEvent } from 'react';
import { requestOptimization } from '../optimization/client';
import { isPreviousResult, runAttempt } from '../optimization/state';
import {
  OptimizationError,
  type OptimizationResult,
} from '../optimization/types';
import {
  configurationValues,
  isConcentrationInfeasible,
  readAssetCount,
} from '../optimization/validation';
import { FileHelp } from './FileHelp';
import { OptimizationForm } from './OptimizationForm';
import { RequestStatus } from './RequestStatus';
import { Results } from './Results';
import { UploadField } from './UploadField';

export function Dashboard({ apiBaseUrl }: { apiBaseUrl: string }) {
  const [file, setFile] = useState<File>();
  const [selectionId, setSelectionId] = useState(0);
  const [risk, setRisk] = useState('1.0');
  const [weight, setWeight] = useState('15');
  const [assetCount, setAssetCount] = useState<number>();
  const [submitted, setSubmitted] = useState(false);
  const [slow, setSlow] = useState(false);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState<OptimizationError>();
  const [result, setResult] = useState<OptimizationResult>();
  const attempt = useRef<AbortController | null>(null);
  const values = configurationValues(risk, weight);
  const invalid = !file || !values.riskLevel || !values.maxWeight;

  useEffect(() => {
    if (!file) return;
    let active = true;
    readAssetCount(file)
      .then((count) => {
        if (active) setAssetCount(count);
      })
      .catch(() => {});
    return () => {
      active = false;
    };
  }, [file]);

  useEffect(
    () => () => {
      attempt.current?.abort();
      attempt.current = null;
    },
    [],
  );

  async function submit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    if (attempt.current) return;
    setSubmitted(true);
    setError(undefined);
    if (!file || !values.riskLevel || !values.maxWeight) return;

    const configuration = {
      file,
      selectionId,
      riskLevel: values.riskLevel,
      maxWeight: values.maxWeight,
    };
    const controller = new AbortController();
    attempt.current = controller;
    setPending(true);
    setSlow(false);
    try {
      const next = await runAttempt(
        controller,
        (signal) => requestOptimization(apiBaseUrl, configuration, signal),
        () => setSlow(true),
      );
      if (attempt.current === controller) setResult(next);
    } catch (failure) {
      if (attempt.current === controller) {
        setError(
          failure instanceof OptimizationError
            ? failure
            : new OptimizationError(
                'network',
                'No se pudo completar la solicitud. Vuelve a intentar.',
              ),
        );
      }
    } finally {
      if (attempt.current === controller) {
        attempt.current = null;
        setPending(false);
        setSlow(false);
      }
    }
  }

  return (
    <>
      <div className="configuration">
        <section
          className="panel settings"
          aria-labelledby="configuration-heading"
        >
          <h2 id="configuration-heading">Configura tu portafolio</h2>
          <form onSubmit={submit} noValidate>
            <UploadField
              file={file}
              error={
                submitted && !file ? 'Selecciona un archivo CSV.' : undefined
              }
              onSelect={(selected) => {
                setAssetCount(undefined);
                setSelectionId((id) => id + 1);
                setFile(selected);
              }}
            />
            <OptimizationForm
              risk={risk}
              weight={weight}
              setRisk={setRisk}
              setWeight={setWeight}
              riskError={submitted ? values.riskError : undefined}
              weightError={submitted ? values.weightError : undefined}
              infeasible={isConcentrationInfeasible(
                assetCount,
                values.maxWeight,
              )}
            />
            <button className="primary" disabled={pending}>
              Optimizar portafolio
            </button>
            <RequestStatus
              pending={pending}
              slow={slow}
              invalid={submitted && invalid}
              error={error}
            />
          </form>
        </section>
        <FileHelp />
      </div>
      {result && (
        <Results
          result={result}
          previous={
            pending ||
            Boolean(error) ||
            isPreviousResult(result, selectionId, risk, weight)
          }
        />
      )}
    </>
  );
}
