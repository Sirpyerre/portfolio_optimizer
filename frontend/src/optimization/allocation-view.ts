import type { Allocation } from './types';

export const percent = new Intl.NumberFormat('es-MX', {
  style: 'percent',
  maximumFractionDigits: 4,
});
export const decimalWeight = new Intl.NumberFormat('es-MX', {
  maximumSignificantDigits: 8,
  useGrouping: false,
});

export function allocationView(allocations: Allocation[], maximum: number) {
  return {
    total: allocations.reduce((sum, asset) => sum + asset.weight, 0),
    rows: [...allocations]
      .sort((a, b) => b.weight - a.weight)
      .map((asset) => ({
        ...asset,
        compliant: asset.weight <= maximum + 1e-9,
      })),
  };
}
