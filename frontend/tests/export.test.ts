// @vitest-environment node
import { expect, it } from 'vitest';
import { allocationCsv } from '../src/optimization/export';

it('quotes CSV fields and preserves exact decimals and zero', () => {
  expect(
    allocationCsv([
      { assetId: 'Nombre, "A"', weightText: '0.1234567890123456789' },
      { assetId: '=ACTIVO\nB', weightText: '0' },
    ]),
  ).toBe(
    'Activo,Peso\r\n"Nombre, ""A""",0.1234567890123456789\r\n"=ACTIVO\nB",0\r\n',
  );
});
