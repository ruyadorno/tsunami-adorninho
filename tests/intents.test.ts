import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { INTENTS, Intents, intentForKey } from '../src/input/intents';

describe('intents', () => {
  it('holds an intent while any source holds it', () => {
    const i = new Intents();
    i.press('left', 'pointer:1');
    i.press('left', 'key:KeyS');
    i.release('left', 'pointer:1');
    expect(i.isDown('left')).toBe(true);
    i.release('left', 'key:KeyS');
    expect(i.isDown('left')).toBe(false);
  });

  it('reports a press once, and only on the first source', () => {
    const i = new Intents();
    i.press('right', 'a');
    i.press('right', 'b');
    expect(i.takePress('right')).toBe(true);
    expect(i.takePress('right')).toBe(false);
    i.release('right', 'a');
    expect(i.isDown('right')).toBe(true);
    i.release('right', 'b');
    expect(i.isDown('right')).toBe(false);
  });

  it('counts a second press from a source that never let go, like a key whose key-up was lost', () => {
    const i = new Intents();
    i.press('right', 'key:KeyD');
    expect(i.takePress('right')).toBe(true);
    i.press('right', 'key:KeyD');
    expect(i.takePress('right')).toBe(true);
    i.release('right', 'key:KeyD');
    expect(i.isDown('right')).toBe(false);
  });

  it('tracks three intents at once', () => {
    const i = new Intents();
    i.press('jump', 'pointer:1');
    i.press('left', 'pointer:2');
    i.press('right', 'pointer:3');
    expect([i.isDown('jump'), i.isDown('left'), i.isDown('right')]).toEqual([true, true, true]);
  });

  it('tells listeners about changes, and releaseAll clears everything', () => {
    const i = new Intents();
    const seen: string[] = [];
    i.onChange((intent, down) => seen.push(`${intent}:${down}`));
    i.press('jump', 'x');
    i.press('right', 'y');
    i.releaseAll();
    expect(seen).toEqual(['jump:true', 'right:true', 'jump:false', 'right:false']);
    expect(i.isDown('jump')).toBe(false);
  });

  it('ignores a release from a source that never pressed', () => {
    const i = new Intents();
    i.press('right', 'thumb');
    i.release('right', 'ghost');
    expect(i.isDown('right')).toBe(true);
  });

  it('maps A, S and D to left, jump and right, as the row has them', () => {
    expect([intentForKey('KeyA'), intentForKey('KeyS'), intentForKey('KeyD')]).toEqual([...INTENTS]);
    expect(INTENTS).toEqual(['left', 'jump', 'right']);
    expect(intentForKey('KeyQ')).toBeUndefined();
  });

  it('has the buttons of the page in that order, in blue, yellow and green', () => {
    const page = readFileSync(new URL('../index.html', import.meta.url), 'utf8');
    const row = [...page.matchAll(/class="act (\w+)" data-intent="(\w+)"/g)].map((m) => [m[1], m[2]]);
    expect(row).toEqual([['blue', 'left'], ['yellow', 'jump'], ['green', 'right']]);
  });
});
