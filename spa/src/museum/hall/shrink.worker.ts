// Makes pictures smaller away from the page: on a phone one large picture takes longer
// than ten frames, and whoever walks into a room would see the hall stand still.
export interface Ask { id: number; bitmap: ImageBitmap; w: number; h: number }
/** `made: false`: it could not be done here, and the picture comes back as it was. */
export interface Answer { id: number; bitmap: ImageBitmap; made: boolean }

const page = self as unknown as {
  onmessage: (event: MessageEvent<Ask>) => void;
  postMessage(message: Answer | 'ready', transfer?: Transferable[]): void;
};

page.onmessage = async ({ data: { id, bitmap, w, h } }) => {
  try {
    const small = await createImageBitmap(bitmap, {
      imageOrientation: 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none',
      resizeWidth: w, resizeHeight: h, resizeQuality: 'high',
    });
    bitmap.close();
    page.postMessage({ id, bitmap: small, made: true }, [small]);
  } catch {
    page.postMessage({ id, bitmap, made: false }, [bitmap]);
  }
};
page.postMessage('ready');
