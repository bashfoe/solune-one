// Pure helpers for the scroll player. Tested in lib.test.ts.

export const clamp01 = (x: number) => Math.min(1, Math.max(0, x));

/** Scroll progress 0..1 -> frame index 0..count-1. */
export const frameIndex = (progress: number, count: number) => Math.round(clamp01(progress) * (count - 1));

/** Source rectangle that makes a (sw x sh) image cover a (dw x dh) box, cropped around the centre. */
export function coverRect(sw: number, sh: number, dw: number, dh: number) {
  const scale = Math.max(dw / sw, dh / sh);
  const w = dw / scale;
  const h = dh / scale;
  return { sx: (sw - w) / 2, sy: (sh - h) / 2, sw: w, sh: h };
}

/** Visibility of a text step that is on screen between `start` and `end` of the scene's progress. */
export const stepOpacity = (p: number, start: number, end: number, fade = 0.035) =>
  clamp01((p - start) / fade) * clamp01((end - p) / fade);

/** Index of the loaded frame closest to `want`, or -1 if none is loaded yet. */
export function nearestLoaded(loaded: boolean[], want: number) {
  for (let d = 0; d < loaded.length; d++) {
    if (loaded[want - d]) return want - d;
    if (loaded[want + d]) return want + d;
  }
  return -1;
}

/** Staggered load order: every `stride`-th frame first, so scrubbing works early, then the rest. */
export function loadOrder(count: number, stride = 8) {
  const all = Array.from({ length: count }, (_, i) => i);
  const coarse = all.filter((i) => i % stride === 0 || i === count - 1);
  return [...coarse, ...all.filter((i) => !coarse.includes(i))];
}

/**
 * Splits overall progress (0..1) into one progress value per chapter.
 * `weights` are the chapters' scroll lengths; a chapter is 0 before it starts and 1 once it is over.
 */
export function chapterProgress(p: number, weights: number[]) {
  const total = weights.reduce((a, b) => a + b, 0);
  let start = 0;
  return weights.map((w) => {
    const q = clamp01((clamp01(p) * total - start) / w);
    start += w;
    return q;
  });
}
