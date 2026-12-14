export function allocationCsv(
  allocations: { assetId: string; weightText: string }[],
) {
  const rows = allocations.map(
    ({ assetId, weightText }) =>
      `"${assetId.replaceAll('"', '""')}",${weightText}`,
  );
  return ['Activo,Peso', ...rows, ''].join('\r\n');
}
