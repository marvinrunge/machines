#!/usr/bin/env node
// Builds a ship deck (data/planets/<p>/<p>.deck) from a room plan, for the story's interiors after the prologue: the
// greybox a chapter starts from. The plan is one command a line (// comments), applied in order onto a deck of solid wall
// (or onto another deck, with base):
//
//   deck <name> <width> <depth> [scale]     the deck's name and size in metres (multiples of 30, the .psf's tiles); scale
//                                           is the DECK line's gap scale (2, as the prologue's: see deck.mjs GapScale)
//   title <words>                           the first line of the deck's header; note <words> adds further lines
//   base <deck file>                        start from that deck (its cells, doors, markers, props, zones, lights, cams,
//                                           rails, slides) instead of solid wall; the size must match (the wreck of act 2)
//   room <name> x0 y0 x1 y1 [h=<m>] [s=<section>] [tags] [| Title]
//                                           floor over [x0,x1) x [y0,y1) and a zone tagged room height= section=
//   duct <name> x0 y0 x1 y1 [s=<section>] [| Title]     the same of crawl duct (v), 3 m high
//   fill <c> x0 y0 x1 y1                    cells of one legend character (# . v ^ g c = h)
//   door <L> <name> <kind> <state> x0 y0 x1 y1    a door slot of letter L (A-Z) and its DOORS line
//   marker <name> x y [angle] [tags]   prop <name> <type> x y angle id   zone <name> x0 y0 x1 y1 [tags]
//   light <name> <zone> on|off|emergency    cam <name> x y z yaw pitch
//   drop marker|prop|zone|light|cam|rail|slide|door <name or letter>     leaves one of the base's out (a door's slot
//                                           stays as drawn: fill it)
//
// A name given again replaces the one before (so a plan can move the base's things). It writes the .deck, the flat .psf
// and, where there is none yet, the .env (the prologue's dark ship). Then run deck.mjs on the deck for the greybox, the
// scenario, the picture and the reach report:
//   node tools/deck/build.mjs tools/deck/plans/<p>.plan && node tools/deck/deck.mjs data/planets/<p>/<p>.deck
// Once a deck is tuned by hand it is the file to edit, and its plan is only the record of how it began.
import { readFileSync, writeFileSync, mkdirSync, existsSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parseDeck } from './deck.mjs';

const repo = resolve(dirname(fileURLToPath(import.meta.url)), '..', '..');
const planPath = process.argv[2];
if (!planPath) { console.error('usage: node tools/deck/build.mjs <plan>'); process.exit(1); }

const Tile = 30;
const Cells = '#.v^gc=h';
let deck = null;
const titles = [], header = [];
let fromBase = null;

const lines = readFileSync(planPath, 'utf8').split(/\r?\n/);
lines.forEach((raw, i) => {
  const fail = (why) => { console.error(`build: ${planPath}:${i + 1}: ${why}`); process.exit(1); };
  const [body, title] = raw.replace(/\/\/.*$/, '').split('|').map((s) => s.trim());
  if (!body) return;
  const w = body.split(/\s+/);
  const n = (k) => { const v = Number(w[k]); if (!Number.isFinite(v)) fail(`'${w[k]}' is no number`); return v; };
  const need = () => deck ?? fail('the plan must begin with deck <name> <width> <depth>');
  const rect = (k) => {
    const r = { x0: n(k), y0: n(k + 1), x1: n(k + 2), y1: n(k + 3) };
    const d = need();
    if (![r.x0, r.y0, r.x1, r.y1].every(Number.isInteger)) fail('cells are whole metres');
    if (r.x0 < 0 || r.y0 < 0 || r.x1 > d.width || r.y1 > d.height || r.x0 >= r.x1 || r.y0 >= r.y1) fail(`the rectangle ${r.x0} ${r.y0} ${r.x1} ${r.y1} is empty or leaves the deck`);
    return r;
  };
  const fill = (c, r) => { for (let y = r.y0; y < r.y1; y++) { const row = deck.height - 1 - y; deck.rows[row] = deck.rows[row].slice(0, r.x0) + c.repeat(r.x1 - r.x0) + deck.rows[row].slice(r.x1); } };
  const put = (list, key, item) => { const at = list.findIndex((o) => o[key] === item[key]); if (at >= 0) list[at] = item; else list.push(item); };
  switch (w[0]) {
    case 'deck': {
      const [width, height] = [n(2), n(3)];
      if (width % Tile || height % Tile) fail(`the size must be multiples of ${Tile} m`);
      deck = { name: w[1], width, height, scale: w[4] !== undefined ? n(4) : 2, rows: Array.from({ length: height }, () => '#'.repeat(width)),
        doors: [], markers: [], props: [], zones: [], lights: [], cams: [], rails: [], slides: [] };
      break;
    }
    case 'title': header.unshift(body.slice(6)); break;
    case 'note': header.push(body.slice(5)); break;
    case 'base': {
      const d = need();
      const old = parseDeck(readFileSync(resolve(repo, w[1]), 'utf8'));
      if (old.width !== d.width || old.height !== d.height) fail(`the base is ${old.width} x ${old.height}, the deck ${d.width} x ${d.height}`);
      for (const k of ['rows', 'doors', 'markers', 'props', 'zones', 'lights', 'cams', 'rails', 'slides']) d[k] = old[k];
      fromBase = w[1];
      break;
    }
    case 'room': case 'duct': {
      const r = rect(2);
      const duct = w[0] === 'duct';
      const rest = w.slice(6);
      const take = (p) => { const k = rest.findIndex((t) => t.startsWith(p)); return k >= 0 ? rest.splice(k, 1)[0].slice(p.length) : null; };
      const [h, s] = [take('h='), take('s=')];
      fill(duct ? 'v' : '.', r);
      put(deck.zones, 'name', { name: w[1], ...r, tags: ['room', `height=${duct ? 3 : h ?? 12}`, ...(s ? [`section=${s}`] : []), ...rest] });
      if (title) titles.push([w[1], title]);
      break;
    }
    case 'fill': if (w[1].length !== 1 || !Cells.includes(w[1])) fail(`'${w[1]}' is no cell of the legend (${Cells})`); fill(w[1], rect(2)); break;
    case 'door':
      if (!/^[A-Z]$/.test(w[1])) fail('a door has a letter A-Z');
      fill(w[1], rect(5));
      put(need().doors, 'letter', { letter: w[1], name: w[2], kind: w[3], state: w[4] });
      break;
    case 'marker': put(need().markers, 'name', { name: w[1], x: n(2), y: n(3), angle: w[4] !== undefined ? n(4) : 0, tags: w.slice(5) }); break;
    case 'prop': put(need().props, 'name', { name: w[1], type: w[2], x: n(3), y: n(4), angle: n(5), id: n(6) }); break;
    case 'zone': put(need().zones, 'name', { name: w[1], ...rect(2), tags: w.slice(6) }); break;
    case 'light': put(need().lights, 'name', { name: w[1], zone: w[2], state: w[3] }); break;
    case 'cam': put(need().cams, 'name', { name: w[1], x: n(2), y: n(3), z: n(4), yaw: n(5), pitch: n(6) }); break;
    case 'drop': {
      const list = { marker: 'markers', prop: 'props', zone: 'zones', light: 'lights', cam: 'cams', rail: 'rails', slide: 'slides', door: 'doors' }[w[1]] ?? fail(`drop ${w[1]}?`);
      const key = w[1] === 'door' ? 'letter' : 'name';
      const before = need()[list].length;
      deck[list] = deck[list].filter((o) => o[key] !== w[2]);
      if (deck[list].length === before) fail(`there is no ${w[1]} ${w[2]} to drop`);
      break;
    }
    default: fail(`unknown '${w[0]}'`);
  }
});
if (!deck) { console.error('build: the plan is empty'); process.exit(1); }

const tags = (t) => (t.length ? ' ' + t.join(' ') : '');
const out = [
  `// ${header[0] ?? `The story's deck ${deck.name}`}: one plane, 1 m a character, x east, y north.`,
  ...header.slice(1).map((l) => `// ${l}`),
  `// Built by tools/deck/build.mjs from ${planPath.replace(/\\/g, '/').replace(/^.*?tools\/deck\//, 'tools/deck/')}${fromBase ? ` on ${fromBase}` : ''}: a greybox, the rooms and ways of the chapter before its script.`,
  `// The first row of the grid is the north edge (y = ${deck.height - 1}), the last the south edge (y = 0). The format and its legend`,
  '// are described at the top of data/planets/prolog/prolog.deck (DeckParser.cs, tools/deck/deck.mjs).',
  ...(titles.length ? ['// Room titles:', ...titles.map(([name, t]) => `//   ${name.padEnd(6)}${t}`)] : []),
  '',
  `DECK ${deck.name} ${deck.width} ${deck.height} ${deck.scale}`,
  'GRID', ...deck.rows, 'ENDGRID',
  'DOORS', ...deck.doors.map((d) => `${d.letter} ${d.name} ${d.kind} ${d.state}`), 'ENDDOORS',
  'MARKERS', ...deck.markers.map((m) => `${m.name} ${m.x} ${m.y} ${m.angle}${tags(m.tags)}`), 'ENDMARKERS',
  'PROPS', ...deck.props.map((p) => `${p.name} ${p.type} ${p.x} ${p.y} ${p.angle} ${p.id}`), 'ENDPROPS',
  'ZONES', ...deck.zones.map((z) => `${z.name} ${z.x0} ${z.y0} ${z.x1} ${z.y1}${tags(z.tags)}`), 'ENDZONES',
  'LIGHTS', ...deck.lights.map((l) => `${l.name} ${l.zone} ${l.state}`), 'ENDLIGHTS',
  'CAMS', ...deck.cams.map((c) => `${c.name} ${c.x} ${c.y} ${c.z} ${c.yaw} ${c.pitch}`), 'ENDCAMS',
  'RAILS', ...deck.rails.map((r) => `${r.name} ${r.points.join(' ')}`), 'ENDRAILS',
  'SLIDES', ...deck.slides.map((s) => `${s.name} ${s.prop} ${s.x0} ${s.y0} ${s.x1} ${s.y1}${tags(s.tags)}`), 'ENDSLIDES', '',
];

const folder = join(repo, 'data', 'planets', deck.name);
mkdirSync(folder, { recursive: true });
writeFileSync(join(folder, `${deck.name}.deck`), out.join('\n'));

// The flat surface: tiles of 30 m without a mesh of the original's, as the prologue's.
const [tx, ty] = [deck.width / Tile, deck.height / Tile];
const psf = [`PLANET_SIZE ${tx} ${ty}`, `TILE_SIZE ${Tile}`, 'TILE_CELLS 3 3', 'TILE_BOUNDS -15 -15 15 15', 'BACKGROUND_FILE none', '',
  `// The deck ${deck.name}: flat, every tile at height 0 (${deck.width} x ${deck.height} m). Walls, ducts and doors come from ${deck.name}.deck.`, ''];
for (let y = 0; y < ty; y++) for (let x = 0; x < tx; x++) psf.push(`// Tile(${x},${y})`, 'ROTATION 0', 'HEIGHT 0', 'TILE lodlack.lod', '');
writeFileSync(join(folder, `${deck.name}.psf`), psf.join('\n'));

const env = join(folder, `${deck.name}.env`);
if (!existsSync(env)) {
  const dark = readFileSync(join(repo, 'data', 'planets', 'prolog', 'prolog.env'), 'utf8').split(/\r?\n/);
  const from = dark.findIndex((l) => l.startsWith('//---'));
  writeFileSync(env, [`// The deck ${deck.name}: the prologue's dark ship (data/planets/prolog/prolog.env) until the chapter has a light of its own.`, '', ...dark.slice(from)].join('\n'));
}
console.log(`wrote ${deck.name}.deck (${deck.width} x ${deck.height} m, ${deck.zones.filter((z) => z.tags.includes('room')).length} rooms, ${deck.doors.length} doors, ${deck.markers.length} markers), .psf${existsSync(env) ? '' : ', .env'}`);
