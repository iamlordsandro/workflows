const assert = require('node:assert/strict');
const { spawnSync } = require('node:child_process');
const { mkdtempSync, readFileSync, rmSync, writeFileSync } = require('node:fs');
const { tmpdir } = require('node:os');
const path = require('node:path');
const test = require('node:test');

const yaml = readFileSync(path.join(__dirname, '../.github/workflows/publish-product-image.yml'), 'utf8');
const script = yaml.split('      - name: Publish the commit and promote the current default branch head')[1]
  .split('        run: |\n')[1].trimEnd().split('\n').map(line => line.slice(10)).join('\n');

for (const current of [true, false]) {
  test(current ? 'promotes the tested head' : 'retains the commit tag for a superseded head', (t) => {
    const dir = mkdtempSync(path.join(tmpdir(), 'product-image-'));
    t.after(() => rmSync(dir, {recursive: true, force: true}));
    writeFileSync(path.join(dir, 'docker'), '#!/bin/sh\necho "$*" >> "$CALLS"\n', {mode: 0o755});
    writeFileSync(path.join(dir, 'gh'), '#!/bin/sh\necho "$REMOTE_SHA"\n', {mode: 0o755});
    const commit = 'a'.repeat(40);
    const result = spawnSync('bash', ['-c', script], {encoding: 'utf8', env: {
      PATH: dir + ':' + process.env.PATH, GH_TOKEN: 'synthetic', GITHUB_ACTOR: 'sample',
      GITHUB_REPOSITORY: 'Owner/Product', GITHUB_SHA: commit, DEFAULT_BRANCH: 'main',
      REMOTE_SHA: current ? commit : 'b'.repeat(40), CALLS: path.join(dir, 'calls'),
    }});
    assert.equal(result.status, 0, result.stderr);
    const calls = readFileSync(path.join(dir, 'calls'), 'utf8');
    assert.ok(calls.includes('push ghcr.io/owner/product:sha-' + commit));
    assert.equal(calls.includes('push ghcr.io/owner/product:stable'), current);
  });
}
