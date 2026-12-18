// Turns a deck of the game (data/planets/<name>/<name>.deck) into a drawing of the Dungeon-Baukasten (README.md, format v 1),
// the other way round from to-deck.mjs: to look at a level in the editor that was not drawn there (user 2026-12-18:
// "grabkammer ... mir in dem dungeon tool anzeigen"). Rooms, walls, pillars, doors, cover, the markers and the emergency
// lamps come across; what the deck's script does with them comes only as far as HINTS below says (names, notes, which
// spot opens which door). One floor: a deck is one plane.
//
//   node tools/dungeon/from-deck.mjs data/planets/grabkammer/grabkammer.deck [out.json] [cell]
//
// cell is metres a square (default 2: the tomb's rooms lie on a 2 m raster). The drawing's id in the editor's database is
// for whoever adds it; it is not written here.
import { readFileSync, writeFileSync } from 'node:fs';

// What each deck's markers and doors are in the editor, by deck name: kind, name, note, and what a spot opens (door letters).
const HINTS = {
  grabkammer: {
    name: 'Grabkammer (aus dem Spiel)',
    note: 'So ist die Grabkammer gerade im Spiel (tools/deck/grabkammer.py), umgezeichnet aus ihrem Deck. Nur zum Ansehen: '
      + 'das Spiel baut sie noch nicht aus dieser Zeichnung. Seit 2026-12-18 hat sie eine geschlossene Decke wie der Bunker.',
    markers: {
      spawn_l7: { k: 'start', name: 'L-7, Ike und Bob' },
      exit: { k: 'exit', name: 'Gesprengter Eingang' },
      charge_w: { k: 'quest', name: 'Kleine Ladung (West)', note: 'Sprengt den Schutt im Seitengang.', to: 'W' },
      charge_o: { k: 'quest', name: 'Kleine Ladung (Ost)', note: 'Sprengt den Schutt im Seitengang.', to: 'O' },
      cache_w: { k: 'bmu', name: '40 BMU' },
      lore_w: { k: 'find', name: 'Aufzeichnung' },
      part_o: { k: 'weapon', name: 'Elektroladung' },
      generator: { k: 'generator', name: 'Generator', note: '60 BMU, dann hat die innere Tür Strom.', to: 'I' },
      inner_panel: { k: 'console', name: 'Türpaneel', note: 'Hacken, wenn der Generator läuft.', to: 'I' },
      guardian: { k: 'other', name: 'Wächter (Knight 3)', note: 'Schläft, bis die innere Tür aufgeht. Besiegt öffnet sich die Gruft.', to: 'V', woken: 'I' },
      record: { k: 'find', name: 'Rückruf-Aufzeichnung' },
      upgrade: { k: 'find', name: 'Scanner-Verstärker' },
      spider: { k: 'find', name: 'Prototyp 0 (Spinnenchassis)' },
      workshop: { k: 'workshop', name: 'Werkstatt' },
    },
    doors: {
      W: { name: 'Schutt West', note: 'Mit einer kleinen Ladung zu sprengen.' },
      O: { name: 'Schutt Ost', note: 'Mit einer kleinen Ladung zu sprengen.' },
      I: { name: 'Innere Tür', all: true },
      V: { name: 'Gruft' },
    },
  },
};

const [deckPath, outPath, cellArg] = process.argv.slice(2);
if (!deckPath) {
  console.error('usage: node tools/dungeon/from-deck.mjs <deck> [out.json] [cell]');
  process.exit(1);
}
const text = readFileSync(deckPath, 'utf8').replace(/\r/g, '');
const section = (name) => {
  const lines = text.split('\n'), at = lines.indexOf(name), end = lines.indexOf('END' + name, at);
  return at < 0 ? [] : lines.slice(at + 1, end).filter((l) => l.trim() && !l.startsWith('//'));
};
const head = text.split('\n').find((l) => l.startsWith('DECK ')).split(/\s+/);
const deckName = head[1], width = +head[2], depth = +head[3];
const grid = section('GRID'); // row 0 the north edge, 1 m a character
const hint = HINTS[deckName] ?? { markers: {}, doors: {} };
const C = +(cellArg ?? 2), cols = Math.ceil(width / C), rows = Math.ceil(depth / C);

// A square is rock when half or more of its metres are wall or a high stack; doors, cover and floor are floor.
const at = (x, y) => grid[y]?.[x] ?? '#';
const rockAt = (x, y) => at(x, y) === '#' || at(x, y) === 'h';
const floor = [];
for (let cy = 0; cy < rows; cy++) {
  let row = '';
  for (let cx = 0; cx < cols; cx++) {
    let rock = 0;
    for (let j = 0; j < C; j++) for (let i = 0; i < C; i++) rock += rockAt(cx * C + i, cy * C + j) ? 1 : 0;
    row += rock * 2 >= C * C ? '#' : '.';
  }
  floor.push(row);
}
const d = { v: 1, name: hint.name ?? deckName, cols, rows, cell: C, height: 8, drop: 10, n: 1, floors: [{ name: 'Ebene 0', rows: floor }], items: [], note: hint.note ?? `Aus dem Deck ${deckName}.` };
const dig = (x, y) => { const r = d.floors[0].rows[y]; d.floors[0].rows[y] = r.slice(0, x) + '.' + r.slice(x + 1); };
const add = (k, x, y, more = {}) => { const o = { id: k + d.n++, k, f: 0, x, y, ...more }; d.items.push(o); return o; };
// A deck's metres (x east, y north from the south-west corner) as a square of the drawing (row 0 the north edge).
const square = (x, y) => [Math.min(cols - 1, Math.floor(x / C)), Math.min(rows - 1, rows - 1 - Math.floor(y / C))];

// Rooms: their tallest ceiling and their names, a label at each room's north-west corner.
for (const line of section('ZONES')) {
  const [, x0, y0, x1, y1, ...tags] = line.split(/\s+/);
  const title = tags.find((t) => t.startsWith('title='))?.slice(6).replace(/_/g, ' ');
  const h = tags.find((t) => t.startsWith('height='));
  if (h) d.height = Math.max(d.height, +h.slice(7));
  if (title) add('label', Math.floor(+x0 / C), rows - Math.ceil(+y1 / C), { name: title });
}

// The squares a letter covers in the grid (doors) and each patch of cover.
const boxes = new Map();
grid.forEach((line, y) => [...line].forEach((c, x) => {
  if (!/[A-Zc]/.test(c)) return;
  const b = boxes.get(c) ?? { x0: x, x1: x, y0: y, y1: y, cells: [] };
  b.x0 = Math.min(b.x0, x); b.x1 = Math.max(b.x1, x); b.y0 = Math.min(b.y0, y); b.y1 = Math.max(b.y1, y);
  if (c === 'c') b.cells.push([x, y]);
  boxes.set(c, b);
}));
const doors = {};
for (const line of section('DOORS')) {
  const [letter, name, kind, state] = line.split(/\s+/), b = boxes.get(letter);
  if (!b) continue;
  const X = Math.floor(b.x0 / C), Y = Math.floor(b.y0 / C), w = Math.floor(b.x1 / C) - X + 1, h = Math.floor(b.y1 / C) - Y + 1;
  for (let y = Y; y < Y + h; y++) for (let x = X; x < X + w; x++) dig(x, y);
  const more = hint.doors[letter] ?? {};
  doors[letter] = add('door', X, Y, { w, h, d: state === 'open' ? 'open' : kind === 'shot' ? 'shot' : 'locked', name: more.name ?? name, ...(more.note ? { note: more.note } : {}), ...(more.all ? { all: true } : {}) }).id;
}
// Cover: one item a patch, at the middle of each group of cover squares that touch.
const cover = new Set((boxes.get('c')?.cells ?? []).map(([x, y]) => `${Math.floor(x / C)},${Math.floor(y / C)}`));
for (const k of cover) {
  const [x, y] = k.split(',').map(Number);
  if (cover.has(`${x - 1},${y}`) || cover.has(`${x},${y - 1}`)) continue; // one item a patch, at its north-west square
  add('cover', x, y);
}

// Markers: what HINTS names them; others by their tag, heroes other than the first left out (they start beside it).
const byTag = { exit: 'exit', find: 'find', generator: 'generator', terminal: 'console', guardian: 'other', repair: 'workshop', charge: 'quest' };
const placed = [];
for (const line of section('MARKERS')) {
  const [name, mx, my, angle, tags = ''] = line.split(/\s+/);
  const more = hint.markers[name] ?? (tags.includes('hero') ? (placed.some((p) => p.k === 'start') ? null : { k: 'start' }) : byTag[tags.split(',')[0]] ? { k: byTag[tags.split(',')[0]], name } : null);
  if (!more) continue;
  const [x, y] = square(+mx, +my);
  const o = add(more.k, x, y, { a: +angle, ...(more.name ? { name: more.name } : {}), ...(more.note ? { note: more.note } : {}) });
  if (more.to) o.to = [...more.to].map((l) => doors[l]).filter(Boolean);
  placed.push(o);
  // A sleeper woken by a door opening: a trigger in its doorway that wakes it.
  if (more.woken && doors[more.woken]) {
    const door = d.items.find((i) => i.id === doors[more.woken]);
    add('trigger', door.x, door.y - 1, { w: door.w, h: 1, to: [o.id], name: `${o.name ?? o.k} wacht auf` });
  }
}

// Emergency lamps: one in the middle of each zone whose light starts on emergency.
const zones = Object.fromEntries(section('ZONES').map((l) => { const [n, x0, y0, x1, y1] = l.split(/\s+/); return [n, [+x0, +y0, +x1, +y1]]; }));
for (const line of section('LIGHTS')) {
  const [, zone, state] = line.split(/\s+/), z = zones[zone];
  if (state !== 'emergency' || !z) continue;
  const [x, y] = square((z[0] + z[2]) / 2, (z[1] + z[3]) / 2);
  if (!d.items.some((o) => o.x === x && o.y === y)) add('lamp', x, y);
}

const json = JSON.stringify(d, null, 1) + '\n';
if (outPath) writeFileSync(outPath, json);
else process.stdout.write(json);
console.error(`${deckName}: ${cols} x ${rows} squares of ${C} m, ${d.items.length} items${outPath ? ' -> ' + outPath : ''}`);
