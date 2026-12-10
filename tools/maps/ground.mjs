// A planet's ground from above, to plan a map on it: node tools/maps/ground.mjs <planet> <out.png> [scenario] [metres a pixel]
//
// Laid out as the game's own map (x to the right, y down). Rock dark, water blue, a grid line every 200 m with its metres. With a scenario (the remake's own in data/maps or the
// original's in data/original) its mineral sites (cyan), pods (ringed), buildings and machines stand on it in their
// races' colours: where the original put bases is where the ground holds one.
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';
import { Repo, loadHeights, loadSpace, parseScenario, drawGround, drawScenario } from './lib.mjs';

const [planet, out, scenario, step = '2'] = process.argv.slice(2);
if (!planet || !out) { console.error('usage: node tools/maps/ground.mjs <planet> <out.png> [scenario] [metres a pixel]'); process.exit(1); }
const heights = loadHeights(planet);
const pic = drawGround(heights, loadSpace(planet), 1 / Number(step));
if (scenario && scenario !== '-') {
  const own = join(Repo, 'data', 'maps', `${scenario}.scn`);
  drawScenario(pic, parseScenario(readFileSync(existsSync(own) ? own : join(Repo, 'data', 'original', `${scenario}.scn`), 'latin1')));
}
writeFileSync(out, pic.png());
console.log(`${planet}: ${heights.width} x ${heights.depth} m, heights ${heights.low.toFixed(1)} to ${heights.high.toFixed(1)} m -> ${out}`);
