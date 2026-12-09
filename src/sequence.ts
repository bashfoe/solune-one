import { coverRect, frameIndex, loadOrder, nearestLoaded } from './lib';

/**
 * Scroll-driven image sequence on a canvas.
 * Frames are `${dir}/0001.webp` ... and are drawn "cover", cropped around the centre,
 * so one landscape sequence serves desktop and the phone crop.
 * To use real footage: replace the files and the counts in public/sequences/manifest.json.
 */
// One decode worker for all sequences (phones only). ?decode=img|blob forces an older path, for comparison.
const forced = new URLSearchParams(location.search).get('decode');
let worker: Worker | undefined;
let calls = 0;
const waiting = new Map<number, (r: { ok: boolean; bmp?: ImageBitmap }) => void>();
function ask(t: 'load' | 'decode', url: string) {
  return new Promise<{ ok: boolean; bmp?: ImageBitmap }>((done) => {
    waiting.set(++calls, done);
    worker!.postMessage({ id: calls, t, url });
  });
}
function startWorker() {
  if (worker || forced === 'blob') return !!worker;
  try {
    worker = new Worker(new URL('./decode.worker.ts', import.meta.url), { type: 'module' });
    worker.onmessage = (e) => {
      waiting.get(e.data.id)?.(e.data);
      waiting.delete(e.data.id);
    };
    return true;
  } catch {
    return false;
  }
}

export class Sequence {
  static mode = 'img'; // how frames are decoded, shown by ?debug
  private ctx: CanvasRenderingContext2D;
  private imgs: HTMLImageElement[] = [];
  private loaded: boolean[] = [];
  private want = 0;
  private pos = 0;
  private shown = -1;
  private started = false;
  private settle = 0;
  private count: number;
  // Phones: drawing an <img> decodes it on the main thread, and that stalled the whole page (text included).
  // There, frames near the current position are decoded ahead off the main thread and only those are drawn.
  private windowed = forced !== 'img' && matchMedia('(max-width: 760px)').matches && 'createImageBitmap' in window;
  private inWorker = this.windowed && startWorker();
  private blobs: Blob[] = []; // the files as fetched: only a blob decodes off the main thread, an <img> does not
  private bmp = new Map<number, ImageBitmap>();
  private busy = new Set<number>();

  constructor(
    private canvas: HTMLCanvasElement,
    private dir: string,
    total: number,
    private stride = 1, // 2 = every second file only (phones: half the download)
    source?: Sequence, // draw another sequence's frames on this canvas: no second download or decode
  ) {
    if (source) {
      this.imgs = source.imgs;
      this.blobs = source.blobs;
      this.loaded = source.loaded;
      this.started = true;
    }
    this.count = Math.ceil(total / stride);
    Sequence.mode = this.inWorker ? 'worker' : this.windowed ? 'blob' : 'img';
    this.ctx = canvas.getContext('2d')!;
    new ResizeObserver(() => this.paint(true)).observe(canvas);
  }

  private url(i: number) {
    return new URL(`${this.dir}/${String(i * this.stride + 1).padStart(4, '0')}.webp`, location.href).href;
  }

  /** Start loading: coarse frames first, six requests at a time. Safe to call repeatedly. */
  load() {
    if (this.started) return;
    this.started = true;
    const order = loadOrder(this.count);
    let next = 0;
    const pump = () => {
      if (next >= order.length) return;
      const i = order[next++];
      const url = this.url(i);
      if (this.inWorker) {
        ask('load', url).then((r) => {
          if (r.ok) {
            this.loaded[i] = true;
            this.paint();
          }
          pump();
        });
        return;
      }
      if (this.windowed) {
        fetch(url)
          .then((r) => (r.ok ? r.blob() : Promise.reject()))
          .then((b) => {
            this.blobs[i] = b;
            this.loaded[i] = true;
            this.paint();
          })
          .catch(() => {})
          .then(pump);
        return;
      }
      const img = new Image();
      img.decoding = 'async';
      img.onload = () => {
        this.imgs[i] = img;
        this.loaded[i] = true;
        this.paint();
        pump();
      };
      img.onerror = pump;
      img.src = url;
    };
    for (let k = 0; k < 6; k++) pump();
  }

  draw(progress: number) {
    this.pos = Math.min(1, Math.max(0, progress)) * (this.count - 1);
    this.want = frameIndex(progress, this.count);
    this.paint();
    // once scrolling rests, show one whole frame: a mix of two is soft
    clearTimeout(this.settle);
    this.settle = window.setTimeout(() => this.paint(false, true), 140);
  }

  /** Decode the frames around the current position ahead of time and drop those left behind. */
  private warm() {
    const c = Math.round(this.pos);
    const R = 8;
    for (const [k, b] of this.bmp) {
      if (Math.abs(k - c) > R + 4) {
        b.close();
        this.bmp.delete(k);
      }
    }
    for (let d = 0; d <= R; d++) {
      for (const k of d ? [c + d, c - d] : [c]) {
        if (this.busy.size >= 4) return;
        if (k < 0 || k >= this.count || !this.loaded[k] || this.bmp.has(k) || this.busy.has(k)) continue;
        this.busy.add(k);
        const job = this.inWorker
          ? ask('decode', this.url(k)).then((r) => r.bmp ?? Promise.reject())
          : createImageBitmap(this.blobs[k]);
        job.then(
          (b) => {
            this.busy.delete(k);
            if (Math.abs(k - Math.round(this.pos)) > R + 4) b.close();
            else this.bmp.set(k, b);
            this.paint();
          },
          () => this.busy.delete(k),
        );
      }
    }
  }

  private nearestDecoded(want: number) {
    let best = -1;
    for (const k of this.bmp.keys()) if (best < 0 || Math.abs(k - want) < Math.abs(best - want)) best = k;
    return best;
  }

  private paint(force = false, still = false) {
    if (this.windowed) this.warm();
    // Between two frames the canvas shows a mix of both, so slow scrolling does not step.
    const a = Math.floor(this.pos);
    const f = this.pos - a;
    const ready = (k: number) => (this.windowed ? this.bmp.has(k) : this.loaded[k]);
    const mix = !still && f > 0.02 && f < 0.98 && ready(a) && ready(a + 1);
    const i = mix ? a : this.windowed ? this.nearestDecoded(this.want) : nearestLoaded(this.loaded, this.want);
    const key = mix ? a + Math.round(f * 50) / 50 : i;
    if (i < 0 || (key === this.shown && !force)) return;
    const { canvas, ctx } = this;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = Math.round(canvas.clientWidth * dpr);
    const h = Math.round(canvas.clientHeight * dpr);
    if (!w || !h) return;
    if (canvas.width !== w || canvas.height !== h) {
      canvas.width = w;
      canvas.height = h;
    }
    const src = (k: number) => (this.windowed ? this.bmp.get(k)! : this.imgs[k]);
    const put = (img: HTMLImageElement | ImageBitmap, alpha: number) => {
      const r = coverRect('naturalWidth' in img ? img.naturalWidth : img.width, 'naturalHeight' in img ? img.naturalHeight : img.height, w, h);
      ctx.globalAlpha = alpha;
      ctx.drawImage(img, r.sx, r.sy, r.sw, r.sh, 0, 0, w, h);
    };
    ctx.globalCompositeOperation = 'source-over';
    ctx.clearRect(0, 0, w, h); // the hero frames are transparent
    put(src(i), mix ? 1 - f : 1);
    if (mix) {
      ctx.globalCompositeOperation = 'lighter'; // adds up to a true cross-fade, alpha included
      put(src(a + 1), f);
    }
    this.shown = key;
    canvas.classList.add('is-ready');
  }
}
