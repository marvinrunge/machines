// Builds a map of the story on a planet of the original from its plan:
//
//   node tools/maps/build.mjs tools/maps/plans/<map>.plan
//
// writes data/maps/<map>.scn (the scenario the game reads), data/maps/<map>-<race>.spl for every race with a script, and
// docs/story/maps/<map>.png (the map from above, laid out as the game's own map: x to the right, y down). The plan is the source: change it and build again.
//
// A plan is lines of words; # starts a comment. Positions are x y in metres, the builder adds the ground's height and
// moves what would stand in rock, in water, on a slope or in something else to the nearest free ground (and says so).
//
//   planet <planet>                     the original's planet the map lies on (ground from classic/, obstacles from data/original)
//   title <words>                       its name in lists
//   players RED PC BLUE AI ...          RACES_DEFAULT: who plays whom
//   scenery <scenario>                  takes that original scenario's ARTEFACTS (the planet's trees, walls and so on) as they are
//   research <file.rsi> [low medium high]   RESEARCH_ITEMS: what is researched at the start (the original's files)
//   artefact <type> <x> <y> [angle]     one more of a kind of the scenery (a rock, a tree), as a thing in the way
//   hedge <type> <x0> <y0> <x1> <y1> <gap>   a row of them from one point to the other, gap metres apart
//   site <grade> <ore> <x> <y>          a mineral site
//   place <name> <x> <y> <range> [who]  a place of the story: REACHED_LOCATION <name> for the player's race (who: ANY when not given)
//   condition <line> / action <line>    a line of CONDITIONS / ACTIONS as the original writes them
//   race <RACE>                         begins a race; then, up to the next race:
//     camera <x> <y>                    where the view starts
//     bmu <n> / ore <n> / beacon <LEVEL_n_BEACON> / ally <RACE> / assembly <AGGRESSOR|ADMINISTRATOR> <x> <y>
//     build <TYPE> <level> <x> <y> <angle> [words]      a building (MINE: on its site, never moved)
//     unit <TYPE> <hw> <sw> <x> <y> [words]             a machine
//     units <n> <x> <y> <TYPE> <hw> <sw> [words]        n of them round a point
//     squad <k> | squad -               the machines after it start in squad k of the race's script (counted from 0)
//     script ... endscript              the race's AI script (.spl), written as the original's
import { readFileSync, writeFileSync, mkdirSync, existsSync } from 'node:fs';
import { basename, join } from 'node:path';
import { Repo, loadHeights, loadSpace, inside, distanceTo, parseScenario, drawGround, drawScenario, RaceColour } from './lib.mjs';

const planFile = process.argv[2];
if (!planFile) { console.error('usage: node tools/maps/build.mjs <plan>'); process.exit(1); }
const name = basename(planFile).replace(/\.plan$/, '');
const plan = { name, planet: '', title: name, players: [], scenery: null, research: [], artefacts: [], sites: [], places: [], conditions: [], actions: [], races: [], header: [] };

// ---- reading the plan ----------------------------------------------------------------------------
{
  let race = null, squad = null, script = null, top = true;
  for (const [index, raw] of readFileSync(planFile, 'utf8').split(/\r?\n/).entries()) {
    if (script) {
      if (raw.trim() === 'endscript') { script = null; continue; }
      script.push(raw.replace(/^\s{0,4}/, ''));
      continue;
    }
    if (top && raw.startsWith('#')) { plan.header.push(raw.slice(1).trim()); continue; }
    const line = raw.replace(/#.*$/, '').trim();
    if (!line) continue;
    top = false;
    const w = line.split(/\s+/), n = (i) => { const v = Number(w[i]); if (!Number.isFinite(v)) throw new Error(`${planFile}:${index + 1}: '${w[i]}' is no number`); return v; };
    const need = () => { if (!race) throw new Error(`${planFile}:${index + 1}: '${w[0]}' belongs to a race`); return race; };
    switch (w[0]) {
      case 'planet': plan.planet = w[1]; break;
      case 'title': plan.title = w.slice(1).join(' '); break;
      case 'players': for (let i = 1; i + 1 < w.length; i += 2) plan.players.push([w[i], w[i + 1]]); break;
      case 'scenery': plan.scenery = w[1]; break;
      case 'research': plan.research = w.slice(1); break;
      case 'artefact': plan.artefacts.push({ type: w[1], x: n(2), y: n(3), angle: w[4] ? n(4) : 0 }); break;
      case 'hedge': {
        const length = Math.hypot(n(4) - n(2), n(5) - n(3)), count = Math.max(1, Math.round(length / n(6)));
        for (let k = 0; k <= count; k++) plan.artefacts.push({ type: w[1], x: n(2) + (n(4) - n(2)) * k / count, y: n(3) + (n(5) - n(3)) * k / count, angle: (k * 90) % 360 });
        break;
      }
      case 'site': plan.sites.push({ grade: n(1), ore: n(2), x: n(3), y: n(4) }); break;
      case 'place': plan.places.push({ name: w[1], x: n(2), y: n(3), range: n(4), who: w.slice(5).join(' ') || 'ANY' }); break;
      case 'condition': plan.conditions.push(w.slice(1).join(' ')); break;
      case 'action': plan.actions.push(w.slice(1).join(' ')); break;
      case 'race': race = { race: w[1], camera: null, bmu: 0, ore: 0, beacon: null, allies: [], assembly: [], builds: [], units: [], script: null }; plan.races.push(race); squad = null; break;
      case 'camera': need().camera = [n(1), n(2)]; break;
      case 'bmu': need().bmu = n(1); break;
      case 'ore': need().ore = n(1); break;
      case 'beacon': need().beacon = w[1]; break;
      case 'ally': need().allies.push(w[1]); break;
      case 'assembly': need().assembly.push([w[1], n(2), n(3)]); break;
      case 'build': need().builds.push({ type: w[1], level: n(2), x: n(3), y: n(4), angle: n(5), words: w.slice(6), line: index + 1 }); break;
      case 'unit': need().units.push({ type: w[1], hw: n(2), sw: n(3), x: n(4), y: n(5), words: w.slice(6), squad, line: index + 1 }); break;
      case 'units': {
        // The first in the middle, the rest on rings round it, 9 m apart.
        const count = n(1);
        for (let k = 0, ring = 0, slot = 0; k < count; k++) {
          const per = ring * 6, a = per ? (slot / per) * 2 * Math.PI + ring * 0.5 : 0;
          need().units.push({ type: w[4], hw: n(5), sw: n(6), x: n(2) + Math.cos(a) * ring * 9, y: n(3) + Math.sin(a) * ring * 9, words: w.slice(7), squad, line: index + 1 });
          if (++slot >= Math.max(per, 1)) { ring++; slot = 0; }
        }
        break;
      }
      case 'squad': need(); squad = w[1] === '-' ? null : n(1); break;
      case 'script': script = need().script = []; break;
      default: throw new Error(`${planFile}:${index + 1}: unknown line '${w[0]}'`);
    }
  }
}
if (!plan.planet) throw new Error('the plan names no planet');

// ---- the ground ----------------------------------------------------------------------------------
const heights = loadHeights(plan.planet);
const space = loadSpace(plan.planet);
const Edge = 24;                       // kept clear at the planet's rim
const notes = [];

/** How far the point is from the nearest obstacle (0 inside one). */
function clearance(x, y, upTo) {
  let best = upTo;
  for (const o of space) {
    if (x < o.x0 - best || x > o.x1 + best || y < o.y0 - best || y > o.y1 + best) continue;
    best = Math.min(best, distanceTo(o, x, y));
    if (best === 0) break;
  }
  return best;
}

const footprints = new Map();
/** A building's extent on the ground about its origin, turned by its angle: x0, y0, x1, y1. */
function footprint(b) {
  const id = [b.type, b.level, ...b.words.filter((word) => !['REBUILD', 'NOT_BUILT', 'ACTIVATE'].includes(word))].join('_');
  if (!footprints.has(id)) {
    const file = join(Repo, 'classic', 'remake', 'models', 'red', `${id}.json`);
    if (!existsSync(file)) throw new Error(`${planFile}:${b.line}: no building ${id} (classic/models.txt lists them)`);
    const model = JSON.parse(readFileSync(file, 'utf8'));
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    for (const part of model.parts) for (let i = 0; i < part.positions.length; i += 3) {
      x0 = Math.min(x0, part.positions[i]); x1 = Math.max(x1, part.positions[i]); y0 = Math.min(y0, part.positions[i + 1]); y1 = Math.max(y1, part.positions[i + 1]);
    }
    footprints.set(id, [x0, y0, x1, y1]);
  }
  const [x0, y0, x1, y1] = footprints.get(id);
  const turns = ((Math.round(b.angle / 90) % 4) + 4) % 4;
  let corners = [[x0, y0], [x1, y1]];
  for (let t = 0; t < turns; t++) corners = corners.map(([x, y]) => [-y, x]);
  return [Math.min(corners[0][0], corners[1][0]), Math.min(corners[0][1], corners[1][1]), Math.max(corners[0][0], corners[1][0]), Math.max(corners[0][1], corners[1][1])];
}

const machineIds = new Set(readFileSync(join(Repo, 'classic', 'models.txt'), 'latin1').split(/\r?\n/).filter((l) => l.startsWith('MACHINE ')).map((l) => l.split(/\s+/).slice(1).join(' ')));
const boxes = [];      // buildings set down: x0, y0, x1, y1
const stood = [];      // machines set down: x, y

function buildingFits(b, x, y) {
  const [fx0, fy0, fx1, fy1] = footprint(b);
  const [x0, y0, x1, y1] = [x + fx0 - 2, y + fy0 - 2, x + fx1 + 2, y + fy1 + 2];
  if (x0 < Edge || y0 < Edge || x1 > heights.width - Edge || y1 > heights.depth - Edge) return false;
  if (boxes.some((t) => x0 < t[2] + 5 && t[0] - 5 < x1 && y0 < t[3] + 5 && t[1] - 5 < y1)) return false;
  if (stood.some(([mx, my]) => mx > x0 - 3 && mx < x1 + 3 && my > y0 - 3 && my < y1 + 3)) return false;
  const base = heights.at(x, y);
  for (let sy = y0; sy <= y1 + 0.01; sy += Math.max(2, (y1 - y0) / 6)) for (let sx = x0; sx <= x1 + 0.01; sx += Math.max(2, (x1 - x0) / 6)) {
    if (Math.abs(heights.at(sx, sy) - base) > 1.5) return false;
    if (clearance(sx, sy, 3) < 3) return false;
  }
  return true;
}

function machineFits(x, y) {
  if (x < Edge || y < Edge || x > heights.width - Edge || y > heights.depth - Edge) return false;
  if (clearance(x, y, 6) < 6) return false;
  if (Math.abs(heights.at(x + 3, y) - heights.at(x - 3, y)) > 2.5 || Math.abs(heights.at(x, y + 3) - heights.at(x, y - 3)) > 2.5) return false;
  if (boxes.some((t) => x > t[0] - 4 && x < t[2] + 4 && y > t[1] - 4 && y < t[3] + 4)) return false;
  return !stood.some(([mx, my]) => Math.hypot(mx - x, my - y) < 7);
}

/** The nearest point round (x, y) that fits, searched outward in rings 2 m apart up to 80 m. */
function settle(what, x, y, fits) {
  if (fits(x, y)) return [x, y];
  for (let r = 2; r <= 80; r += 2)
    for (let k = 0, steps = Math.ceil((2 * Math.PI * r) / 2); k < steps; k++) {
      const a = (k / steps) * 2 * Math.PI, px = x + Math.cos(a) * r, py = y + Math.sin(a) * r;
      if (fits(px, py)) { if (r >= 12) notes.push(`${what} moved ${r} m to ${px.toFixed(0)} ${py.toFixed(0)}`); return [px, py]; }
    }
  throw new Error(`${what} at ${x} ${y}: no free level ground within 80 m`);
}

const f = (v, digits = 2) => v.toFixed(digits);
const z = (x, y) => f(heights.at(x, y), 3);

// The scenery's block, read before anything is set down: the plan's own artefacts stand in the way of what comes after.
let scenery = [];
if (plan.scenery) {
  const lines = readFileSync(join(Repo, 'data', 'original', `${plan.scenery}.scn`), 'latin1').split(/\r?\n/);
  const from = lines.findIndex((l) => l.trim() === 'ARTEFACTS'), to = lines.findIndex((l) => l.trim() === 'ENDARTEFACTS');
  if (from < 0 || to < from) throw new Error(`${plan.scenery}.scn has no ARTEFACTS to take`);
  scenery = lines.slice(from, to + 1).map((l) => l.trimEnd());
}
for (const a of plan.artefacts) {
  const at = scenery.findIndex((l) => l.split(/\s+/)[1] === a.type && /^(ACTIVE|DUMB)\s/.test(l));
  if (at < 0) throw new Error(`artefact ${a.type}: the scenery of ${plan.scenery ?? 'no scenario'} has no such kind`);
  scenery.splice(at + 1, 0, `AT ${f(a.x)} ${f(a.y)} ${z(a.x, a.y)} ${a.angle}`);
  const words = scenery[at].split(/\s+/), b = words.indexOf('BOUNDARY');
  a.reach = b < 0 ? 2 : Math.max(...words.slice(b + 1).map(Number).filter(Number.isFinite).map(Math.abs));
  boxes.push([a.x - a.reach, a.y - a.reach, a.x + a.reach, a.y + a.reach]);
}
for (const s of plan.sites) if (clearance(s.x, s.y, 4) < 4) throw new Error(`site at ${s.x} ${s.y} lies in an obstacle`);
// Mines first (they stand on their sites), then every race's buildings, then the machines round them.
for (const race of plan.races) for (const b of race.builds.filter((b) => b.type === 'MINE')) {
  if (!plan.sites.some((s) => Math.hypot(s.x - b.x, s.y - b.y) < 1)) throw new Error(`${planFile}:${b.line}: a mine stands on a site, and none is at ${b.x} ${b.y}`);
  const [fx0, fy0, fx1, fy1] = footprint(b);
  boxes.push([b.x + fx0, b.y + fy0, b.x + fx1, b.y + fy1]);
}
for (const race of plan.races) for (const b of race.builds.filter((b) => b.type !== 'MINE')) {
  [b.x, b.y] = settle(`${race.race} ${b.type} ${b.level} (line ${b.line})`, b.x, b.y, (x, y) => buildingFits(b, x, y));
  const [fx0, fy0, fx1, fy1] = footprint(b);
  boxes.push([b.x + fx0, b.y + fy0, b.x + fx1, b.y + fy1]);
}
for (const race of plan.races) for (const u of race.units) {
  const id = [u.type, u.hw, ...u.words].join(' ');
  if (!machineIds.has(id)) throw new Error(`${planFile}:${u.line}: no machine '${id}' (classic/models.txt lists them)`);
  [u.x, u.y] = settle(`${race.race} ${id} (line ${u.line})`, u.x, u.y, machineFits);
  stood.push([u.x, u.y]);
}
for (const p of plan.places) if (clearance(p.x, p.y, 2) < 2) throw new Error(`place ${p.name} at ${p.x} ${p.y} lies in an obstacle`);

// ---- writing the scenario --------------------------------------------------------------------------
const player = plan.players.find(([, who]) => who === 'PC')?.[0] ?? plan.players[0]?.[0] ?? 'RED';
const out = [`// ${plan.title} (planet ${plan.planet}): built from tools/maps/plans/${name}.plan by tools/maps/build.mjs. Change the plan, not this file.`];
for (const line of plan.header) out.push(`// ${line}`.trimEnd());
out.push('RACES_DEFAULT', ...plan.players.map(([race, who]) => `\t${race} ${who}`), 'ENDRACES_DEFAULT', '');
out.push('MINERAL SITES', ...plan.sites.map((s) => `SITE ${s.grade} ${s.ore} ${f(s.x, 0)} ${f(s.y, 0)} ${z(s.x, s.y)}`), 'ENDSITES', '');
if (scenery.length) out.push(...scenery, '');
out.push('CONDITIONS');
for (const p of plan.places) out.push(`\tREACHED_LOCATION ${p.name} RACE ${player} 1 AT ${f(p.x, 0)} ${f(p.y, 0)} RANGE ${f(p.range, 0)} ${p.who}`);
out.push(...plan.conditions.map((c) => `\t${c}`), 'ENDCONDITIONS', 'ACTIONS', ...plan.actions.map((a) => `\t${a}`), 'ENDACTIONS', '');
mkdirSync(join(Repo, 'data', 'maps'), { recursive: true });
for (const race of plan.races) {
  const script = race.script ? `${name}-${race.race.toLowerCase()}.spl` : null;
  out.push(`RACE ${race.race} ${script ? `data/${script}` : 'none'}`);
  const cam = race.camera ?? [race.builds[0]?.x ?? race.units[0]?.x ?? 100, race.builds[0]?.y ?? race.units[0]?.y ?? 100];
  out.push(`CAMERA_POS ${f(cam[0], 0)} ${f(cam[1] + 60, 0)} 80 -90 41 0 ZENITH`);
  out.push('CONSTRUCTIONS', ...race.builds.map((b) => [b.type, b.level, f(b.x), f(b.y), z(b.x, b.y), b.angle, ...b.words].join(' ')));
  out.push('MACHINES', ...race.units.map((u) => [u.type, u.hw, u.sw, f(u.x), f(u.y), z(u.x, u.y), ...u.words, ...(u.squad === null ? [] : ['SQUAD', u.squad])].join(' ')));
  out.push(`NBMU ${race.bmu}`, `NORE ${race.ore}`);
  if (race.beacon) out.push(`VIRTUAL_BEACON ${race.beacon}`);
  out.push(...race.allies.map((a) => `ALLY ${a}`), ...race.assembly.map(([kind, x, y]) => `ASSEMBLY ${kind} ${f(x, 0)} ${f(y, 0)}`), 'ENDRACE', '');
  if (script) writeFileSync(join(Repo, 'data', 'maps', script), [`// ${plan.title}: the ${race.race.toLowerCase()} side's AI script, built from tools/maps/plans/${name}.plan.`, ...race.script].join('\r\n') + '\r\n');
}
if (plan.research.length) out.push(`RESEARCH_ITEMS ${plan.research.map((r) => `data/${r}`).join(' ')}`, 'ENDRESEARCH_ITEMS', '');
const text = out.join('\r\n');
writeFileSync(join(Repo, 'data', 'maps', `${name}.scn`), text);

// ---- the picture -----------------------------------------------------------------------------------
const scale = heights.width > 2000 ? 0.5 : heights.width > 1200 ? 0.6 : 0.9;
const pic = drawGround(heights, space, scale);
const scn = parseScenario(text);
drawScenario(pic, { ...scn, places: [] });
for (const a of plan.artefacts) pic.box(a.x, a.y, a.reach, a.reach, [150, 110, 60]);
for (const race of plan.races) for (const [, x, y] of race.assembly) pic.ring(x, y, 8, RaceColour[race.race] ?? [255, 255, 255]);
for (const p of plan.places) { pic.ring(p.x, p.y, p.range, [255, 255, 255]); pic.ring(p.x, p.y, p.range - 1, [0, 0, 0]); pic.label(p.x - p.range, p.y - p.range - 16, p.name, [255, 255, 255], 2); }
pic.text(6, pic.h - 16, `${plan.title} - ${plan.planet} ${heights.width} x ${heights.depth} m`, [255, 255, 255], 2);
mkdirSync(join(Repo, 'docs', 'story', 'maps'), { recursive: true });
writeFileSync(join(Repo, 'docs', 'story', 'maps', `${name}.png`), pic.png());

for (const note of notes) console.log(`  ${note}`);
console.log(`${name}: ${plan.sites.length} sites, ${plan.places.length} places, ` + plan.races.map((r) => `${r.race} ${r.builds.length} buildings ${r.units.length} machines`).join(', '));
