// Writes the two dungeons the editor starts with (examples/*.json), in the format README.md describes: the act 1 bunker as
// tools/deck/bunker.py built it until 2026-12-17, and an example made of corridors. `node tools/dungeon/examples.mjs`
import { writeFileSync } from 'node:fs';

function dungeon(name, cols, rows, cell, height, drop, note, floors) {
  const d = { v: 1, name, cols, rows, cell, height, drop, n: 1, floors: [], items: [], note };
  for (let f = 0; f < floors; f++) d.floors.push({ name: f ? `Ebene −${f}` : 'Ebene 0', rows: Array(rows).fill('#'.repeat(cols)) });
  const dig = (f, x, y, w, h, c = '.') => { for (let j = y; j < y + h; j++) { const r = d.floors[f].rows[j]; d.floors[f].rows[j] = r.slice(0, x) + c.repeat(w) + r.slice(x + w); } };
  const add = (k, f, x, y, m = {}) => { const o = { id: k + d.n++, k, f, x, y, ...m }; d.items.push(o); return o.id; };
  return { d, dig, add };
}

{ // 4 m a cell, row 0 the north edge, so y is turned over.
  const { d, dig, add } = dungeon('Bunker (heutiger Stand)', 68, 48, 4, 16, 18, 'So ist der Bunker gerade im Spiel. Nur zum Vergleichen.', 1);
  const room = (name, x0, x1, y0, y1) => { const X = Math.round(x0 / 4), Y = 48 - Math.round(y1 / 4), w = Math.round((x1 - x0) / 4), h = Math.round((y1 - y0) / 4); dig(0, X, Y, w, h); add('label', 0, X, Y, { name }); };
  const at = (k, x, y, a, m) => add(k, 0, Math.floor(x / 4), 47 - Math.floor(y / 4), { a, ...m });
  room('Aufzug', 24, 48, 12, 36); room('Vorraum', 12, 92, 36, 96); room('Gang', 92, 152, 56, 80); room('Halle', 152, 252, 40, 140);
  room('Archiv', 156, 180, 144, 174); room('Waffenkammer', 190, 214, 144, 174); room('Lager', 224, 248, 144, 174);
  for (const [x, y] of [[44, 18], [44, 26], [55, 26]]) dig(0, x, 48 - y - 2, 2, 2, '#');
  const doors = [[40, 'Archivtür'], [49, 'Waffentür'], [57, 'Lagertür']].map(([x, name]) => { dig(0, x, 12, 4, 1); return add('door', 0, x, 12, { w: 4, h: 1, d: 'locked', name, all: true }); });
  at('start', 36, 28, 90); at('exit', 36, 15, 0); at('generator', 18, 44, 0, { note: '40 BMU, dann brennt das Licht.' });
  at('flame', 82, 68, 180); at('grunt1', 124, 68, 180); at('grunt1', 142, 68, 180);
  for (const [k, x, y, a] of [['gatling', 224, 116, 225], ['grunt1', 196, 68, 180], ['grunt1', 200, 120, 225]]) at(k, x, y, a, { to: [...doors] });
  at('find', 168, 168, 0, { name: 'Flugschreiber' }); at('weapon', 202, 168, 0, { name: 'Alte Gatling' }); at('bmu', 236, 168, 0, { name: '60 BMU' });
  writeFileSync(new URL('examples/bunker-heute.json', import.meta.url), JSON.stringify(d, null, 1) + '\n');
}
{
  const { d, dig, add } = dungeon('Bunker mit Gängen (Beispiel)', 34, 24, 8, 8, 10, 'Beispiel zum Umbauen: Gänge statt Räume, zwei Hinterhalte, eine Rampe nach unten.', 2);
  // Above: the lift, the corridors, the generator, the store, the guard room with the ramp.
  dig(0, 2, 19, 3, 3); dig(0, 3, 12, 1, 7); dig(0, 1, 15, 2, 1); dig(0, 3, 12, 12, 1); dig(0, 9, 6, 1, 6); dig(0, 8, 3, 3, 3);
  dig(0, 14, 12, 1, 7); dig(0, 14, 18, 9, 1); dig(0, 22, 17, 1, 1); dig(0, 20, 14, 5, 3); dig(0, 15, 15, 2, 1); dig(0, 22, 13, 1, 1);
  add('label', 0, 2, 19, { name: 'Aufzug' }); add('label', 0, 20, 14, { name: 'Wachraum' });
  add('start', 0, 3, 20, { a: 90 }); add('exit', 0, 2, 21); add('generator', 0, 1, 15); add('bmu', 0, 9, 3);
  add('flame', 0, 9, 8, { a: 270 }); add('grunt1', 0, 21, 15, { a: 270 }); add('grunt1', 0, 24, 15, { a: 270 });
  const w1 = add('secret', 0, 15, 15, { w: 1, h: 1 }), t1 = add('gatling', 0, 16, 15, { a: 180 });
  add('trigger', 0, 14, 14, { w: 1, h: 2, to: [w1, t1], name: 'Falle im Gang' });
  // The ramp down, to the north, and what lies below.
  add('ramp', 0, 22, 10, { w: 1, h: 3, a: 3 });
  dig(0, 22, 10, 1, 3); dig(1, 22, 10, 1, 3); dig(1, 22, 5, 1, 5); dig(1, 10, 5, 18, 1); dig(1, 10, 5, 1, 9); dig(1, 7, 14, 6, 4); dig(1, 28, 3, 3, 4);
  dig(1, 5, 15, 2, 1); dig(1, 3, 14, 2, 3); dig(1, 16, 6, 1, 2);
  add('label', 1, 7, 14, { name: 'Alte Halle' }); add('lamp', 1, 22, 7); add('lamp', 1, 10, 9);
  const w2 = add('secret', 1, 16, 6, { w: 1, h: 1 }), g2 = add('grunt1', 1, 16, 7, { a: 90 });
  add('trigger', 1, 14, 5, { w: 2, h: 1, to: [w2, g2], name: 'Grunt in der Wand' });
  const gate = add('door', 1, 27, 5, { w: 1, h: 1, d: 'locked', name: 'Waffenkammer' }); add('weapon', 1, 29, 4);
  add('lever', 1, 12, 16, { to: [gate] });
  const w3 = add('secret', 1, 6, 15, { w: 1, h: 1, name: 'Archivwand' });
  add('gatling', 1, 8, 16, { a: 45, to: [w3] }); add('find', 1, 3, 15, { name: 'Flugschreiber' });
  writeFileSync(new URL('examples/bunker-gaenge.json', import.meta.url), JSON.stringify(d, null, 1) + '\n');
}
