import { expect, test } from '@playwright/test';
import { readFile } from 'node:fs/promises';

test('compiled CSP permits the API and charts and blocks connections to another origin', async ({
  page,
}) => {
  const headersFile = await readFile('dist/_headers', 'utf8');
  const policy = headersFile.match(/^ {2}Content-Security-Policy: (.+)$/m)?.[1];
  expect(policy).toBeTruthy();
  const documentResponse = await page.goto('/');
  expect(documentResponse?.headers()['content-security-policy']).toBe(policy);
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  await page
    .getByLabel('Archivo de retornos')
    .setInputFiles('../tests/fixtures/assessment_like_returns.csv');
  await page.getByRole('button', { name: 'Optimizar portafolio' }).click();
  await expect(page.getByText('Optimización completada')).toBeVisible();
  await expect(page.locator('canvas').first()).toBeVisible();
  expect(
    await page.evaluate(
      () =>
        getComputedStyle(document.querySelector('.site-header')!)
          .backgroundColor,
    ),
  ).not.toBe('rgba(0, 0, 0, 0)');
  const violation = await page.evaluate(
    () =>
      new Promise<string>((resolve) => {
        document.addEventListener(
          'securitypolicyviolation',
          (event) => resolve(event.effectiveDirective),
          { once: true },
        );
        void fetch('https://unrelated.test/upload').catch(() => {});
      }),
  );
  expect(violation).toBe('connect-src');
});
