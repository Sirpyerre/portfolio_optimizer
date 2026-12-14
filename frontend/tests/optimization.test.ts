// @vitest-environment node
import { describe, expect, it, vi } from 'vitest';
import {
  configurationValues,
  readAssetCount,
  isConcentrationInfeasible,
} from '../src/optimization/validation';
import { requestOptimization } from '../src/optimization/client';
import { decodeResponse } from '../src/optimization/response';
import { isPreviousResult, runAttempt } from '../src/optimization/state';
import { allocationView } from '../src/optimization/allocation-view';

const file = new File(['Date,A,B\n2025-01-01,0,0\n'], 'returns.csv');

describe('parameter validation', () => {
  it.each([
    ['1.0', '15', '1.0', '0.15'],
    ['0', '100', '0', '1'],
    ['2.5', '0.0000001', '2.5', '0.000000001'],
    ['1,5', '15,5', '1.5', '0.155'],
  ])('converts %s and %s', (risk, weight, riskLevel, maxWeight) => {
    expect(configurationValues(risk, weight)).toEqual({ riskLevel, maxWeight });
  });
  it.each([
    ['', '0'],
    ['Infinity', '101'],
    ['-1', 'NaN'],
    ['0x1', '1e999'],
  ])('rejects malformed values', (risk, weight) => {
    expect(configurationValues(risk, weight)).toMatchObject({
      riskError: expect.any(String),
      weightError: expect.any(String),
    });
  });
  it('calculates advisory concentration without rounded equality', () => {
    expect(isConcentrationInfeasible(6, '0.15')).toBe(true);
    expect(isConcentrationInfeasible(4, '0.25')).toBe(false);
    expect(isConcentrationInfeasible(3, '0.3333333333333333')).toBe(true);
    expect(isConcentrationInfeasible(undefined, '0.15')).toBe(false);
  });
  it.each([
    ['Date,"A, Inc.","B""B"\r\n', 2],
    ['Date,A,A\n', undefined],
    ['Date,"A\n', undefined],
    ['Wrong,A,B\n', undefined],
    ['Date,A,,B\n', undefined],
  ])('reads the header %j', async (header, expected) => {
    expect(await readAssetCount(new File([header], 'sample.csv'))).toBe(
      expected,
    );
  });
});

describe('API boundary', () => {
  it('sends the original file and both contract parameters', async () => {
    const fetcher = vi
      .fn<typeof fetch>()
      .mockResolvedValue(new Response('{"optimal_portfolio":{"A":0,"B":1}}'));
    const result = await requestOptimization(
      'http://localhost:8000',
      { file, selectionId: 1, riskLevel: '1.0', maxWeight: '0.15' },
      new AbortController().signal,
      fetcher,
    );
    const [url, init] = fetcher.mock.calls[0];
    expect(String(url)).toBe('http://localhost:8000/optimize-portfolio');
    expect(init?.credentials).toBe('omit');
    const form = init?.body as FormData;
    expect(form.get('file')).toBe(file);
    expect(form.get('risk_level')).toBe('1.0');
    expect(form.get('max_weight')).toBe('0.15');
    expect(result.allocations).toEqual([
      { assetId: 'A', weight: 0, weightText: '0' },
      { assetId: 'B', weight: 1, weightText: '1' },
    ]);
    expect(isPreviousResult(result, 1, '1', '15')).toBe(false);
    expect(isPreviousResult(result, 2, '1', '15')).toBe(true);
    expect(isPreviousResult(result, 1, '2', '15')).toBe(true);
  });
  it('classifies communication failures', async () => {
    await expect(
      requestOptimization(
        'http://localhost:8000',
        { file, selectionId: 1, riskLevel: '0', maxWeight: '1' },
        new AbortController().signal,
        vi.fn().mockRejectedValue(new TypeError()),
      ),
    ).rejects.toMatchObject({ kind: 'network' });
  });
  it.each([
    [200, '<html>', 'invalidResponse'],
    [200, '{"optimal_portfolio":{"A":1}}', 'invalidResponse'],
    [200, '{"optimal_portfolio":{"A":"1","B":0}}', 'invalidResponse'],
    [200, '{"optimal_portfolio":{"A":1,"B":0},"extra":1}', 'invalidResponse'],
    [400, '{"error":{"code":"invalid_parameters"}}', 'validation'],
    [413, '<p>', 'validation'],
    [415, '{}', 'validation'],
    [422, '{"error":{"code":"infeasible_constraints"}}', 'validation'],
    [500, '{}', 'optimization'],
    [502, '<html>', 'unavailable'],
    [503, '{}', 'unavailable'],
    [504, '', 'unavailable'],
    [404, '{}', 'invalidResponse'],
  ])('classifies HTTP %s', async (status, body, kind) => {
    await expect(
      decodeResponse(new Response(body, { status })),
    ).rejects.toMatchObject({ kind });
  });
  it('keeps identifiers inert and preserves zero and stable ties', async () => {
    const { allocations } = await decodeResponse(
      new Response('{"optimal_portfolio":{"<img>":0.5,"__proto__":0.5,"Z":0}}'),
    );
    expect(allocationView(allocations, 0.5)).toMatchObject({
      total: 1,
      rows: [
        { assetId: '<img>', compliant: true },
        { assetId: '__proto__' },
        { assetId: 'Z' },
      ],
    });
  });
});

describe('request deadlines', () => {
  it('announces a delay and aborts after the deadline', async () => {
    vi.useFakeTimers();
    try {
      const announce = vi.fn();
      const controller = new AbortController();
      const attempt = runAttempt(
        controller,
        () => new Promise(() => {}),
        announce,
      );
      const outcome = expect(attempt).rejects.toMatchObject({
        kind: 'network',
      });
      await vi.advanceTimersByTimeAsync(5000);
      expect(announce).toHaveBeenCalledOnce();
      await vi.advanceTimersByTimeAsync(85000);
      await outcome;
      expect(controller.signal.aborted).toBe(true);
      expect(vi.getTimerCount()).toBe(0);
    } finally {
      vi.useRealTimers();
    }
  });

  it('clears timers after a successful response', async () => {
    vi.useFakeTimers();
    try {
      const announce = vi.fn();
      const controller = new AbortController();
      expect(await runAttempt(controller, async () => 'result', announce)).toBe(
        'result',
      );
      expect(vi.getTimerCount()).toBe(0);
      expect(announce).not.toHaveBeenCalled();
    } finally {
      vi.useRealTimers();
    }
  });
});
