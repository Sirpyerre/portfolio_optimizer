import { createHash } from 'node:crypto';

export const sha256 = (content) =>
  createHash('sha256').update(content).digest('hex');

const checks = [
  'revision',
  'contentSecurityPolicy',
  'health',
  'cors',
  'documentation',
  'repository',
  'optimization',
];

export function verifyRelease({
  candidate,
  authorization,
  ci,
  evidence,
  archive,
}) {
  const { tag, sha, digest, runId } = candidate;
  if (
    !/^dashboard-v[0-9][\w.-]*$/.test(tag) ||
    !/^[a-f0-9]{40}$/.test(sha) ||
    authorization?.tag !== tag ||
    authorization.sha !== sha ||
    !authorization.protected ||
    !authorization.eligible
  )
    throw new Error('Dashboard tag authorization is invalid.');

  if (ci?.sha !== sha || ci.runId !== runId || ci.conclusion !== 'success')
    throw new Error('Successful CI for this dashboard revision is required.');

  if (sha256(archive) !== digest)
    throw new Error('Dashboard archive digest mismatch.');

  if (
    evidence?.tag !== tag ||
    evidence.sha !== sha ||
    evidence.runId !== runId ||
    evidence.digest !== digest ||
    !evidence.deploymentId ||
    !checks.every((check) => evidence.checks?.[check] === true)
  )
    throw new Error('Dashboard preview evidence is incomplete or mismatched.');
}
