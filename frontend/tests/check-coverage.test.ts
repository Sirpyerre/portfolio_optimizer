// @vitest-environment node
import { expect, it } from 'vitest';
import { verifyGroup } from '../scripts/check-coverage.mjs';

function report(hits: number[]) {
  return {
    '/root/src/optimization/client.ts': {
      statementMap: Object.fromEntries(
        hits.map((_, index) => [index, { start: { line: index + 1 } }]),
      ),
      s: hits,
      b: { 0: [1, 0] },
    },
  };
}

it('requires measurement including each executable file', () => {
  expect(() => verifyGroup({}, 'integration', ['client.ts'])).toThrow(
    'Missing coverage',
  );
  expect(() => verifyGroup(report([]), 'integration', ['client.ts'])).toThrow(
    'No executable lines',
  );
});

it('fails below 80 percent and reports branches at the boundary', () => {
  expect(() =>
    verifyGroup(report([1, 1, 1, 0, 0]), 'integration', ['client.ts']),
  ).toThrow('below 80%');
  expect(
    verifyGroup(report([1, 1, 1, 1, 0]), 'integration', ['client.ts']),
  ).toContain('4/5 lines; 1/2 branches');
});
