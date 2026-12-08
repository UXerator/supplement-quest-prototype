import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { knowledgeItems, scoreKnowledge, scoreSus, susItems } from '../src/study.js';

test('SUS reverse scoring gives 0, 50 and 100 and rejects incomplete data', () => {
  const extreme = good => susItems.map((_, i) => (i % 2 === 0) === good ? 5 : 1);
  assert.equal(scoreSus(extreme(true)), 100);
  assert.equal(scoreSus(extreme(false)), 0);
  assert.equal(scoreSus(Array(10).fill(3)), 50);
  assert.equal(scoreSus(Array(10)), null);
  assert.equal(scoreSus([5, 1]), null);
});

test('uncertain answers are scored separately from missing answers', () => {
  const correct = Object.fromEntries(knowledgeItems.map(({ id, key }) => [id, key]));
  assert.equal(scoreKnowledge(correct), 3);
  assert.equal(scoreKnowledge({ ...correct, 'mag-food': 'unsure' }), 2);
  assert.equal(scoreKnowledge({ 'mag-food': 'yes' }), null);
});

test('all catalog sheets have complete local text sections, provenance, and disclaimers', () => {
  const read = path => JSON.parse(readFileSync(new URL(path, import.meta.url), 'utf8'));
  const catalog = read('../src/ods-sources.json');
  assert.equal(catalog.length, 6);
  const counts = [12, 12, 11, 11, 7, 7];
  for (const [i, source] of catalog.entries()) {
    const snapshot = read(`../src/ods-snapshots/${source.id}.json`);
    assert.equal(snapshot.url, source.url);
    assert.equal(new URL(source.url).origin, 'https://ods.od.nih.gov');
    assert.match(snapshot.captured_on, /^\d{4}-\d{2}-\d{2}$/);
    assert.ok(snapshot.updated && snapshot.disclaimer);
    const headings = snapshot.blocks.filter(block => block.tag === 'H2');
    assert.equal(headings.length, counts[i]);
    for (const heading of headings) {
      assert.ok(snapshot.blocks[snapshot.blocks.indexOf(heading) + 1]?.text.trim());
    }
  }
});
