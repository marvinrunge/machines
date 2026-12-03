// What the map tools share (tools/maps): a planet's ground and obstacles, a scenario's lines, and a picture from above.
//
// A planet's heights come from the player's own game copy (classic/planets/<planet>/heights.bin, written by the exporter),
// its obstacles from the original's text files (data/original/models/planet/<planet>/<planet>.csp).
import { readFileSync, existsSync } from 'node:fs';
import { deflateSync } from 'node:zlib';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

export const Repo = join(dirname(fileURLToPath(import.meta.url)), '..', '..');

/** The ground of a planet: heights on a grid (4 m apart in the original's planets), x east, y north. */
export function loadHeights(planet) {
  const file = join(Repo, 'classic', 'planets', planet, 'heights.bin');
  if (!existsSync(file)) throw new Error(`${file} is missing: the planet's heights come from the game copy (run the exporter)`);
  const data = readFileSync(file);
  const cols = data.readInt32LE(0), rows = data.readInt32LE(4), spacing = data.readFloatLE(8);
  const h = new Float32Array(cols * rows);
  for (let i = 0; i < h.length; i++) h[i] = data.readFloatLE(12 + 4 * i);
  const cell = (cx, cy) => h[Math.min(Math.max(cy, 0), rows - 1) * cols + Math.min(Math.max(cx, 0), cols - 1)];
  /** The height at a point, between the grid's four corners round it. */
  const at = (x, y) => {
    const fx = x / spacing, fy = y / spacing;
    const cx = Math.floor(fx), cy = Math.floor(fy), tx = fx - cx, ty = fy - cy;
    return (cell(cx, cy) * (1 - tx) + cell(cx + 1, cy) * tx) * (1 - ty) + (cell(cx, cy + 1) * (1 - tx) + cell(cx + 1, cy + 1) * tx) * ty;
  };
  let low = Infinity, high = -Infinity;
  for (const v of h) { if (v < low) low = v; if (v > high) high = v; }
  return { cols, rows, spacing, h, cell, at, low, high, width: (cols - 1) * spacing, depth: (rows - 1) * spacing };
}

/** The obstacles of a planet's .csp: rock (OBSTACLE), water (WATER) and what only fliers and shots pass (LOW_OBSTACLE). */
export function loadSpace(planet) {
  const lines = readFileSync(join(Repo, 'data', 'original', 'models', 'planet', planet, `${planet}.csp`), 'latin1').split(/\r?\n/);
  const obstacles = [];
  for (let i = 0; i < lines.length; i++) {
    const words = lines[i].trim().split(/\s+/);
    if (!['OBSTACLE', 'WATER', 'LOW_OBSTACLE'].includes(words[0])) continue;
    const count = Number(words[1]);
    const pts = [];
    while (pts.length < count && ++i < lines.length) {
      const p = lines[i].trim().split(/\s+/).map(Number);
      if (p.length >= 2 && p.every(Number.isFinite)) pts.push([p[0], p[1]]);
    }
    const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
    obstacles.push({ kind: words[0], height: Number(words[2]), pts, x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys) });
  }
  return obstacles;
}

export function inside(o, x, y) {
  if (x < o.x0 || x > o.x1 || y < o.y0 || y > o.y1) return false;
  let hit = false;
  for (let i = 0, j = o.pts.length - 1; i < o.pts.length; j = i++) {
    const [xi, yi] = o.pts[i], [xj, yj] = o.pts[j];
    if ((yi > y) !== (yj > y) && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) hit = !hit;
  }
  return hit;
}

/** How far the point is from the obstacle's edge (0 inside). */
export function distanceTo(o, x, y) {
  if (inside(o, x, y)) return 0;
  let best = Infinity;
  for (let i = 0, j = o.pts.length - 1; i < o.pts.length; j = i++) {
    const [ax, ay] = o.pts[j], [bx, by] = o.pts[i];
    const dx = bx - ax, dy = by - ay, len = dx * dx + dy * dy;
    const t = len === 0 ? 0 : Math.min(1, Math.max(0, ((x - ax) * dx + (y - ay) * dy) / len));
    best = Math.min(best, Math.hypot(x - ax - t * dx, y - ay - t * dy));
  }
  return best;
}

/** What a scenario places: mineral sites, each race's buildings and machines, and the places its conditions name. */
export function parseScenario(text) {
  const scn = { sites: [], races: [], places: [] };
  let race = null, section = null;
  for (const raw of text.split(/\r?\n/)) {
    const line = raw.replace(/\/\/.*$/, '').trim();
    if (!line) continue;
    const w = line.split(/\s+/);
    if (w[0] === 'RACE' && w.length >= 3) { race = { race: w[1], script: w[2], constructions: [], machines: [] }; scn.races.push(race); section = null; }
    else if (w[0] === 'ENDRACE') { race = null; section = null; }
    else if (w[0] === 'SITE') scn.sites.push({ grade: Number(w[1]), ore: Number(w[2]), x: Number(w[3]), y: Number(w[4]), level: w[6] ?? '' });
    else if (w[0] === 'REACHED_LOCATION') { const at = w.indexOf('AT'); scn.places.push({ name: w[1], x: Number(w[at + 1]), y: Number(w[at + 2]), range: Number(w[at + 4]) }); }
    else if (race && (w[0] === 'CONSTRUCTIONS' || w[0] === 'MACHINES')) section = w[0];
    else if (race && section === 'CONSTRUCTIONS' && Number.isFinite(Number(w[2])) && Number.isFinite(Number(w[3])))
      race.constructions.push({ type: w[0], level: Number(w[1]), x: Number(w[2]), y: Number(w[3]), angle: Number(w[5]), rest: w.slice(6) });
    else if (race && section === 'MACHINES' && Number.isFinite(Number(w[3])) && Number.isFinite(Number(w[4])))
      race.machines.push({ type: w[0], level: Number(w[1]), x: Number(w[3]), y: Number(w[4]), rest: w.slice(6) });
  }
  return scn;
}

// A 3 x 5 pixel font.
const Font = {
  A: '010101111101101', B: '110101110101110', C: '011100100100011', D: '110101101101110', E: '111100110100111', F: '111100110100100',
  G: '011100101101011', H: '101101111101101', I: '111010010010111', J: '001001001101010', K: '101101110101101', L: '100100100100111',
  M: '101111111101101', N: '110101101101101', O: '010101101101010', P: '110101110100100', Q: '010101101011001', R: '110101110101101',
  S: '011100010001110', T: '111010010010010', U: '101101101101111', V: '101101101101010', W: '101101111111101', X: '101101010101101',
  Y: '101101010010010', Z: '111001010100111',
  0: '111101101101111', 1: '010110010010111', 2: '110001010100111', 3: '110001010001110', 4: '101101111001001', 5: '111100110001110',
  6: '011100111101111', 7: '111001010010010', 8: '111101111101111', 9: '111101111001110',
  '-': '000000111000000', '.': '000000000000010', ':': '000010000010000', '_': '000000000000111', '/': '001001010100100', '+': '000010111010000',
};

export const RaceColour = { RED: [235, 50, 40], BLUE: [70, 120, 255], GREEN: [60, 210, 80], YELLOW: [245, 215, 40] };

/** A picture as the game's map shows the planet (x to the right, y down): x and y in metres, scale pixels a metre. */
export class Picture {
  constructor(width, depth, scale) {
    this.scale = scale; this.depth = depth;
    this.w = Math.ceil(width * scale); this.h = Math.ceil(depth * scale);
    this.px = new Uint8Array(this.w * this.h * 3);
  }
  put(px, py, [r, g, b], share = 1) {
    if (px < 0 || py < 0 || px >= this.w || py >= this.h) return;
    const i = (py * this.w + px) * 3;
    this.px[i] = this.px[i] * (1 - share) + r * share; this.px[i + 1] = this.px[i + 1] * (1 - share) + g * share; this.px[i + 2] = this.px[i + 2] * (1 - share) + b * share;
  }
  at(x, y) { return [Math.round(x * this.scale), Math.round(y * this.scale)]; }
  disc(x, y, radius, colour, share = 1) {
    const [cx, cy] = this.at(x, y), r = Math.max(1, Math.round(radius * this.scale));
    for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) if (i * i + j * j <= r * r) this.put(cx + i, cy + j, colour, share);
  }
  ring(x, y, radius, colour) {
    const [cx, cy] = this.at(x, y), r = Math.max(2, Math.round(radius * this.scale));
    for (let a = 0; a < 360; a += Math.max(0.5, 30 / r)) this.put(Math.round(cx + Math.cos(a * Math.PI / 180) * r), Math.round(cy + Math.sin(a * Math.PI / 180) * r), colour);
  }
  box(x, y, halfWidth, halfDepth, colour, share = 1) {
    const [x0, y0] = this.at(x - halfWidth, y - halfDepth), [x1, y1] = this.at(x + halfWidth, y + halfDepth);
    for (let j = y0; j <= Math.max(y1, y0 + 1); j++) for (let i = x0; i <= Math.max(x1, x0 + 1); i++) this.put(i, j, colour, share);
  }
  line(ax, ay, bx, by, colour) {
    const [x0, y0] = this.at(ax, ay), [x1, y1] = this.at(bx, by), n = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0), 1);
    for (let k = 0; k <= n; k++) this.put(Math.round(x0 + (x1 - x0) * k / n), Math.round(y0 + (y1 - y0) * k / n), colour);
  }
  /** Text with its top left corner at the pixel, on a dark plate so it reads on any ground. */
  text(px, py, words, colour = [255, 255, 255], size = 1) {
    const s = String(words).toUpperCase();
    for (let j = -1; j <= 5 * size; j++) for (let i = -1; i <= s.length * 4 * size - size; i++) this.put(px + i, py + j, [0, 0, 0], 0.55);
    let tx = px;
    for (const ch of s) {
      const glyph = Font[ch];
      if (glyph) for (let k = 0; k < 15; k++) if (glyph[k] === '1') for (let b = 0; b < size * size; b++) this.put(tx + (k % 3) * size + (b % size), py + Math.floor(k / 3) * size + Math.floor(b / size), colour);
      tx += 4 * size;
    }
  }
  label(x, y, words, colour, size = 1) { const [cx, cy] = this.at(x, y); this.text(cx + 4, cy - 2, words, colour, size); }
  png() { return encodePng(this.px, this.w, this.h); }
}

/** The ground from above, laid out as the game's map (y down): lit from the top left, tinted by height, rock dark, water blue, a grid line every 200 m. */
export function drawGround(heights, space, scale, grid = 200) {
  const pic = new Picture(heights.width, heights.depth, scale);
  const span = Math.max(1, heights.high - heights.low);
  for (let py = 0; py < pic.h; py++)
    for (let px = 0; px < pic.w; px++) {
      const x = px / scale, y = py / scale;
      const z = heights.at(x, y), dx = heights.at(x + 2, y) - heights.at(x - 2, y), dy = heights.at(x, y + 2) - heights.at(x, y - 2);
      const light = Math.min(1.5, Math.max(0.35, 1 - (dy + dx) * 0.18));
      const t = (z - heights.low) / span;
      pic.put(px, py, [(95 + 110 * t) * light, (80 + 100 * t) * light, (60 + 80 * t) * light].map((v) => Math.min(255, v)));
    }
  const tint = { OBSTACLE: [35, 35, 40], WATER: [30, 80, 170], LOW_OBSTACLE: [110, 70, 40] };
  for (const o of space) {
    const [x0, y0] = pic.at(o.x0, o.y0), [x1, y1] = pic.at(o.x1, o.y1);
    for (let py = y0; py <= y1; py++) for (let px = x0; px <= x1; px++) if (inside(o, px / scale, py / scale)) pic.put(px, py, tint[o.kind], 0.6);
  }
  if (grid > 0) {
    for (let x = grid; x < heights.width; x += grid) { for (let py = 0; py < pic.h; py++) pic.put(Math.round(x * scale), py, [255, 255, 255], 0.16); pic.text(Math.round(x * scale) + 2, 2, x, [230, 230, 230]); }
    for (let y = grid; y < heights.depth; y += grid) { const py = Math.round(y * scale); for (let px = 0; px < pic.w; px++) pic.put(px, py, [255, 255, 255], 0.16); pic.text(2, py + 2, y, [230, 230, 230]); }
  }
  return pic;
}

/** A scenario's sites, buildings and machines on the picture. */
export function drawScenario(pic, scn) {
  for (const s of scn.sites) { pic.disc(s.x, s.y, 7, [0, 235, 235]); pic.ring(s.x, s.y, 10, [0, 0, 0]); }
  for (const r of scn.races) {
    const colour = RaceColour[r.race] ?? [255, 255, 255];
    for (const c of r.constructions) { pic.box(c.x, c.y, c.type === 'POD' ? 14 : 9, c.type === 'POD' ? 14 : 9, colour); if (c.type === 'POD') pic.ring(c.x, c.y, 26, [255, 255, 255]); }
    for (const m of r.machines) pic.disc(m.x, m.y, 3.5, colour);
  }
  for (const p of scn.places) { pic.ring(p.x, p.y, p.range, [255, 255, 255]); pic.label(p.x, p.y, p.name, [255, 255, 255]); }
}

/** An 8-bit RGB PNG of the pixels. */
export function encodePng(px, w, h) {
  const raw = Buffer.alloc((w * 3 + 1) * h);
  for (let y = 0; y < h; y++) { raw[y * (w * 3 + 1)] = 0; Buffer.from(px.buffer, y * w * 3, w * 3).copy(raw, y * (w * 3 + 1) + 1); }
  const crcTable = Array.from({ length: 256 }, (_, n) => { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; return c >>> 0; });
  const crc = (buf) => { let c = 0xffffffff; for (const b of buf) c = crcTable[(c ^ b) & 0xff] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; };
  const chunk = (type, data) => {
    const len = Buffer.alloc(4); len.writeUInt32BE(data.length);
    const body = Buffer.concat([Buffer.from(type, 'ascii'), data]);
    const sum = Buffer.alloc(4); sum.writeUInt32BE(crc(body));
    return Buffer.concat([len, body, sum]);
  };
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(w, 0); ihdr.writeUInt32BE(h, 4); ihdr[8] = 8; ihdr[9] = 2;
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', ihdr), chunk('IDAT', deflateSync(raw, { level: 9 })), chunk('IEND', Buffer.alloc(0))]);
}
