import js from '@eslint/js';
import ts from 'typescript-eslint';
import astro from 'eslint-plugin-astro';

export default [
  {
    ignores: [
      '.astro/**',
      'dist/**',
      'coverage/**',
      'node_modules/**',
      'test-results/**',
      'playwright-report/**',
      '**/*.min.js',
    ],
  },
  { ...js.configs.recommended, files: ['**/*.{ts,tsx}'] },
  ...ts.configs.recommended,
  ...astro.configs['flat/recommended'],
];
