import { coverRect, frameIndex, loadOrder, nearestLoaded } from './lib';

/**
 * Scroll-driven image sequence on a canvas.
 * Frames are `${dir}/0001.webp` ... and are drawn "cover", cropped around the centre,
 * so one landscape sequence serves desktop and the phone crop.
 * To use real footage: replace the files and the counts in public/sequences/manifest.json.
 */
export class Sequence {
  private ctx: CanvasRenderingContext2D;
  private imgs: HTMLImageElement[] = [];
  private loaded: boolean[] = [];
  private want = 0;
  private pos = 0;
  private shown = -1;
  private started = false;
  private settle = 0;
  private count: number;

  constructor(
    private canvas: HTMLCanvasElement,
    private dir: string,
    total: number,
    private stride = 1, // 2 = every second file only (phones: half the download)
    source?: Sequence, // draw another sequence's frames on this canvas: no second download or decode
  ) {
    if (source) {
      this.imgs = source.imgs;
      this.loaded = source.loaded;
      this.started = true;
    }
    this.count = Math.ceil(total / stride);
    this.ctx = canvas.getContext('2d')!;
    new ResizeObserver(() => this.paint(true)).observe(canvas);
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
      const img = new Image();
      img.decoding = 'async';
      img.onload = () => {
        this.imgs[i] = img;
        this.loaded[i] = true;
        this.paint();
        pump();
      };
      img.onerror = pump;
      img.src = `${this.dir}/${String(i * this.stride + 1).padStart(4, '0')}.webp`;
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

  private paint(force = false, still = false) {
    // Between two frames the canvas shows a mix of both, so slow scrolling does not step.
    const a = Math.floor(this.pos);
    const f = this.pos - a;
    const mix = !still && f > 0.02 && f < 0.98 && this.loaded[a] && this.loaded[a + 1];
    const i = mix ? a : nearestLoaded(this.loaded, this.want);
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
    const put = (img: HTMLImageElement, alpha: number) => {
      const r = coverRect(img.naturalWidth, img.naturalHeight, w, h);
      ctx.globalAlpha = alpha;
      ctx.drawImage(img, r.sx, r.sy, r.sw, r.sh, 0, 0, w, h);
    };
    ctx.globalCompositeOperation = 'source-over';
    ctx.clearRect(0, 0, w, h); // the hero frames are transparent
    put(this.imgs[i], mix ? 1 - f : 1);
    if (mix) {
      ctx.globalCompositeOperation = 'lighter'; // adds up to a true cross-fade, alpha included
      put(this.imgs[a + 1], f);
    }
    this.shown = key;
    canvas.classList.add('is-ready');
  }
}
