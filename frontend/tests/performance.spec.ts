import { expect, test } from '@playwright/test';

test('measures the mobile dashboard with a throttled CPU and network', async ({
  page,
  context,
}) => {
  test.skip(
    !process.env.DASHBOARD_BENCHMARK,
    'Run as a dedicated performance measurement.',
  );
  test.setTimeout(120_000);
  await page.setViewportSize({ width: 390, height: 844 });
  const cdp = await context.newCDPSession(page);
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
  await cdp.send('Network.enable');
  await cdp.send('Network.setCacheDisabled', { cacheDisabled: true });
  await cdp.send('Network.emulateNetworkConditions', {
    offline: false,
    latency: 150,
    downloadThroughput: 1_600_000 / 8,
    uploadThroughput: 1_600_000 / 8,
  });

  await page.addInitScript(() => {
    window.addEventListener(
      'astro:hydrate',
      () => {
        performance.mark('dashboard-interactive');
      },
      { capture: true, once: true },
    );
  });
  const loads: number[] = [];
  for (let sample = 0; sample < 5; sample++) {
    await page.goto('/');
    await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
    loads.push(
      await page.evaluate(
        () =>
          performance.getEntriesByName('dashboard-interactive')[0].startTime,
      ),
    );
  }

  let responseNumber = 0;
  await page.route('**/optimize-portfolio', (route) => {
    const sample = ++responseNumber;
    const assets = Object.fromEntries(
      Array.from({ length: 64 }, (_, index) => [
        `ACTIVO_${sample}_${index}`,
        1 / 64,
      ]),
    );
    return route.fulfill({ json: { optimal_portfolio: assets } });
  });
  await page.evaluate(() => {
    const originalFetch = window.fetch;
    window.fetch = async (...args) => {
      const response = await originalFetch(...args);
      performance.mark('optimization-response');
      return response;
    };
    const observer = new MutationObserver(() => {
      const responses = performance.getEntriesByName('optimization-response');
      const rows = document.querySelectorAll('tbody tr');
      if (
        rows.length !== 64 ||
        !rows[0].textContent.includes(`ACTIVO_${responses.length}_`)
      )
        return;
      const response = responses.at(-1);
      if (
        response &&
        !performance
          .getEntriesByName('optimization-render')
          .some((entry) => entry.startTime >= response.startTime)
      ) {
        performance.mark('optimization-render');
      }
    });
    observer.observe(document.body, { subtree: true, childList: true });
  });
  const upload = page.getByLabel('Archivo de retornos');
  const submit = page.getByRole('button', { name: 'Optimizar portafolio' });
  const heap: number[] = [];
  for (let sample = 0; sample < 20; sample++) {
    await upload.setInputFiles({
      name: `sample-${sample}.csv`,
      mimeType: 'text/csv',
      buffer: Buffer.from('Date,A,B\n2025-01-01,0,0\n2025-01-02,0,0\n'),
    });
    await expect(
      page.getByText(`sample-${sample}.csv`, { exact: true }),
    ).toBeVisible();
    await submit.click();
    await expect
      .poll(() =>
        page.evaluate(
          () => performance.getEntriesByName('optimization-render').length,
        ),
      )
      .toBe(sample + 1);
    if (sample < 5) {
      await cdp.send('HeapProfiler.collectGarbage');
      heap.push((await cdp.send('Runtime.getHeapUsage')).usedSize);
    }
  }

  const render = await page.evaluate(() => {
    const responses = performance.getEntriesByName('optimization-response');
    return performance
      .getEntriesByName('optimization-render')
      .map((entry, index) => entry.startTime - responses[index].startTime);
  });
  const p95 = render.toSorted((a, b) => a - b)[18];
  const bytes = await page.evaluate(() =>
    performance
      .getEntriesByType('resource')
      .reduce(
        (total, entry) =>
          total + (entry as PerformanceResourceTiming).transferSize,
        0,
      ),
  );
  console.log(
    JSON.stringify({
      loadMilliseconds: loads,
      presentationP95Milliseconds: p95,
      heapBytes: heap,
      transferBytes: bytes,
    }),
  );
  expect(Math.max(...loads)).toBeLessThanOrEqual(3000);
  expect(p95).toBeLessThanOrEqual(500);
});
