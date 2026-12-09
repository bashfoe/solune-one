// Fetches and decodes sequence frames away from the main thread. Safari decodes images on the thread that asks
// for the bitmap, so only a worker keeps scrolling free there.
const blobs = new Map<string, Blob>();
const post = (m: unknown, transfer: Transferable[] = []) => (self as unknown as Worker).postMessage(m, transfer);

self.onmessage = async (e: MessageEvent<{ id: number; t: 'load' | 'decode'; url: string }>) => {
  const { id, t, url } = e.data;
  try {
    if (t === 'load') {
      const r = await fetch(url);
      if (!r.ok) throw 0;
      blobs.set(url, await r.blob());
      post({ id, ok: true });
    } else {
      const bmp = await createImageBitmap(blobs.get(url)!);
      post({ id, ok: true, bmp }, [bmp]);
    }
  } catch {
    post({ id, ok: false });
  }
};
