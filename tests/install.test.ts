import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';

const read = (path: string): Buffer => readFileSync(new URL(`../${path}`, import.meta.url));
/** The width and the height a PNG says it has, from its header. */
const sizeOf = (png: Buffer): string => `${png.readUInt32BE(16)}x${png.readUInt32BE(20)}`;

describe('the game as an app on a phone', () => {
  const page = read('index.html').toString('utf8');
  const manifest = JSON.parse(read('public/manifest.webmanifest').toString('utf8')) as {
    name: string;
    display: string;
    start_url: string;
    scope: string;
    icons: { src: string; sizes: string; type: string }[];
  };

  it('has a manifest the page links to, that opens the game on its own and wherever it is hosted', () => {
    expect(page).toContain('<link rel="manifest" href="/manifest.webmanifest" />');
    expect(page).toContain(`<title>${manifest.name}</title>`);
    expect(manifest.display).toBe('standalone');
    // Relative, as every address of the build is (vite.config.ts): the game lives in a folder of the site.
    expect([manifest.start_url, manifest.scope]).toEqual(['.', '.']);
  });

  it('has every icon it names, at the size it says, and the two sizes an install asks for', () => {
    expect(manifest.icons.map((icon) => icon.sizes)).toEqual(['192x192', '512x512']);
    for (const icon of manifest.icons) {
      expect(icon.type).toBe('image/png');
      expect(sizeOf(read(`public/${icon.src}`))).toBe(icon.sizes);
    }
  });

  it('has the icons of the page: one for a browser tab, one for an iPhone home screen', () => {
    expect(page).toContain('<link rel="icon" type="image/png" href="/favicon.png" />');
    expect(page).toContain('<link rel="apple-touch-icon" href="/apple-touch-icon.png" />');
    expect(sizeOf(read('public/favicon.png'))).toBe('64x64');
    expect(sizeOf(read('public/apple-touch-icon.png'))).toBe('180x180');
  });
});
