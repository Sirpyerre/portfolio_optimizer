import { expect, test } from '@playwright/test';

test('uploads only to the optimizer and keeps file and response content out of persistent storage', async ({
  page,
  context,
  baseURL,
}) => {
  const api = 'http://127.0.0.1:18000/optimize-portfolio';
  const marker = 'private-dataset-marker';
  const asset = '<img src=x onerror=alert(1)>';
  const destinations: string[] = [];
  const uploads: string[] = [];
  page.on('request', (request) => {
    if (!request.url().startsWith(baseURL + '/'))
      destinations.push(request.url());
    if (request.postData()?.includes(marker)) uploads.push(request.url());
  });
  await page.route(api, (route) =>
    route.fulfill({ json: { optimal_portfolio: { [asset]: 0.5, B: 0.5 } } }),
  );
  await page.goto('/');
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  await page.getByLabel('Archivo de retornos').setInputFiles({
    name: 'private.csv',
    mimeType: 'text/csv',
    buffer: Buffer.from(
      `Date,A,B\n2025-01-01,0,0\n2025-01-02,0,0\n${marker}\n`,
    ),
  });
  await page.getByRole('button', { name: 'Optimizar portafolio' }).click();
  await expect(page.getByRole('rowheader', { name: asset })).toBeVisible();
  await expect(page.locator('img')).toHaveCount(0);
  expect(destinations).toEqual([api]);
  expect(uploads).toEqual([api]);
  expect(await context.cookies()).toEqual([]);
  expect(
    await page.evaluate(async () => ({
      local: localStorage.length,
      session: sessionStorage.length,
      databases: await indexedDB.databases(),
      caches: await caches.keys(),
    })),
  ).toEqual({ local: 0, session: 0, databases: [], caches: [] });
  await page.reload();
  await expect(page.getByText('private.csv')).toHaveCount(0);
  await expect(page.getByRole('rowheader', { name: asset })).toHaveCount(0);
});
