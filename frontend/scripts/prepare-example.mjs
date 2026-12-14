import { copyFile, mkdir } from 'node:fs/promises';

const directory = new URL('../public/examples/', import.meta.url);
await mkdir(directory, { recursive: true });
await copyFile(
  new URL('../../tests/fixtures/assessment_like_returns.csv', import.meta.url),
  new URL('assessment_like_returns.csv', directory),
);
