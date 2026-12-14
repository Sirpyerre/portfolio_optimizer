import { defineConfig, devices } from '@playwright/test';

const browserUrl = 'http://127.0.0.1:14837';
const apiUrl = 'http://127.0.0.1:18000';
export default defineConfig({
  testDir: 'tests',
  testMatch: '**/*.spec.ts',
  // The local optimizer intentionally admits only one expensive request.
  workers: 1,
  use: {
    channel: 'chromium',
    baseURL: browserUrl,
    ...devices['Desktop Chrome'],
  },
  webServer: [
    {
      command:
        '../.venv/bin/uvicorn portfolio_optimizer.api.main:app --host 127.0.0.1 --port 18000',
      env: { CORS_ALLOWED_ORIGINS: browserUrl },
      url: apiUrl + '/health',
    },
    {
      command: 'npm run build && python3 scripts/serve-test-build.py',
      env: {
        PUBLIC_API_BASE_URL: apiUrl,
        PUBLIC_REPOSITORY_URL: 'https://example.test/portfolio',
      },
      url: browserUrl,
    },
  ],
});
