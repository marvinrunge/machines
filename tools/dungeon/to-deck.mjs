// Turns a dungeon drawn in the editor (format: README.md) into a level of the game: data/planets/<name>/<name>.deck with its
// floors at their heights (GROUND), and the planet's flat tiles (.psf) and dark light (.env). Then tools/deck/deck.mjs makes
// the rest from the deck. Used by a small script for each level, which may move parts first (tools/dungeon/bunker.mjs).
//
// A deck is one plan: nothing lies over anything else. Where the drawing has one floor over another, the parts have to be
// moved apart first (Plan.move, Plan.mirror, Plan.fill); toDeck names every square that still has two.
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const repo = resolve(dirname(fileURLToPath(import.meta.url)), '..', '..');
const W = (o) => o.w ?? 1, H = (o) => o.h ?? 1;
const Walls = ['door', 'secret'], Enemies = ['flame', 'gatling', 'pulse', 'grunt1', 'grunt2', 'grunt2f', 'grunt3', 'reaper2'];

/** A drawing whose parts can be moved: floors as sets of squares, the items with them. */
export class Plan {
  constructor(d) {
    this.d = structuredClone(d);
    this.floors = d.floors.map((f) => new Set(f.rows.flatMap((r, y) => [...r].flatMap((c, x) => (c === '.' ? [`${x},${y}`] : [])))));
  }

  item(id) { const o = this.d.items.find((i) => i.id === id); if (!o) throw Error(`no item ${id}`); return o; }

  static in(r, x, y) { return x >= r.x && x < r.x + r.w && y >= r.y && y < r.y + r.h; }

  /** The squares of a floor in a rectangle, with the items on them, taken to other places. */
  #carry(f, r, to) {
    const taken = [...this.floors[f]].map((k) => k.split(',').map(Number)).filter(([x, y]) => Plan.in(r, x, y));
    for (const [x, y] of taken) this.floors[f].delete(`${x},${y}`);
    for (const [x, y] of taken) this.floors[f].add(to(x, y).join(','));
    for (const o of this.d.items) if (o.f === f && o.k !== 'ramp' && Plan.in(r, o.x, o.y)) {
      const [a, b] = [to(o.x, o.y), to(o.x + W(o) - 1, o.y + H(o) - 1)];
      [o.x, o.y] = [Math.min(a[0], b[0]), Math.min(a[1], b[1])];
    }
  }

  move(f, r, dx, dy) { this.#carry(f, r, (x, y) => [x + dx, y + dy]); }

  /** Turned over about the line x = a + b halves: a square at x goes to sum - x. */
  mirror(f, r, sum) { this.#carry(f, r, (x, y) => [sum - x, y]); }

  dig(f, x, y, w, h) { for (let j = y; j < y + h; j++) for (let i = x; i < x + w; i++) this.floors[f].add(`${i},${j}`); }

  fill(f, x, y, w, h) { for (let j = y; j < y + h; j++) for (let i = x; i < x + w; i++) this.floors[f].delete(`${i},${j}`); }

  ramp(id, change) { Object.assign(this.item(id), change); }
}

/** Letters of the items in an order that stays: doors first, then the secret walls. */
function letters(items) {
  const doors = [...items.filter((o) => o.k === 'door'), ...items.filter((o) => o.k === 'secret')];
  if (doors.length > 26) throw Error(`${doors.length} doors and secret walls, a deck has 26 letters`);
  return new Map(doors.map((o, i) => [o.id, String.fromCharCode(65 + i)]));
}

/** What a link does to its target: opens it, shuts it, or wakes it (the editor's closes()). */
function deed(source, target) {
  if (!Walls.includes(target.k)) return 'wake';
  const says = source.act?.[target.id];
  return (says ? says === 'shut' : target.d === 'open' && !Enemies.includes(source.k)) ? 'shut' : 'open';
}

export function toDeck(plan, { name, title, names = {}, corridor = 8 }) {
  const { d, floors } = plan, C = d.cell, items = d.items, base = d.base ?? 0;
  const problems = [];
  // The plan's own frame: a square of rock round everything, and as many squares as fill the planet's 8 m tiles.
  const ramps = items.filter((o) => o.k === 'ramp');
  const onRamp = (f, x, y) => ramps.find((o) => (o.f === f || o.f === f - 1) && Plan.in({ x: o.x, y: o.y, w: W(o), h: H(o) }, x, y));
  const cells = new Map(); // "x,y" -> { f, ramp }
  for (const o of ramps) for (let y = o.y; y < o.y + H(o); y++) for (let x = o.x; x < o.x + W(o); x++) cells.set(`${x},${y}`, { f: o.f, ramp: o });
  floors.forEach((set, f) => {
    for (const k of set) {
      const [x, y] = k.split(',').map(Number);
      const before = cells.get(k);
      if (onRamp(f, x, y)) continue;
      if (before) problems.push(`square ${k} is open on floor ${d.floors[before.f].name} and on ${d.floors[f].name}`);
      cells.set(k, { f });
    }
  });
  const all = [...cells.keys()].map((k) => k.split(',').map(Number));
  const tile = 8 / C;
  const x0 = Math.min(...all.map((p) => p[0])) - 1, y0 = Math.min(...all.map((p) => p[1])) - 1;
  const round = (n) => Math.ceil(n / tile) * tile;
  const cols = round(Math.max(...all.map((p) => p[0])) + 2 - x0), rows = round(Math.max(...all.map((p) => p[1])) + 2 - y0);
  // The drawing's row 0 is the north edge, a deck's y runs north.
  const X = (x) => (x - x0) * C, Y = (y) => (rows - (y - y0)) * C;
  const rect = (o) => ({ x0: X(o.x), x1: X(o.x + W(o)), y0: Y(o.y + H(o)), y1: Y(o.y) });
  const floorZ = (f) => (base - f) * d.drop || 0;
  // Different floors side by side with no wall between would be a cliff.
  const touch = (a, b, dx) => {
    if (a.ramp === b.ramp && (a.ramp || a.f === b.f)) return true;
    const r = a.ramp ?? b.ramp;
    if (!r) return false;
    const other = a.ramp ? b : a;
    const along = r.a % 2 === 0;
    return (dx !== 0) === along && (other.f === r.f || other.f === r.f + 1);
  };
  for (const [k, a] of cells) {
    const [x, y] = k.split(',').map(Number);
    for (const [dx, dy] of [[1, 0], [0, 1]]) {
      const b = cells.get(`${x + dx},${y + dy}`);
      if (b && !touch(a, b, dx)) problems.push(`square ${k} (${d.floors[a.f].name}${a.ramp ? ', ramp' : ''}) meets ${x + dx},${y + dy} (${d.floors[b.f].name}${b.ramp ? ', ramp' : ''}) at another height`);
    }
  }

  const letter = letters(items);
  const M = Array.from({ length: rows * C }, () => Array(cols * C).fill('#')); // by y
  const paint = (r, c) => { for (let y = r.y0; y < r.y1; y++) for (let x = r.x0; x < r.x1; x++) M[y][x] = c; };
  for (const [k] of cells) { const [x, y] = k.split(',').map(Number); paint(rect({ x, y }), '.'); }
  for (const o of items.filter((i) => Walls.includes(i.k))) paint(rect(o), letter.get(o.id));

  // ---- rooms: each floor and ramp cut into the largest rectangles
  const zones = [], lights = [], ground = [];
  const doorCell = new Set(items.filter((o) => Walls.includes(o.k)).flatMap((o) => { const s = []; for (let y = o.y; y < o.y + H(o); y++) for (let x = o.x; x < o.x + W(o); x++) s.push(`${x},${y}`); return s; }));
  const lampAt = items.filter((o) => o.k === 'lamp');
  const left = new Set([...cells.keys()].filter((k) => !doorCell.has(k) && !cells.get(k).ramp));
  const rooms = ramps.map((o) => ({ x: o.x, y: o.y, w: W(o), h: H(o), f: o.f, ramp: o }));
  while (left.size) {
    let best = null;
    for (const k of left) {
      const [x, y] = k.split(',').map(Number), f = cells.get(k).f;
      let w = Infinity;
      for (let h = 1; ; h++) {
        let n = 0;
        while (n < w && left.has(`${x + n},${y + h - 1}`) && cells.get(`${x + n},${y + h - 1}`).f === f) n++;
        if (!n) break;
        w = n;
        if (!best || w * h > best.w * best.h) best = { x, y, w, h, f };
      }
    }
    for (let y = best.y; y < best.y + best.h; y++) for (let x = best.x; x < best.x + best.w; x++) left.delete(`${x},${y}`);
    rooms.push(best);
  }
  // Where Ike and Bob do not fit: their Grunts are 4.3 m wide, so a way one square (4 m) wide is the Locator's, and the old
  // Grunts'. What a block of 2 x 2 squares reaches from the start is theirs.
  const start = items.find((o) => o.k === 'start');
  const wide = new Set(), queue = [];
  const block = (x, y) => { if (!wide.has(`${x},${y}`) && [[0, 0], [1, 0], [0, 1], [1, 1]].every(([i, j]) => cells.has(`${x + i},${y + j}`))) { wide.add(`${x},${y}`); queue.push([x, y]); } };
  if (start) for (const [i, j] of [[0, 0], [-1, 0], [0, -1], [-1, -1]]) block(start.x + i, start.y + j);
  while (queue.length) { const [x, y] = queue.pop(); for (const [i, j] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) block(x + i, y + j); }
  const roomy = (r) => { for (let y = r.y - 1; y < r.y + r.h; y++) for (let x = r.x - 1; x < r.x + r.w; x++) if (wide.has(`${x},${y}`)) return true; return false; };
  const heightOf = (r) => (Math.min(r.w, r.h) * C <= corridor ? Math.min(8, d.height) : d.height);
  rooms.forEach((r, i) => {
    const b = rect(r), id = `r${i + 1}`;
    const label = items.find((o) => o.k === 'label' && o.f === r.f && Plan.in(r, o.x, o.y));
    zones.push(`${id} ${b.x0} ${b.y0} ${b.x1} ${b.y1} room height=${heightOf(r)}${roomy(r) ? '' : ' nogrunt'} title=${(label?.name ?? (r.ramp ? 'Rampe' : 'Gang')).replace(/\s+/g, '_')}`);
    // Only where the drawing has a lamp do the emergency lamps burn; the generator lights them all.
    lights.push(`lamps_${id} ${id} ${lampAt.some((o) => o.f === r.f && Plan.in(r, o.x, o.y)) ? 'emergency' : 'off'}`);
  });
  floors.forEach((_, f) => {
    if (floorZ(f) === 0) return;
    // Doors too stand on their floor: rectangles over all its squares.
    const set = new Set([...cells].filter(([, c]) => c.f === f && !c.ramp).map(([k]) => k));
    let n = 0;
    for (const k of [...set].sort((a, b) => { const [p, q] = [a.split(',').map(Number), b.split(',').map(Number)]; return p[1] - q[1] || p[0] - q[0]; })) {
      if (!set.has(k)) continue;
      const [x, y] = k.split(',').map(Number);
      let w = 1, h = 1;
      while (set.has(`${x + w},${y}`)) w++;
      const full = (yy) => Array.from({ length: w }, (_, i) => set.has(`${x + i},${yy}`)).every(Boolean);
      while (full(y + h)) h++;
      for (let j = y; j < y + h; j++) for (let i = x; i < x + w; i++) set.delete(`${i},${j}`);
      const b = rect({ x, y, w, h });
      ground.push(`f${f}_${++n} ${b.x0} ${b.y0} ${b.x1} ${b.y1} ${floorZ(f)}`);
    }
  });
  for (const o of ramps) {
    const b = rect(o), [hi, lo] = [floorZ(o.f), floorZ(o.f + 1)];
    // Downhill: 0 east, 1 south, 2 west, 3 north; low and high are at the west or south edge and the one across.
    const [axis, first, second] = [['x', hi, lo], ['y', lo, hi], ['x', lo, hi], ['y', hi, lo]][o.a];
    ground.push(`${o.id} ${b.x0} ${b.y0} ${b.x1} ${b.y1} ${axis} ${first} ${second}`);
  }

  // ---- what stands there
  const marker = new Map(items.map((o) => [o.id, names[o.id] ?? `${o.k}_${o.id.replace(/^\D+/, '') || o.id}`]));
  const links = (o) => {
    const by = { open: [], shut: [], wake: [] };
    for (const id of new Set(o.to ?? [])) {
      const t = items.find((i) => i.id === id);
      if (t) by[deed(o, t)].push(Walls.includes(t.k) ? letter.get(id) : marker.get(id));
    }
    return [by.open.length && `open=${by.open.sort().join('')}`, by.shut.length && `shut=${by.shut.sort().join('')}`, by.wake.length && `wake=${by.wake.join(',')}`].filter(Boolean);
  };
  const asleep = new Set(items.flatMap((o) => (o.to ?? [])));
  const openSquare = (f, x, y) => { const c = cells.get(`${x},${y}`); return c && (c.f === f || c.ramp) && !doorCell.has(`${x},${y}`); };
  const Sides = [[0, -1, 90], [-1, 0, 180], [1, 0, 0], [0, 1, 270]]; // north, west, east, south, with the deck's angle
  const markers = [], boxes = [];
  const put = (o, x, y, angle, tags) => markers.push(`${marker.get(o.id)} ${x} ${y} ${angle} ${tags.filter(Boolean).join(' ')}`.trim());
  /** A block against the nearest wall of its square (north first), deep metres of it, and the free point before it. */
  const against = (o, deep) => {
    const [dx, dy, angle] = Sides.find(([i, j]) => !cells.has(`${o.x + i},${o.y + j}`)) ?? Sides[0];
    const b = rect(o);
    const r = dx ? { x0: dx > 0 ? b.x1 - deep : b.x0, x1: dx > 0 ? b.x1 : b.x0 + deep, y0: b.y0, y1: b.y1 }
      : { x0: b.x0, x1: b.x1, y0: dy < 0 ? b.y1 - deep : b.y0, y1: dy < 0 ? b.y1 : b.y0 + deep };
    const free = (C - deep) / 2, mid = [(b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2];
    return { r, angle, at: [mid[0] - dx * (C / 2 - free), mid[1] + dy * (C / 2 - free)] };
  };
  const seen = new Set();
  for (const o of items) {
    if (['label', 'lamp', 'ramp'].includes(o.k) || Walls.includes(o.k)) continue;
    const c = cells.get(`${o.x},${o.y}`);
    if (!c || (c.f !== o.f && !c.ramp)) { problems.push(`${o.name ?? o.k} (${o.id}) stands in the rock at ${o.x},${o.y}`); continue; }
    const b = rect(o), mid = [(b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2], a = o.a ?? 0;
    if (o.k === 'trigger') { zones.push(`${marker.get(o.id)} ${b.x0} ${b.y0} ${b.x1} ${b.y1} trigger ${[...links(o), o.wait && `wait=${o.wait}`, o.again && 'again'].filter(Boolean).join(' ')}`); continue; }
    // Two of a kind on one square, the one without a link: drawn over each other by mistake.
    const twin = items.find((i) => i !== o && i.k === o.k && i.f === o.f && i.x === o.x && i.y === o.y && (i.to?.length ?? 0) > (o.to?.length ?? 0));
    if (twin) { console.log(`left out: ${o.id}, ${twin.id} stands on the same square`); continue; }
    if (o.k === 'start') {
      const f = [Math.cos(a * Math.PI / 180), Math.sin(a * Math.PI / 180)].map(Math.round), side = [-f[1], f[0]];
      [['spawn_l7', 0, 0], ['spawn_ike', -7, 5], ['spawn_bob', -7, -5]].forEach(([n, along, across]) =>
        markers.push(`${n} ${mid[0] + f[0] * along + side[0] * across} ${mid[1] + f[1] * along + side[1] * across} ${a} hero`));
    } else if (Enemies.includes(o.k)) put(o, ...mid, a, ['enemy', `unit=${o.k}`, asleep.has(o.id) && 'asleep', ...links(o)]);
    else if (o.k === 'exit') put(o, ...mid, a, ['exit']);
    // The workshop: the prologue's repair station on the floor, which opens the hangar (Machines.Sim.Story.Workshop).
    else if (o.k === 'workshop') put(o, ...mid, a, ['repair']);
    else if (o.k === 'cover') {
      // The side the crates stand on: a, 0 east and 90 north.
      const e = [{ x0: b.x1 - 2 }, { y0: b.y1 - 2 }, { x1: b.x0 + 2 }, { y1: b.y0 + 2 }][((a / 90) | 0) & 3];
      boxes.push({ ...b, ...e });
    } else if (o.k === 'lever') { const p = against(o, 1); put(o, ...p.at, p.angle, ['console', 'use=lever', ...links(o)]); }
    else if (o.k === 'generator') {
      const side = [...Sides].reverse().find(([i, j]) => openSquare(o.f, o.x + i, o.y + j) && !items.some((q) => q !== o && q.f === o.f && q.x === o.x + i && q.y === o.y + j));
      if (!side) { problems.push(`${o.id}: no free square beside the generator`); continue; }
      boxes.push(b);
      put(o, mid[0] + side[0] * (C / 2 + 2), mid[1] - side[1] * (C / 2 + 2), (side[2] + 180) % 360, ['engine', 'use=generator', ...links(o)]);
    } else {
      const p = against(o, o.k === 'console' ? 1 : 2);
      boxes.push(p.r);
      const number = /(\d+)\s*BMU/.exec(o.name ?? '')?.[1];
      put(o, ...p.at, p.angle, [{ console: 'console', find: 'console', weapon: 'shelf', bmu: 'find', quest: 'find' }[o.k], `use=${o.k}`, number && `bmu=${number}`, ...links(o)]);
    }
    seen.add(o.id);
  }
  for (const b of boxes) for (let y = b.y0; y < b.y1; y++) for (let x = b.x0; x < b.x1; x++) { if (M[y][x] === '.') M[y][x] = 'c'; }

  const doors = [];
  for (const [id, l] of letter) {
    const o = plan.item(id), across = Math.max(W(o), H(o)) * C;
    const kind = o.k === 'secret' ? 'secret' : o.d === 'shot' ? 'shot' : across >= 12 ? 'blast' : 'door';
    doors.push(`${l} ${marker.get(id)} ${kind} ${o.k === 'door' && o.d === 'auto' ? 'closed' : 'locked'}`);
    const b = rect(o);
    zones.push(`slot_${l} ${b.x0} ${b.y0} ${b.x1} ${b.y1} slot ${[o.all && 'all', o.d === 'open' && 'open'].filter(Boolean).join(' ')}`.trim());
  }
  if (problems.length) throw Error(`${title}:\n  ${problems.join('\n  ')}`);

  const section = (k, l) => [k, ...l, `END${k}`, ''];
  const text = [
    `// ${title}: written by tools/dungeon/${name}.mjs from the player's drawing (tools/dungeon/levels/${name}.json); edit those, not this.`,
    '// 1 m a character, x east, y north, the first row of the grid the north edge; GROUND has how high the floors lie.', '',
    `DECK ${name} ${cols * C} ${rows * C} 1`, 'GRID', ...[...M].reverse().map((r) => r.join('')), 'ENDGRID', '',
    ...section('DOORS', doors), ...section('MARKERS', markers), ...section('PROPS', []), ...section('ZONES', zones), ...section('LIGHTS', lights),
    ...section('GROUND', ground), ...section('CAMS', []), ...section('RAILS', []),
  ].join('\n');
  const folder = join(repo, 'data', 'planets', name);
  mkdirSync(folder, { recursive: true });
  writeFileSync(join(folder, `${name}.deck`), text);
  const [tx, ty] = [cols * C / 8, rows * C / 8];
  const psf = [`PLANET_SIZE ${tx} ${ty}`, 'TILE_SIZE 8', 'TILE_CELLS 2 2', 'TILE_BOUNDS -4 -4 4 4', 'BACKGROUND_FILE none', '',
    `// ${title}: flat tiles under the deck (${cols * C} x ${rows * C} m). Floors, walls and doors come from ${name}.deck.`, ''];
  for (let y = 0; y < ty; y++) for (let x = 0; x < tx; x++) psf.push(`// Tile(${x},${y})`, 'ROTATION 0', 'HEIGHT 0', 'TILE lodlack.lod', '');
  writeFileSync(join(folder, `${name}.psf`), psf.join('\n'));
  const light = readFileSync(join(repo, 'data', 'planets', 'prolog', 'prolog.env'), 'latin1').replace(/\r\n/g, '\n');
  writeFileSync(join(folder, `${name}.env`), `// ${title}: the prologue's deck light (prolog.env), dark enough that the sim counts it as night. Written by tools/dungeon/${name}.mjs.\n`
    + light.split('\n').slice(light.startsWith('//') ? 3 : 0).join('\n'), 'latin1');
  console.log(`${name}: ${cols * C} x ${rows * C} m, ${rooms.length} rooms, ${doors.length} doors, ${markers.length} markers, ${ground.length} pieces of floor`);
  return { letter, marker };
}
