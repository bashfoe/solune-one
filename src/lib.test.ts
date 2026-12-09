import assert from 'node:assert/strict';
import { test } from 'node:test';
import { chapterProgress, coverRect, frameIndex, loadOrder, nearestLoaded, stepOpacity } from './lib.ts';

test('frameIndex maps progress to the full frame range and clamps', () => {
  assert.equal(frameIndex(0, 96), 0);
  assert.equal(frameIndex(1, 96), 95);
  assert.equal(frameIndex(0.5, 3), 1);
  assert.equal(frameIndex(-1, 96), 0);
  assert.equal(frameIndex(2, 96), 95);
});

test('coverRect crops a landscape frame to the phone-safe middle for a 4:5 stage', () => {
  const r = coverRect(1920, 1080, 400, 500);
  assert.equal(r.sh, 1080);
  assert.equal(r.sw, 864); // the middle 45 % of the width
  assert.equal(r.sx, 528);
  assert.equal(r.sy, 0);
  assert.deepEqual(coverRect(1920, 1080, 1920, 1080), { sx: 0, sy: 0, sw: 1920, sh: 1080 });
});

test('stepOpacity fades in and out, and stays when end is beyond 1', () => {
  assert.equal(stepOpacity(0.1, 0.2, 0.4), 0);
  assert.equal(stepOpacity(0.3, 0.2, 0.4), 1);
  assert.equal(stepOpacity(0.5, 0.2, 0.4), 0);
  assert.equal(stepOpacity(1, 0.2, 2), 1);
  assert.equal(stepOpacity(0, -1, 0.2), 1);
});

test('nearestLoaded falls back to the closest loaded frame', () => {
  assert.equal(nearestLoaded([], 3), -1);
  assert.equal(nearestLoaded([true, false, false, false, true], 1), 0);
  assert.equal(nearestLoaded([true, false, false, false, true], 3), 4);
  assert.equal(nearestLoaded([true, true], 1), 1);
});

test('loadOrder visits every frame once, coarse frames first', () => {
  const order = loadOrder(20);
  assert.deepEqual(order.slice(0, 4), [0, 8, 16, 19]);
  assert.deepEqual([...order].sort((a, b) => a - b), Array.from({ length: 20 }, (_, i) => i));
});

test('chapterProgress hands the scroll on from chapter to chapter without gaps', () => {
  const w = [120, 300, 420, 260];
  assert.deepEqual(chapterProgress(0, w), [0, 0, 0, 0]);
  assert.deepEqual(chapterProgress(1, w), [1, 1, 1, 1]);
  assert.deepEqual(chapterProgress(120 / 1100, w), [1, 0, 0, 0]); // boundary: hero done, solo not begun
  assert.deepEqual(chapterProgress(270 / 1100, w), [1, 0.5, 0, 0]);
  assert.deepEqual(chapterProgress(0.5, [1]), [0.5]);
});
