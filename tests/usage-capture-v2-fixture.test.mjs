// Cross-repository design vector check, not a substitute for producer / API integration tests.
import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import test from 'node:test';
import { skillDigest } from '../runtime/conf/codex-bridge/skill-executor.mjs';
const fixture = JSON.parse(readFileSync(new URL('../specs/juyiting-assignee-recommendation/usage-capture-v2-fixtures.json', import.meta.url)));
const manifest = records => skillDigest(records.map(r => [r.recordId, r.sourceRevision, r.evidenceSha256])
  .sort(([a], [b]) => a < b ? -1 : a > b ? 1 : 0));
for (const scenario of fixture.cases) test(`metered capture vectors: ${scenario.id}`, () => {
  const latest = new Map();
  for (const { request, ack } of scenario.messages) {
    const record = request.body.data, o = record.observation;
    const { receiptId, expectedRevision, evidenceSha256, ...evidence } = record;
    const kind = record.kind;
    const identity = { PLAN: [], SOURCE: [o.sourceId, o.epoch], REQUEST: [o.sourceId, o.epoch, o.sequence],
      RESPONSE: [o.sourceAttemptId], SOURCE_FINAL: [o.sourceId, o.epoch], CAPTURE_FINAL: [] }[kind];
    assert.ok(identity);
    assert.equal(record.recordId, skillDigest(['USAGE_RECORD_V2', record.captureId, kind, identity]));
    assert.equal(evidenceSha256, skillDigest(evidence));
    const previous = latest.get(record.recordId);
    assert.equal(record.previousEvidenceSha256, previous?.evidenceSha256 ?? null);
    assert.equal(BigInt(record.sourceRevision), BigInt(previous?.sourceRevision ?? '0') + 1n);
    assert.equal(request.headers['Idempotency-Key'], receiptId);
    const receipt = ack.body.data;
    for (const field of ['executionId','runId','captureId','receiptId','recordId','sourceRevision','evidenceSha256'])
      assert.equal(receipt[field], record[field]);
    assert.equal(receipt.acceptance, 'DURABLE');
    const records = [...latest.values()];
    if (kind === 'SOURCE_FINAL') {
      const members = records.filter(r => ['SOURCE','REQUEST','RESPONSE'].includes(r.kind)
        && r.observation.sourceId === o.sourceId && r.observation.epoch === o.epoch);
      assert.equal(o.recordsSha256, manifest(members));
      assert.equal(o.requestCount, String(members.filter(r => r.kind === 'REQUEST').length));
      assert.equal(o.responseCount, String(members.filter(r => r.kind === 'RESPONSE').length));
    } else if (kind === 'CAPTURE_FINAL') {
      const finals = records.filter(r => r.kind === 'SOURCE_FINAL');
      assert.equal(o.sourcesSha256, manifest(finals));
      assert.equal(o.sourceCount, String(finals.length));
      assert.equal(o.planEvidenceSha256, records.find(r => r.kind === 'PLAN').evidenceSha256);
      assert.equal(o.closeState, scenario.id === 'missing_response' ? 'SEALED_INCOMPLETE' : 'DRAINED');
    }
    latest.set(record.recordId, record);
  }
});
