import { test, expect, type Page } from '@playwright/test';
import { readFile } from 'node:fs/promises';

const api = 'http://127.0.0.1:18000/optimize-portfolio';
const file = '../tests/fixtures/assessment_like_returns.csv';
const upload = (page: Page) =>
  page.getByLabel('Archivo de retornos').setInputFiles(file);
const submit = (page: Page) =>
  page.getByRole('button', { name: 'Optimizar portafolio' }).click();

test('downloads, manages and optimizes the assessment CSV against the real API', async ({
  page,
}) => {
  await page.setViewportSize({ width: 1280, height: 800 });
  await page.addInitScript(() => {
    const original = window.fetch;
    window.fetch = (input, init) => {
      if (
        String(input).endsWith('/optimize-portfolio') &&
        init?.body instanceof FormData
      ) {
        const csv = init.body.get('file');
        document.documentElement.dataset.multipart = JSON.stringify({
          file: csv instanceof File ? csv.name : null,
          risk: init.body.get('risk_level'),
          weight: init.body.get('max_weight'),
        });
      }
      return original(input, init);
    };
  });
  await page.goto('/');
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  await expect(page.getByLabel('Volatilidad anualizada máxima')).toHaveValue(
    '1.0',
  );
  await expect(page.getByLabel('Peso máximo por activo')).toHaveValue('15');
  const downloadPromise = page.waitForEvent('download');
  await page.getByRole('link', { name: 'Descargar CSV de ejemplo' }).click();
  const download = await downloadPromise;
  expect(await readFile(await download.path())).toEqual(await readFile(file));
  await upload(page);
  await expect(
    page.getByText('assessment_like_returns.csv', { exact: true }),
  ).toBeVisible();
  await page.getByRole('button', { name: 'Quitar archivo' }).click();
  await expect(
    page.getByText('assessment_like_returns.csv', { exact: true }),
  ).toHaveCount(0);
  await upload(page);
  const request = page.waitForRequest(
    (request) => request.url() === api && request.method() === 'POST',
  );
  const button = page.getByRole('button', { name: 'Optimizar portafolio' });
  await button.focus();
  await expect(button).toBeFocused();
  await page.keyboard.press('Enter');
  expect((await request).headers()['content-type']).toContain(
    'multipart/form-data;',
  );
  await expect(page.locator('html')).toHaveAttribute(
    'data-multipart',
    JSON.stringify({
      file: 'assessment_like_returns.csv',
      risk: '1.0',
      weight: '0.15',
    }),
  );
  await expect(page.getByText('Optimización completada')).toBeVisible();
  await expect(page.locator('tbody tr')).toHaveCount(12);
  await expect(page.locator('tfoot')).toContainText('100');
  await page.getByLabel('Peso máximo por activo').fill('20');
  await expect(
    page.getByText('Resultado de una solicitud anterior'),
  ).toBeVisible();
  await expect(page.locator('tbody tr').first()).toContainText('15');
});

test('shows local and backend errors, supports retry, and keeps asset text inert at mobile width', async ({
  page,
}) => {
  await page.setViewportSize({ width: 320, height: 800 });
  let requests = 0;
  await page.route(api, (route) => {
    requests++;
    return requests === 1
      ? route.fulfill({
          status: 422,
          json: {
            error: { code: 'infeasible_constraints', message: '<img src=x>' },
          },
        })
      : route.fulfill({
          json: {
            optimal_portfolio: {
              '<img src=x>': 0.35,
              B: 0.25,
              C: 0.18,
              D: 0.18,
              E: 0.04,
              Z: 0,
            },
          },
        });
  });
  await page.goto('/');
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  await submit(page);
  await expect(page.getByText('Selecciona un archivo CSV.')).toBeVisible();
  expect(requests).toBe(0);
  await page.getByLabel('Archivo de retornos').setInputFiles({
    name: 'six-assets.csv',
    mimeType: 'text/csv',
    buffer: Buffer.from('Date,A,B,C,D,E,F\n2025-05-06,0,0,0,0,0,0\n'),
  });
  await expect(page.getByText(/el tope parece insuficiente/)).toBeVisible();
  await upload(page);
  await submit(page);
  await expect(
    page.getByText('Datos rechazados por el servicio'),
  ).toBeVisible();
  await expect(page.locator('img')).toHaveCount(0);
  await submit(page);
  await expect(page.getByRole('cell', { name: '<img src=x>' })).toHaveCount(0);
  await expect(
    page.getByRole('rowheader', { name: '<img src=x>' }),
  ).toBeVisible();
  await expect(
    page.getByRole('rowheader', { name: 'Z', exact: true }),
  ).toBeVisible();
  const conclusions = page.getByRole('region', {
    name: 'Conclusiones de la optimización',
  });
  await expect(conclusions.getByRole('listitem')).toHaveText([
    '<img src=x> · 35%',
    'B · 25%',
    'C · 18%',
    'D · 18%',
  ]);
  await expect(
    conclusions.getByText('Activos con peso cero en esta asignación: 1.'),
  ).toBeVisible();
  await expect(page.getByText('Resumen financiero completo')).toHaveCount(0);
  await expect(page.locator('canvas').first()).toBeAttached();
  expect(
    await page.evaluate(() => document.documentElement.scrollWidth),
  ).toBeLessThanOrEqual(320);
});

test('announces cold-start delay, prevents duplicates and permits a retry after timeout', async ({
  page,
}) => {
  // A controlled browser request that stays pending even when the clock advances.
  await page.addInitScript(() => {
    const original = window.fetch;
    window.fetch = (input, init) => {
      if (!String(input).endsWith('/optimize-portfolio'))
        return original(input, init);
      const root = document.documentElement;
      root.dataset.attempts = String(Number(root.dataset.attempts ?? 0) + 1);
      return new Promise((_resolve, reject) => {
        init?.signal?.addEventListener('abort', () =>
          reject(new DOMException('Aborted', 'AbortError')),
        );
      });
    };
  });
  await page.clock.install();
  await page.goto('/');
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  await upload(page);
  await submit(page);
  await expect(
    page.getByRole('button', { name: 'Optimizar portafolio' }),
  ).toBeDisabled();
  await page
    .locator('form')
    .evaluate((form) => (form as HTMLFormElement).requestSubmit());
  await expect(page.locator('html')).toHaveAttribute('data-attempts', '1');
  await page.clock.fastForward(5001);
  await expect(page.getByText(/puede estar iniciándose/)).toBeVisible();
  await expect(page.getByText('Optimización completada')).toHaveCount(0);
  await page.clock.fastForward(85000);
  await expect(page.getByText(/agotó el tiempo de espera/)).toBeVisible();
  await expect(
    page.getByRole('button', { name: 'Optimizar portafolio' }),
  ).toBeEnabled();
  await submit(page);
  await expect(page.locator('html')).toHaveAttribute('data-attempts', '2');
});
