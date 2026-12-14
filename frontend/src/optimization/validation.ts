const decimal = /^(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?$/i;

function parts(value: string) {
  const [mantissa, exponent = '0'] = value.toLowerCase().split('e');
  const [whole, fraction = ''] = mantissa.split('.');
  return {
    digits: BigInt(whole + fraction || '0'),
    scale: fraction.length - Number(exponent),
  };
}

export function configurationValues(riskInput: string, weightInput: string) {
  const riskLevel = riskInput.trim().replace(',', '.');
  const percent = weightInput.trim().replace(',', '.');
  const risk = Number(riskLevel);
  const weight = Number(percent);
  const riskError =
    !decimal.test(riskLevel) || !Number.isFinite(risk)
      ? 'Ingresa un límite de volatilidad decimal mayor o igual a cero.'
      : undefined;
  const weightError =
    !decimal.test(percent) ||
    !Number.isFinite(weight) ||
    weight <= 0 ||
    weight > 100 ||
    weight / 100 === 0
      ? 'Ingresa un peso mayor que 0 % y de hasta 100 %.'
      : undefined;
  if (riskError || weightError) return { riskError, weightError };
  const { digits, scale } = parts(percent);
  const raw = digits.toString();
  const position = raw.length - scale - 2;
  const converted =
    position <= 0
      ? '0.' + '0'.repeat(-position) + raw
      : position >= raw.length
        ? raw + '0'.repeat(position - raw.length)
        : raw.slice(0, position) + '.' + raw.slice(position);
  return {
    riskLevel,
    maxWeight: converted.includes('.')
      ? converted.replace(/0+$/, '').replace(/\.$/, '')
      : converted,
  };
}

export function isConcentrationInfeasible(
  count: number | undefined,
  maximum: string | undefined,
) {
  if (!count || !maximum) return false;
  const { digits, scale } = parts(maximum);
  return scale >= 0 && BigInt(count) * digits < 10n ** BigInt(scale);
}

export async function readAssetCount(file: File) {
  const prefix = await file.slice(0, 16_384).text();
  const fields: string[] = [];
  let field = '';
  let quoted = false;
  let closed = false;
  for (let index = 0; index < prefix.length; index++) {
    const character = prefix[index];
    if (quoted) {
      if (character === '"' && prefix[index + 1] === '"') {
        field += '"';
        index++;
      } else if (character === '"') {
        quoted = false;
        closed = true;
      } else {
        field += character;
      }
      continue;
    }
    if (character === ',' || character === '\n' || character === '\r') {
      fields.push(field);
      field = '';
      closed = false;
      if (character !== ',') {
        const [date, ...assets] = fields;
        return (date === 'Date' || date === '') &&
          assets.length >= 2 &&
          assets.every((asset) => asset.trim()) &&
          new Set(assets).size === assets.length
          ? assets.length
          : undefined;
      }
    } else if (closed || (character === '"' && field)) {
      return undefined;
    } else if (character === '"') {
      quoted = true;
    } else {
      field += character;
    }
  }
}
