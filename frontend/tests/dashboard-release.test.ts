// @vitest-environment node
import { expect, it, vi } from 'vitest';
import { sha256, verifyRelease } from '../scripts/verify-release.mjs';

function release() {
  const archive = Buffer.from('compiled dashboard');
  const candidate = {
    tag: 'dashboard-v1.0.0',
    sha: 'a'.repeat(40),
    digest: sha256(archive),
    runId: '123',
  };
  return {
    candidate,
    archive,
    authorization: {
      tag: candidate.tag,
      sha: candidate.sha,
      protected: true,
      eligible: true,
    },
    ci: { sha: candidate.sha, runId: candidate.runId, conclusion: 'success' },
    evidence: {
      ...candidate,
      deploymentId: 'preview-id',
      checks: {
        revision: true,
        contentSecurityPolicy: true,
        health: true,
        cors: true,
        documentation: true,
        repository: true,
        optimization: true,
      },
    },
  };
}

it('accepts a verified preview for the approved revision and the same archive', () => {
  expect(() => verifyRelease(release())).not.toThrow();
});

it.each<(input: ReturnType<typeof release>) => void>([
  (input) => {
    input.candidate.tag = 'main';
  },
  (input) => {
    input.authorization.protected = false;
  },
  (input) => {
    input.authorization.sha = 'b'.repeat(40);
  },
  (input) => {
    input.ci.conclusion = 'failure';
  },
  (input) => {
    input.ci.conclusion = 'cancelled';
  },
  (input) => {
    input.evidence.checks.health = false;
  },
  (input) => {
    input.evidence.sha = 'b'.repeat(40);
  },
  (input) => {
    input.evidence.runId = '124';
  },
  (input) => {
    input.evidence.digest = 'b'.repeat(64);
  },
  (input) => {
    input.evidence.deploymentId = '';
  },
  (input) => {
    input.archive = Buffer.from('different bytes');
  },
])(
  'blocks promotion before any deployment call for invalid evidence',
  (alter) => {
    const input = release();
    alter(input);
    const deploy = vi.fn();
    expect(() => {
      verifyRelease(input);
      deploy();
    }).toThrow();
    expect(deploy).not.toHaveBeenCalled();
  },
);
