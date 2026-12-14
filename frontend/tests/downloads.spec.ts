import { expect, test } from '@playwright/test';
import { execFileSync } from 'node:child_process';
import { readFile } from 'node:fs/promises';

test('exports the original response and preserves exact CSV values for the previous request', async ({
  page,
}) => {
  const body = String.raw` { "optimal_portfolio": {"A,\"B\"":0.1234567890123456789,"=C\nD":0,"E":8.765432109876543211e-1} } `;
  await page.route('**/optimize-portfolio', (route) =>
    route.fulfill({ contentType: 'application/json', body }),
  );
  await page.goto('/');
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  await page
    .getByLabel('Archivo de retornos')
    .setInputFiles('../tests/fixtures/assessment_like_returns.csv');
  await page.getByRole('button', { name: 'Optimizar portafolio' }).click();
  const json = page.waitForEvent('download');
  await page.getByRole('button', { name: 'Descargar JSON' }).click();
  expect(await readFile(await (await json).path(), 'utf8')).toBe(body);

  await page.getByLabel('Peso máximo por activo').fill('20');
  await expect(
    page.getByText('Las descargas corresponden a la solicitud anterior.'),
  ).toBeVisible();
  const csv = page.waitForEvent('download');
  await page.getByRole('button', { name: 'Descargar CSV' }).click();
  const file = await csv;
  expect(file.suggestedFilename()).toBe('portafolio-anterior.csv');
  const rows = execFileSync(
    'python3',
    [
      '-c',
      'import csv,json,sys; print(json.dumps(list(csv.reader(open(sys.argv[1], encoding="utf-8", newline="")))))',
      await file.path(),
    ],
    { encoding: 'utf8' },
  );
  expect(JSON.parse(rows)).toEqual([
    ['Activo', 'Peso'],
    ['A,"B"', '0.1234567890123456789'],
    ['=C\nD', '0'],
    ['E', '8.765432109876543211e-1'],
  ]);
});
