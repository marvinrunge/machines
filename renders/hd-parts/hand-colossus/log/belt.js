const r = JSON.parse(require("fs").readFileSync("C:/Projekte/machines/renders/hd-parts/probe-hand/AGGRESSOR_4_BALLISTA_LR_MULTI_LAUNCHER2_X2.json")).rig;
const p = r.nodes.find(n => n.name == "r_trx").parts[0], T = [];
for (let i = 0; i < p.indices.length; i += 3) T.push([0, 1, 2].map(k => { const j = p.indices[i + k]; return [...p.positions.slice(j * 3, j * 3 + 3), ...p.uvs.slice(j * 2, j * 2 + 2), ...p.normals.slice(j * 3, j * 3 + 3)].map(v => +v.toFixed(2)) }));
const g = T.filter(t => t.every(v => v[4] < .35)); console.log(T.length, g.length); g.slice(0, 40).forEach(t => console.log(JSON.stringify(t)));
let s = 0, w = 0; for (const t of T) for (let i = 0; i < 3; i++) { const a = t[i], b = t[(i + 1) % 3]; if (Math.abs(a[1] - b[1]) < .01 && Math.abs(a[4] - b[4]) > .05) { s += Math.hypot(a[0] - b[0], a[2] - b[2]); w += Math.abs(a[4] - b[4]) } } console.log("v per metre", w / s, p.texture, JSON.stringify(p.maps), Object.keys(p));
