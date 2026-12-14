import { createHash } from 'node:crypto';
import { readFile, writeFile } from 'node:fs/promises';

const api = new URL(process.env.PUBLIC_API_BASE_URL || 'http://127.0.0.1:8000');
const html = await readFile('dist/index.html', 'utf8');

function inlineHashes(tag) {
  const elements = html.matchAll(
    new RegExp(`<${tag}\\b[^>]*>([\\s\\S]*?)</${tag}>`, 'g'),
  );
  return [
    ...new Set(
      [...elements]
        .filter(([, content]) => content)
        .map(
          ([, content]) =>
            `'sha256-${createHash('sha256').update(content).digest('base64')}'`,
        ),
    ),
  ];
}

const policy = [
  "default-src 'none'",
  "base-uri 'none'",
  "frame-ancestors 'none'",
  "form-action 'none'",
  ["script-src 'self'", ...inlineHashes('script')].join(' '),
  ["style-src 'self'", ...inlineHashes('style')].join(' '),
  "style-src-attr 'unsafe-inline'",
  "img-src 'self' data:",
  "font-src 'self'",
  `connect-src 'self' ${api.origin}`,
].join('; ');

await writeFile(
  'dist/_headers',
  [
    '/*',
    `  Content-Security-Policy: ${policy}`,
    '  X-Content-Type-Options: nosniff',
    '  Referrer-Policy: no-referrer',
    '',
  ].join('\n'),
);
