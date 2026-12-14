import { readFile } from 'node:fs/promises';
import { pathToFileURL } from 'node:url';

export function measureGroup(report, files) {
  let total = 0;
  let covered = 0;
  let branches = 0;
  let coveredBranches = 0;
  for (const file of files) {
    const entry = Object.entries(report).find(([path]) =>
      path.replaceAll('\\', '/').endsWith('/src/optimization/' + file),
    )?.[1];
    if (!entry) throw new Error(`Missing coverage for ${file}`);
    const lines = new Map();
    for (const [id, statement] of Object.entries(entry.statementMap)) {
      const line = statement.start.line;
      lines.set(line, Boolean(lines.get(line) || entry.s[id] > 0));
    }
    if (!lines.size)
      throw new Error(`No executable lines measured for ${file}`);
    total += lines.size;
    covered += [...lines.values()].filter(Boolean).length;
    for (const counts of Object.values(entry.b)) {
      branches += counts.length;
      coveredBranches += counts.filter((count) => count > 0).length;
    }
  }
  return { covered, total, branches, coveredBranches };
}

export function verifyGroup(report, name, files) {
  const result = measureGroup(report, files);
  const { covered, total, branches, coveredBranches } = result;
  if (covered / total < 0.8)
    throw new Error(`${name}: ${covered}/${total} lines, below 80%`);
  return `${name}: ${covered}/${total} lines; ${coveredBranches}/${branches} branches`;
}

if (
  process.argv[1] &&
  pathToFileURL(process.argv[1]).href === import.meta.url
) {
  const report = JSON.parse(
    await readFile('coverage/coverage-final.json', 'utf8'),
  );
  console.log(
    verifyGroup(report, 'integration', [
      'client.ts',
      'response.ts',
      'state.ts',
      'export.ts',
    ]),
  );
  console.log(verifyGroup(report, 'validation', ['validation.ts']));
}
