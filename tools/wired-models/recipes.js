// Wired's own machines, one recipe each: the line of classic/wired/models.txt it adds (MACHINE <type> <level>
// [<subtype>] [<weapons>]; the id is its words joined by "_"), and how it is made from the original's models of one
// colour with the helpers of build.js. Coordinates are model space at rest (x forward, y left, z up, metres) unless a
// helper is given a node's own space. None of these machines is in the original; the references are the concept
// pictures in renders/concepts/endgame.
"use strict";

module.exports = h => {
    const { load, original, scale, stretch, spread, scaleShapes, middle, nodes, world, ground, inModel, solid, faces, box, shell, ring,
        ball, spire, beam, mount, arm, texture, toNode, boxOf, surfaceZ, cloneLeg, move, points, boxUnder, tilt, mul, turnZ } = h;
    const ALL = [0, 0, 1, 1];
    const LEGS = ["l1t", "l2t", "r1t", "r2t", "l1s", "l2s", "r1s", "r2s"];
    const SHINS = ["l1s", "l2s", "r1s", "r2s"], THIGHS = ["l1t", "l2t", "r1t", "r2t"];
    const REAPER = "AGGRESSOR_3_ASSASSIN_LR_PLASMA_RIFLE_X2";

    const sub = (a, b) => a.map((v, i) => v - b[i]);
    const add = (a, b, f = 1) => a.map((v, i) => v + b[i] * f);
    const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
    const unit = v => { const l = Math.hypot(...v) || 1; return v.map(x => x / l); };

    /**
     * An empty top mount ("gun") on `parent`'s roof, `dx` from the middle of its length: where a Wired hero's top weapon
     * stands. The weapon brings its own foot.
     */
    const roofMount = (m, parent, dx = 0) => {
        const [lo, hi] = boxOf(m, parent);
        const x = (lo[0] + hi[0]) / 2 + dx;
        mount(m, parent, "gun", [x, 0, surfaceZ(m, x, 0, [parent])]);
    };

    /**
     * Mount `name`'s origin moved to the model-space point `at`, what hangs from it staying where it is: a hero's weapon
     * goes where the mount is, a machine's own weapon is not moved by it.
     */
    const shiftMount = (m, name, at) => {
        const [[n, index]] = nodes(m, name);
        const below = m.rig.nodes.map((c, i) => [c, i]).filter(([c, i]) => c.parent === index && i !== index).map(([c, i]) => [c, world(m, i).slice(9)]);
        n.transform = [...n.transform.slice(0, 9), ...toNode(m, m.rig.nodes[n.parent].name, at)];
        for (const [c, was] of below)
            c.transform = [...c.transform.slice(0, 9), ...toNode(m, name, was)];
    };

    /** A flat plate through the four points `q` (going round), `th` thick, on node `name` (model space with inModel). */
    const plate = (m, name, q, th, tex) => {
        const n = unit(cross(sub(q[1], q[0]), sub(q[3], q[0])));
        solid(m, name, [...q.map(p => add(p, n, -th / 2)), ...q.map(p => add(p, n, th / 2))], tex, ALL);
    };

    /**
     * A plate bent along `profile` ([y, z] points, model space) from x0 to x1, `th` thick, standing off `centre`
     * ([y, z]) outwards: a shoulder pad or a cowl. Hung on node `name`.
     */
    const cowl = (m, name, profile, centre, x0, x1, th, tex) => inModel(m, name, () => {
        const out = profile.map(p => { const d = unit([p[0] - centre[0], p[1] - centre[1]]); return [p[0] + d[0] * th, p[1] + d[1] * th]; });
        for (let i = 0; i + 1 < profile.length; i++) {
            const c = (q, x) => [x, q[0], q[1]];
            solid(m, name, [c(profile[i], x0), c(profile[i + 1], x0), c(profile[i + 1], x1), c(profile[i], x1),
                c(out[i], x0), c(out[i + 1], x0), c(out[i + 1], x1), c(out[i], x1)], tex,
                [i / (profile.length - 1), 0, (i + 1) / (profile.length - 1), 1]);
        }
    });

    /**
     * The virus weapon (VIRUS, the Demon Warlord's), which the original names in its data and never drew but for its
     * first-person icon (gui/fstpersn/weapon/virus.bmp, 48 pixels long, seen from the side). Built from that icon on node
     * `name`, the barrel along x: a brown housing with a tan pointed rear end, a gauge on its neck, a hollow black
     * head between four yellow clamps. The data sets its size: its LAUNCH_OFFSET puts the muzzle, the clamps' points,
     * 2.71 m before the mount, so a pixel is 7.5 cm. It wears mach_b.bmp in plain tints, as the
     * original's own weapons do. The head is a node of its own ("recoil"), as the pulse cannon's barrel is.
     */
    const virus = (m, name) => {
        const X = px => 2.71 - (58 - px) * 0.075, Z = py => (25 - py) * 0.075;
        const tint = (r, g, b, glow = [0, 0, 0]) => ({ texture: "models/texture4/mach_b.bmp", diffuse: [r, g, b, 1], ambient: [r, g, b], emissive: glow });
        const BROWN = tint(0.66, 0.31, 0.02), TAN = tint(0.68, 0.48, 0.34), DARK = tint(0.1, 0.09, 0.08), STEEL = tint(0.5, 0.5, 0.5);
        const BLACK = tint(0.17, 0.16, 0.16), YELLOW = tint(0.9, 0.8, 0, [0.3, 0.27, 0]);
        // patches of mach_b.bmp: a plate with a seam, ribs, the gauge with its yellow light, a panel, a deck, and bare white:
        // only the middle of a white disc, since the thin rounded edges of the overhauled look sample a little past their patch
        const PLATE = [0.102, 0.895, 0.158, 0.955], SEAM = [0.01, 0.88, 0.165, 0.995], RIBS = [0.26, 0.3, 0.33, 0.43];
        const GAUGE = [0.878, 0.755, 0.936, 0.995], PANEL = [0.75, 0.378, 0.875, 0.5], WHITE = [0.153, 0.528, 0.157, 0.532], DECK = [0.6, 0.83, 0.75, 0.97];
        const last = (on, look) => Object.assign(nodes(m, on)[0][0].parts.at(-1), look);
        const block = (on, look, corners, uv) => { solid(m, on, corners, "mach_b.bmp", uv); last(on, look); };
        // the texture laid on from the side (or from above, for a face that looks up or down) over [x0, x1] and +-r
        const skin = (on, look, quads, centre, [x0, x1, r], uv) => {
            faces(m, on, quads.map(q => {
                const n = cross(sub(q[2], q[0]), sub(q[3], q[1])), up = Math.abs(n[2]) > Math.abs(n[1]) ? 1 : 2;
                return [q, q.map(p => [uv[0] + (p[0] - x0) / (x1 - x0) * (uv[2] - uv[0]), uv[1] + (r - p[up]) / (2 * r) * (uv[3] - uv[1])])];
            }), "mach_b.bmp", centre);
            last(on, look);
        };
        // a ring of eight corners at x, half as wide as hy and as high as hz, its corners cut by c
        const eight = (x, hy, hz, c) => [[-hy, -hz + c], [-hy + c, -hz], [hy - c, -hz], [hy, -hz + c], [hy, hz - c], [hy - c, hz], [-hy + c, hz], [-hy, hz - c]]
            .map(([y, z]) => [x, y, z]);
        const sleeve = (on, look, a, b, uv) => {
            const x0 = a[0][0], x1 = b[0][0], r = Math.max(...[...a, ...b].flatMap(p => [Math.abs(p[1]), Math.abs(p[2])]));
            skin(on, look, a.map((p, i) => [p, a[(i + 1) % 8], b[(i + 1) % 8], b[i]]), [(x0 + x1) / 2, 0, 0], [x0, x1, r], uv);
        };
        const cap = (on, look, ring, inside) => {
            const uv = p => [PLATE[0] + (p[1] + 0.6) / 1.2 * (PLATE[2] - PLATE[0]), PLATE[1] + (0.6 - p[2]) / 1.2 * (PLATE[3] - PLATE[1])];
            faces(m, on, [[0, 1, 2, 3], [0, 3, 4, 7], [4, 5, 6, 7]].map(f => [f.map(i => ring[i]), f.map(i => uv(ring[i]))]), "mach_b.bmp", [inside, 0, 0]);
            last(on, look);
        };

        // the housing: its pointed rear end, the body narrowing forwards, the neck
        const rear = eight(X(17.5), 0.5, 0.6, 0.2), waist = eight(X(24.5), 0.46, 0.53, 0.18), front = eight(X(31), 0.34, 0.35, 0.12), end = eight(X(37.2), 0.3, 0.3, 0.1);
        sleeve(name, TAN, eight(X(11), 0, 0, 0), rear, PLATE);
        sleeve(name, BROWN, rear, waist, SEAM);
        sleeve(name, BROWN, waist, front, PLATE);
        sleeve(name, BROWN, front, end, PLATE);
        cap(name, DARK, end, 0);
        // where a flank of the housing stands at x
        const flank = x => { const rings = [rear, waist, front, end], k = Math.max(0, rings.findIndex((r, i) => i && x <= r[0][0] + 1e-6) - 1);
            const [a, b] = [rings[k], rings[k + 1]]; return a[3][1] + (b[3][1] - a[3][1]) * (x - a[0][0]) / (b[0][0] - a[0][0]); };
        // a plate on both flanks from pixel x0 to x1 and row z0 to z1 of the icon, standing out by `out`
        const pad = (look, x0, x1, z0, z1, out, uv) => {
            for (const s of [-1, 1]) {
                const c = (x, z, o) => [X(x), s * (flank(X(x)) + o), Z(z)];
                block(name, look, [c(x0, z1, -0.03), c(x1, z1, -0.03), c(x1, z0, -0.03), c(x0, z0, -0.03), c(x0, z1, out), c(x1, z1, out), c(x1, z0, out), c(x0, z0, out)], uv);
            }
        };
        pad(TAN, 18.6, 23.6, 22, 24.4, 0.035, RIBS);
        pad(BROWN, 17.6, 24.4, 25.4, 27, 0.04, PLATE);
        pad(DARK, 17.6, 24.4, 27, 27.9, 0.012, WHITE);
        pad(TAN, 17.6, 24.4, 27.9, 28.9, 0.04, PLATE);
        pad(DARK, 25.6, 27, 26.8, 28.2, 0.02, WHITE);
        pad(STEEL, 31.6, 35.2, 21.6, 28.4, 0.045, GAUGE);
        pad(YELLOW, 35.5, 36.3, 22.6, 27.4, 0.045, WHITE);

        // the head, on its own node, after the original's own shock weapon (the Grunts' ELECTRIC_CHARGE), as the user reads
        // the icon: "a hole inside, and these clamps on the outer sides". That weapon's claws are dark up to their widest
        // point and bright before it, and bend back in to points round an empty middle; seen from the side they make the
        // diamond of this icon. So: a hollow cup with something glowing in it, a black claw edged in yellow left and right,
        // a yellow prong above and below.
        const index = nodes(m, name)[0][1], head = "recoil";
        m.rig.nodes.push({ name: head, parent: index, transform: [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0], parts: [], sprites: [], spinners: [] });
        const back = X(36.4), mouth = X(42.6), wide = X(46.6), tip = X(58), high = 0.56;
        const SHELL = tint(0.27, 0.19, 0.15), HOLLOW = tint(0.2, 0.19, 0.19), CORE = tint(0.9, 0.75, 0.1, [0.75, 0.6, 0.05]);
        const flat = q => [q, [[0, 0], [1, 0], [1, 1], [0, 1]].map(([u, v]) => [WHITE[0] + u * (WHITE[2] - WHITE[0]), WHITE[1] + v * (WHITE[3] - WHITE[1])])];
        const centre = all => [0, 1, 2].map(i => all.reduce((sum, p) => sum + p[i], 0) / all.length);
        // the sides `which` of the sleeve between two rings, facing the axis (`inwards`) or away from it, as one part
        const wall = (look, a, b, which, inwards, uv) => {
            const parts = nodes(m, head)[0][0].parts, first = parts.length;
            const [x0, x1] = [a[0][0], b[0][0]], r = Math.max(...[...a, ...b].flatMap(p => [Math.abs(p[1]), Math.abs(p[2])]));
            for (const i of which) {
                const q = [a[i], a[(i + 1) % 8], b[(i + 1) % 8], b[i]], mid = centre(q), across = Math.abs(mid[1]) > Math.abs(mid[2]) ? 2 : 1;
                const skinned = [q, q.map(p => [uv[0] + (x1 === x0 ? 0.5 : (p[0] - x0) / (x1 - x0)) * (uv[2] - uv[0]), uv[1] + (r - p[across]) / (2 * r) * (uv[3] - uv[1])])];
                faces(m, head, [skinned], "mach_b.bmp", inwards ? [mid[0], mid[1] * 3, mid[2] * 3] : [mid[0], 0, 0]);
            }
            const [whole, ...more] = parts.splice(first);
            for (const part of more) {
                const n = whole.positions.length / 3;
                whole.indices.push(...part.indices.map(i => i + n));
                for (const k of ["positions", "normals", "uvs"])
                    whole[k].push(...part[k]);
            }
            parts.push(Object.assign(whole, look));
        };
        const ALL8 = [0, 1, 2, 3, 4, 5, 6, 7];
        const foot = eight(back, 0.14, 0.14, 0.04), rim = eight(mouth, 0.31, 0.38, 0.12);
        wall(SHELL, foot, rim, ALL8, false, PLATE);
        // the cup's lip, then its inside: a step down to the throat, where something glows
        const lip = eight(mouth - 0.01, 0.25, 0.32, 0.1), step = eight(X(40.4), 0.19, 0.24, 0.07), ledge = eight(X(40.2), 0.14, 0.18, 0.05), throat = eight(X(38), 0.09, 0.12, 0.03);
        const front8 = (look, a, b) => {
            faces(m, head, a.map((p, i) => flat([p, a[(i + 1) % 8], b[(i + 1) % 8], b[i]])), "mach_b.bmp", [a[0][0] - 5, 0, 0]);
            last(head, look);
        };
        front8(STEEL, rim, lip);
        wall(HOLLOW, step, lip, ALL8, true, RIBS);
        front8(STEEL, step, ledge);
        wall(HOLLOW, throat, ledge, ALL8, true, RIBS);
        faces(m, head, [[0, 1, 2, 3], [0, 3, 4, 7], [4, 5, 6, 7]].map(f => flat(f.map(i => throat[i]))), "mach_b.bmp", [throat[0][0] - 5, 0, 0]);
        last(head, CORE);
        // a bar through four-cornered sections, closed at both ends unless it comes round to its start: parts that meet
        // share no hidden faces, which the overhauled look's rounding (tools/blender/upgrade_classic.py) would weld into
        // slivers
        const sections = (look, list) => {
            const round = list[0] === list.at(-1);
            for (let k = 0; k + 1 < list.length; k++) {
                const [a, b] = [list[k], list[k + 1]], quads = a.map((p, i) => flat([p, a[(i + 1) % 4], b[(i + 1) % 4], b[i]]));
                if (k === 0 && !round)
                    quads.push(flat(a));
                if (k + 2 === list.length && !round)
                    quads.push(flat(b));
                faces(m, head, quads, "mach_b.bmp", centre([...a, ...b]));
                last(head, look);
            }
        };
        for (const s of [-1, 1]) {
            // a claw at the side: out from the neck to its widest, then in again to its point; a plate in a yellow frame
            const y = x => s * (x < wide ? 0.13 + 0.35 * (x - back) / (wide - back) : 0.48 - 0.24 * (x - wide) / (tip - wide));
            const post = ([x, z], [X1, Z1]) => [[x, y(x) - 0.06, z], [x, y(x) + 0.06, z], [X1, y(X1) + 0.06, Z1], [X1, y(X1) - 0.06, Z1]];
            const start = post([back + 0.2, 0], [back, 0]), in0 = high - 0.11;
            sections(YELLOW, [start, post([wide, in0], [wide, high]), post([tip - 0.2, 0], [tip, 0]), post([wide, -in0], [wide, -high]), start]);
            for (const o of [-0.035, 0.035]) {
                const p = (x, z) => [x, y(x) + o * s, z], z1 = in0 + 0.02, top = p(wide, z1), low = p(wide, -z1), from = p(back + 0.17, 0), to = p(tip - 0.17, 0);
                const away = [wide, y(wide) - Math.sign(o) * s * 9, 0];
                skin(head, o > 0 ? SHELL : HOLLOW, [[from, top, low, low]], away, [back, wide, high], PANEL);
                skin(head, o > 0 ? BLACK : HOLLOW, [[top, to, low, low]], away, [wide, tip, high], DECK);
            }
            // a prong: out from the neck, then forwards and in again to a point
            const cut = (w, [x0, z0], [x1, z1]) => [[x0, -w, s * z0], [x0, w, s * z0], [x1, w, s * z1], [x1, -w, s * z1]];
            sections(YELLOW, [cut(0.1, [X(37.4), 0.1], [X(37), 0.17]), cut(0.16, [X(42.8), 0.38], [X(42), 0.46]), cut(0.2, [X(47), 0.6], [X(45.8), 0.84]),
                cut(0.16, [X(49), 0.62], [X(49), 0.82]), cut(0.04, [X(57), 0.6], [X(57), 0.66])]);
        }
        // the shaft that carries the head out of the neck
        block(head, DARK, [[1.0, -0.12, -0.12], [back + 0.1, -0.12, -0.12], [back + 0.1, 0.12, -0.12], [1.0, 0.12, -0.12],
            [1.0, -0.12, 0.12], [back + 0.1, -0.12, 0.12], [back + 0.1, 0.12, 0.12], [1.0, 0.12, 0.12]], RIBS);
        return m.rig.nodes.length - 1;
    };

    /**
     * Node `name`'s own shapes widened towards their foot about the node's middle, by `k` ([x, y]) at the bottom and
     * not at all at the top: mass low down. The normals stay (the faces lean only a little).
     */
    const taper = (m, name, k) => {
        for (const [n] of nodes(m, name)) {
            const c = middle(n), zs = n.parts.flatMap(p => p.positions.filter((_, i) => i % 3 === 2));
            const lo = Math.min(...zs), hi = Math.max(...zs);
            for (const p of n.parts)
                for (let i = 0; i < p.positions.length; i += 3) {
                    const f = (hi - p.positions[i + 2]) / (hi - lo);
                    p.positions[i] = c[0] + (p.positions[i] - c[0]) * (1 + k[0] * f);
                    p.positions[i + 1] = c[1] + (p.positions[i + 1] - c[1]) * (1 + k[1] * f);
                }
        }
    };

    /**
     * Mount `gun` moved out sideways (s = 1 to the left, -1 to the right) until all that hangs on it clears the
     * nodes `hull` by `gap` beside and below it.
     */
    const clearOut = (m, gun, s, hull, gap = 0.05) => {
        const [lo, hi] = boxUnder(m, nodes(m, gun)[0][1]);
        const inner = s > 0 ? lo[1] : -hi[1];
        const near = hull.flatMap(n => points(m, n)).filter(p => p[0] > lo[0] && p[0] < hi[0] && p[2] > lo[2] - 0.6 && p[2] < hi[2]);
        if (near.length === 0)
            return;
        const clear = Math.max(...near.map(p => s * p[1])) + gap - inner;
        if (clear > 0)
            move(m, gun, [0, s * clear, 0]);
    };

    /** A shield on the outside of a shin's knee, rising to a point above it (in model space, hung on the shin). */
    const kneeShield = (m, shin, tex, rise = 0.6) => {
        const all = points(m, shin), top = Math.max(...all.map(p => p[2]));
        const k = world(m, nodes(m, shin)[0][1]).slice(9);
        const o = unit([k[0] - 0.05, k[1], 0]), t = [-o[1], o[0], 0];
        const near = all.filter(p => p[2] > top - 0.9);
        const along = (p, d) => (p[0] - k[0]) * d[0] + (p[1] - k[1]) * d[1];
        const out = Math.max(...near.map(p => along(p, o))), half = Math.max(...near.map(p => Math.abs(along(p, t))));
        const at = (r, s, z) => [k[0] + o[0] * r + t[0] * s, k[1] + o[1] * r + t[1] * s, z];
        // set high on the shin, its top leaning back towards the body
        const z0 = top - 0.3, z1 = top + rise, r0 = out + 0.02, r1 = out - 0.14, th = 0.14, tip = 0.25;
        inModel(m, shin, () => solid(m, shin, [at(r0, -half, z0), at(r0, half, z0), at(r1, tip, z1), at(r1, -tip, z1),
            at(r0 + th, -half, z0), at(r0 + th, half, z0), at(r1 + th, tip, z1), at(r1 + th, -tip, z1)], tex, ALL));
    };

    /**
     * The Thresher's shape before its size: Reaper 3's four legs a fifth longer and `thick` times as thick, a wider
     * body, knee shields (unless `armour` makes the legs anew, which then grow their own).
     */
    const thresher = (colour, armour, thick = 1.6, shields = !armour) => {
        const m = load(colour, REAPER);
        // each leg's piece starts at its joint (x = 0) and runs along -x
        for (const [n] of nodes(m, LEGS)) {
            const c = middle(n);
            scaleShapes(n, [1.2, thick, thick], [0, c[1], c[2]]);
        }
        spread(m, SHINS, [1.2, 1, 1]);
        ground(m, "hip", 0.04);
        stretch(m, "body", [1.1, 1.2, 1.2], [0, 0, 0]);
        spread(m, ["l_gun", "r_gun"], [1, 1.2, 1]);
        spread(m, "fplat", [1.1, 1, 1]);
        stretch(m, "hip", [1.2, 1.2, 1]);
        if (armour)
            armour(m);
        const knee = texture("knee_b.bmp");
        for (const shin of shields ? SHINS : [])
            kneeShield(m, shin, knee);
        return m;
    };

    /**
     * Node `name`'s own piece taken off it to be made again: its triangles, each three [corner, uv] in node space
     * (a corner shared by several triangles is one array, so corners compare with ===), its corners, and the part's
     * material. A loose triangle that shares no corner with the rest is left out: each of the Reaper's leg pieces has
     * a thin fin, which the thick leg swallows.
     */
    const takePiece = (m, name) => {
        const [[n]] = nodes(m, name);
        const parts = n.parts.filter(p => p.texture);
        n.parts = n.parts.filter(p => !p.texture);
        const same = new Map(), key = c => c.map(v => v.toFixed(3)).join();
        const tris = parts.flatMap(p => [...Array(p.indices.length / 3).keys()].map(t => [0, 1, 2].map(j => {
            const k = p.indices[t * 3 + j], c = p.positions.slice(k * 3, k * 3 + 3);
            if (!same.has(key(c)))
                same.set(key(c), c);
            return [same.get(key(c)), p.uvs.slice(k * 2, k * 2 + 2)];
        })));
        const uses = c => tris.filter(t => t.some(([d]) => d === c)).length;
        const piece = tris.filter(t => t.some(([c]) => uses(c) > 1));
        const { texture: tex, diffuse, ambient, emissive } = parts[0];
        return { tris: piece, corners: [...new Set(piece.flat().map(([c]) => c))], material: { texture: tex, diffuse, ambient, emissive } };
    };

    /** Faces (as `faces` takes them) given to node `name` as one part in `material`, a taken piece's. */
    const givePiece = (m, name, list, material) => {
        faces(m, name, list, material.texture.split("/").pop());
        Object.assign(nodes(m, name)[0][0].parts.at(-1), material);
    };

    /** A triangle as `faces` takes it: its last corner twice. */
    const tri3 = (q, uv) => [[...q, q[2]], [...uv, uv[2]]];

    /**
     * A Reaper's shin made thick from its own piece, which is a point (the foot) under a top of three corners, two
     * wide apart outside (+z) and one inside where its two inner faces meet in a ridge. The ridge is opened into an
     * inner face `narrow` times as wide as the outside, the section `depth` times as deep about its middle, the top
     * raised to `top` (node x: the piece's fin reached that high), and the section kept down to `foot` (along the
     * ridge towards the point), `taper` times as wide there, from where the faces run to the Reaper's own foot point.
     * With a `guard` ({ rise, half, lean }) the outside goes on up past the top into a guard over the knee: its top
     * edge `rise` higher, `half` times as wide and leaning back `lean`, from where the top slopes down to the inside.
     * Each face is one of the Reaper's with its corners' texture coordinates; down to `foot` a face's patch moves
     * along with it (so the texture keeps its width there instead of narrowing as on the Reaper's cone), the guard
     * carries on the patch of the face it grows out of, and the inner face takes the outside's patch at its width.
     */
    const thickShin = (m, s, depth, top, foot, { narrow = 0.5, taper = 1, guard } = {}) => {
        const { tris, corners, material } = takePiece(m, s);
        const tip = corners.reduce((a, b) => (b[0] < a[0] ? b : a));
        const [o1, o2, inner] = corners.filter(c => c !== tip).sort((a, b) => b[2] - a[2]);
        const [left, right] = o1[1] > o2[1] ? [o1, o2] : [o2, o1];
        const yc = (left[1] + right[1]) / 2, w = (left[1] - right[1]) / 2, zc = (left[2] + inner[2]) / 2;
        // a corner of the top in its new place; the inner one opened into an edge, side +1 its left end
        const at = (c, side = 0) => [c[0] + top - inner[0], c === inner ? yc + side * w * narrow : c[1], zc + (c[2] - zc) * depth];
        // the same section where the foot begins, moved along the ridge towards the point and `taper` times as wide
        const f = (top - foot) / (top - tip[0]), down = sub(tip, at(inner)).map(v => v * f);
        const low = (c, side) => { const p = add(at(c, side), down); p[1] = yc + down[1] + (at(c, side)[1] - yc) * taper; return p; };
        // an outside corner of the guard's top edge, and a face's patch carried on up to it from the top
        const rise = guard ? guard.rise : 0;
        const high = c => { const p = at(c); return [p[0] + rise, yc + (p[1] - yc) * guard.half, p[2] - guard.lean]; };
        const climb = (uv, shift) => sub(uv, shift.map(v => v * rise / (top - foot)));
        const list = [];
        let topUv, outside;
        for (const t of tris) {
            const upper = t.filter(([c]) => c !== tip), uv = c => upper.find(([d]) => d === c)[1];
            if (upper.length === 3) {
                const half = sub(uv(left), uv(right)).map(v => v * narrow / 2);
                topUv = [uv(left), uv(right), sub(uv(inner), half), add(uv(inner), half)];
                continue;
            }
            const side = upper.some(([c]) => c === right) ? -1 : 1, tipUv = t.find(([c]) => c === tip)[1];
            const shift = sub(tipUv, add(upper[0][1], upper[1][1]).map(v => v / 2)).map(v => v * f);
            const [[a, ua], [b, ub]] = upper;
            list.push([[at(a, side), at(b, side), low(b, side), low(a, side)], [ua, ub, add(ub, shift), add(ua, shift)]]);
            list.push(tri3([low(a, side), low(b, side), tip], [add(ua, shift), add(ub, shift), tipUv]));
            if (!upper.some(([c]) => c === inner))
                outside = { l: uv(left), r: uv(right), shift, tipUv };
            else if (guard) {
                // the inner face's side of the guard, from its outside corner up to the guard's top edge
                const o = side > 0 ? left : right;
                list.push(tri3([at(o), high(o), at(inner, side)], [uv(o), climb(uv(o), shift), uv(inner)]));
            }
        }
        const [tl, tr] = guard ? [high(left), high(right)] : [at(left), at(right)];
        list.push([[tl, tr, at(inner, -1), at(inner, 1)], topUv]);
        const { l, r, shift, tipUv } = outside, mid = add(l, r).map(v => v / 2);
        // the outside's patch about its middle, `k` times as wide
        const across = (k, by = [0, 0]) => [add(add(mid, sub(l, mid).map(v => v * k)), by), add(add(mid, sub(r, mid).map(v => v * k)), by)];
        if (guard) {
            const [gl, gr] = across(guard.half, climb([0, 0], shift));
            list.push([[tl, tr, at(right), at(left)], [gl, gr, r, l]]);
        }
        const [il, ir] = across(narrow), [fl, fr] = across(narrow, shift);
        list.push([[at(inner, 1), at(inner, -1), low(inner, -1), low(inner, 1)], [il, ir, fr, fl]]);
        list.push(tri3([low(inner, 1), low(inner, -1), tip], [fl, fr, tipUv]));
        givePiece(m, s, list, material);
    };

    /**
     * A Reaper's thigh made thick from its own piece, which is wedge-shaped: at the knee's end two corners wide apart
     * on top and one underneath, from where its top runs to a point and its underside to a ridge towards the hip. It
     * becomes a block from `hip` to `knee` (node x): the top's point and the ridge's two ends opened into edges, the
     * top as wide as at the knee's end (`widen` times), the underside `narrow` times that at the hip and `wide` times
     * at the knee (so it covers the shin's top there), the section `depth` times as deep about its middle. Each face is
     * one of the Reaper's with its corners' texture coordinates; the top's patch runs on along the longer block at the
     * Reaper's size (its arcs repeat instead of stretching), the new underside takes the top's patch as wide as it is,
     * the new end at the hip the knee end's patch.
     */
    const thickThigh = (m, t, knee, hip, depth, widen, narrow = 0.5, wide = narrow) => {
        const { tris, corners, material } = takePiece(m, t);
        const byX = corners.slice().sort((a, b) => a[0] - b[0]);
        const end = byX.slice(0, 3).sort((a, b) => b[2] - a[2]), [inTop, inLow] = byX.slice(3).sort((a, b) => b[2] - a[2]);
        const [left, right] = end[0][1] > end[1][1] ? [end[0], end[1]] : [end[1], end[0]], under = end[2];
        const yc = (left[1] + right[1]) / 2, w = (left[1] - right[1]) / 2 * widen;
        const zc = (left[2] + under[2]) / 2, half = (left[2] - under[2]) / 2 * depth;
        // a corner in its new place; the top's point and the ridge's ends opened into edges, side +1 their left ends
        const place = (c, side = 0) => {
            const top = c === left || c === right || c === inTop;
            const y = c === left ? yc + w : c === right ? yc - w : yc + side * w * (top ? 1 : c === under ? wide : narrow);
            return [c === inTop || c === inLow ? hip : knee, y, zc + (top ? half : -half)];
        };
        // the top's patch at the knee's end (its middle and half its width) and at the hip's end, as far on as the
        // block is longer than the Reaper's top
        const run = (hip - knee) / (inTop[0] - left[0]);
        let kneeEnd, mid, d, far;
        const list = [];
        for (const tri of tris) {
            const has = c => tri.some(([d]) => d === c), uv = c => tri.find(([d]) => d === c)[1];
            if (has(left) && has(right)) {
                // the top or the knee's end: its third corner opened into an edge as wide as the face is there
                const [r] = tri.map(([c]) => c).filter(c => c !== left && c !== right);
                const across = sub(uv(left), uv(right)).map(v => v / 2);
                if (r === inTop) {
                    mid = add(uv(left), uv(right)).map(v => v / 2);
                    d = across;
                    far = add(mid, sub(uv(inTop), mid).map(v => v * run));
                    list.push([[place(left), place(right), place(r, -1), place(r, 1)], [uv(left), uv(right), sub(far, d), add(far, d)]]);
                } else {
                    const e = across.map(v => v * wide);
                    kneeEnd = [uv(left), uv(right), sub(uv(r), e), add(uv(r), e)];
                    list.push([[place(left), place(right), place(r, -1), place(r, 1)], kneeEnd]);
                }
                continue;
            }
            const side = has(left) ? 1 : -1;
            list.push(tri3(tri.map(([c]) => place(c, side)), tri.map(([, u]) => u)));
        }
        const by = k => d.map(v => v * k);
        list.push([[place(under, 1), place(under, -1), place(inLow, -1), place(inLow, 1)],
            [add(mid, by(wide)), sub(mid, by(wide)), sub(far, by(narrow)), add(far, by(narrow))]]);
        list.push([[place(inTop, 1), place(inTop, -1), place(inLow, -1), place(inLow, 1)], kneeEnd]);
        givePiece(m, t, list, material);
    };

    /**
     * Harvester's legs: the Reaper's own leg pieces made thick, each one block in the Reaper's leg texture laid as on
     * its legs. Each thigh from inside the hip to the knee, wide on top and half as wide underneath towards the hip;
     * each shin from the knee to the Reaper's foot point, wide outside and half as wide inside, narrowing a quarter
     * down to where its foot begins, its outside rising past the knee into a guard as the Thresher's knee shield.
     */
    const legArmour = m => {
        // each shin from as high as its fin reached (filling the thigh's end) down to the point
        for (const s of SHINS)
            thickShin(m, s, 1.2, boxOf(m, s, true)[1][0], -1.1, { taper: 0.75, guard: { rise: 0.7, half: 0.55, lean: 0.08 } });
        THIGHS.forEach((t, k) => {
            // the thigh runs along -x from its joint; its end at the knee over the shin's top, a little short of the
            // shin's outside so the guard stands before it, and underneath as wide as the shin there
            const hip = boxOf(m, t, true)[1][0] - 0.3;
            const knee = Math.min(...points(m, SHINS[k]).map(p => toNode(m, t, p)[0])) + 0.12;
            thickThigh(m, t, knee, hip, 1.75, 1.05, 0.5, 0.95);
        });
    };

    /** Sarge's shape before its size: Grunt 3, its body higher and further forward, fenders over the tracks. */
    const sarge = (colour, front = true) => {
        const m = load(colour, "AGGRESSOR_3_GRUNT_LR_HEAVY_BOLTER1_X2");
        const fender = texture("sarge_fender_b.bmp");
        // the track's side outline in its own space from its back up over the top to the slope in front, which it
        // leaves open so the track shows; as wide as the tread
        const top = [[1.0, 0.01], [-0.91, 0.76], [-1.35, 0.6], [-1.82, -0.3]];
        for (const side of ["l_trs", "r_trs"])
            shell(m, side, top.slice().reverse(), -0.74, 0.74, 0.16, 0.06, fender, ALL);
        // the body grows from its back foot: higher and further forward, its guns and face plate with it
        stretch(m, "body", [1.2, 1, 1.3], [-1.1, 0, -0.6]);
        move(m, ["l_gun", "r_gun"], [0.14, 0, 0.33]);
        move(m, "fplat", [0.45, 0, 0.16]);
        // more mass low down: the body widens towards its foot, its guns out beside it
        taper(m, "body", [0.2, 0.35]);
        for (const [gun, s] of [["l_gun", -1], ["r_gun", 1]])
            clearOut(m, gun, s, ["body"]);
        if (front) {
            solid(m, "hip", [[1.25, -1.0, -0.65], [1.45, -1.0, -0.65], [1.45, 1.0, -0.65], [1.25, 1.0, -0.65],
                [0.95, -0.9, 0.15], [1.15, -0.9, 0.15], [1.15, 0.9, 0.15], [0.95, 0.9, 0.15]], texture("sarge_plate_b.bmp"), ALL);
            // the plate hangs from the body's underside on a slanted steel piece
            const [lo, hi] = boxOf(m, "body");
            inModel(m, "hip", () => solid(m, "hip", [[0.45, -0.72, 0.75], [0.8, -0.72, 0.75], [0.8, 0.72, 0.75], [0.45, 0.72, 0.75],
                [hi[0] - 1.0, -0.72, lo[2] + 0.15], [hi[0] - 0.45, -0.72, lo[2] + 0.15], [hi[0] - 0.45, 0.72, lo[2] + 0.15], [hi[0] - 1.0, 0.72, lo[2] + 0.15]],
                texture("steel_b.bmp"), ALL));
        }
        return m;
    };


    /**
     * A tower of the original's with other weapons (user 2026-12-15: "einen Bolterturm, einen schweren Bolterturm, einen
     * Plasmaturm und einen Elektroladungsturm ... für Bolter, schwerer Bolter und Plasma jeweils den Gatling-Turm nehmen, nur
     * die Waffen austauschen ... für den Elektroladungsturm nimmst du den Flammenturm"). Each of `slots` is
     * [the tower's weapon node, donor model, donor's mount, mounting, size]: the tower's weapon (its "gun", the Gatling's
     * barrels or the flame thrower) is emptied and the donor's weapon takes the room it had: the donor mount's mesh and what
     * hangs from it but the shoulders, as the hero rigs take a weapon (game/scripts/HeroParts.cs, RigGraft), centred where
     * the old weapon was, its back where the old one's was, and grown to the old one's girth times `size`, and with `inset` pushed back that share of its length into the housing (user 2026-12-15: the twin towers' weapons half into the shoulder blocks), and with `lift` raised that share of its height (user 2026-12-15: the bolter up an eighth, the heavy bolter down a sixth, after a quarter and a third were too much). The housing it hangs from
     * (the Gatling's shoulder blocks, the flame tower's post) stays.
     */
    const rearmed = (colour, tower, slots) => {
        const m = load(colour, tower);
        const below = (model, index) => model.rig.nodes.map((n, i) => [n, i]).filter(([n]) => n.parent === index).map(([, i]) => i);
        const bounds = (lo, hi, p) => p.forEach((v, a) => { lo[a] = Math.min(lo[a], v); hi[a] = Math.max(hi[a], v); });
        const rotate = (t, v) => [0, 1, 2].map(r => t[r * 3] * v[0] + t[r * 3 + 1] * v[1] + t[r * 3 + 2] * v[2]);
        const used = new Set();
        m.rig.weapons = [];
        for (const [target, donorId, donorMount, mounting, size = 1, inset = 0, lift = 0] of slots) {
            const at = m.rig.nodes.findIndex((n, i) => n.name === "gun" && !used.has(i) && (target === "gun" || m.rig.nodes[n.parent]?.name === target));
            used.add(at);
            const old = m.rig.nodes[at];
            const tlo = [1e9, 1e9, 1e9], thi = [-1e9, -1e9, -1e9];
            for (const part of old.parts)
                for (let k = 0; k < part.positions.length; k += 3)
                    bounds(tlo, thi, part.positions.slice(k, k + 3));
            const donor = load(colour, donorId);
            const from = donor.rig.nodes.findIndex(n => n.name === donorMount);
            // The donor's weapon in its mount's frame: the mount and every node under it but the shoulders.
            const taken = [];
            const walk = (index, frame) => {
                taken.push([index, frame]);
                for (const child of below(donor, index)) {
                    if (donor.rig.nodes[child].name.endsWith("_shoulder"))
                        continue;
                    const t = donor.rig.nodes[child].transform;
                    const r = [0, 1, 2].map(r => [0, 1, 2].map(c => [0, 1, 2].reduce((sum, k) => sum + frame.r[r * 3 + k] * t[k * 3 + c], 0))).flat();
                    walk(child, { r, t: rotate(frame.r, t.slice(9)).map((v, a) => v + frame.t[a]) });
                }
            };
            walk(from, { r: [1, 0, 0, 0, 1, 0, 0, 0, 1], t: [0, 0, 0] });
            const dlo = [1e9, 1e9, 1e9], dhi = [-1e9, -1e9, -1e9];
            for (const [index, frame] of taken)
                for (const part of donor.rig.nodes[index].parts)
                    for (let k = 0; k < part.positions.length; k += 3)
                        bounds(dlo, dhi, rotate(frame.r, part.positions.slice(k, k + 3)).map((v, a) => v + frame.t[a]));
            const girth = Math.max(thi[1] - tlo[1], thi[2] - tlo[2]) / Math.max(dhi[1] - dlo[1], dhi[2] - dlo[2]);
            const k = girth * size;
            const shift = [0, 1, 2].map(a => a === 0 ? tlo[0] - k * dlo[0] - inset * k * (dhi[0] - dlo[0]) : (tlo[a] + thi[a]) / 2 - k * (dlo[a] + dhi[a]) / 2 + (a === 2 ? lift * k * (dhi[2] - dlo[2]) : 0));
            const moved = v => v.map((x, a) => x * k + shift[a]);
            // Everything lands in the tower's weapon node, baked to its frame: the parts, glows and spinners of each node taken.
            Object.assign(old, { parts: [], sprites: [], spinners: [] });
            for (const child of below(m, at))
                Object.assign(m.rig.nodes[child], { parts: [], sprites: [], spinners: [] });
            for (const [index, frame] of taken) {
                const n = donor.rig.nodes[index];
                const place = v => moved(rotate(frame.r, v).map((x, a) => x + frame.t[a]));
                for (const part of n.parts) {
                    const positions = [], normals = [];
                    for (let q = 0; q < part.positions.length; q += 3) {
                        positions.push(...place(part.positions.slice(q, q + 3)));
                        normals.push(...rotate(frame.r, part.normals.slice(q, q + 3)));
                    }
                    old.parts.push({ ...part, positions, normals });
                }
                for (const sprite of n.sprites ?? [])
                    old.sprites.push({ ...sprite, centre: place(sprite.centre) });
                for (const spinner of n.spinners ?? [])
                    old.spinners.push({ ...spinner, base: place(spinner.base), axis: rotate(frame.r, spinner.axis), corners: spinner.corners.map(v => v * k) });
            }
            m.rig.weapons.push({ node: at, mounting });
        }
        return m;
    };
    const GATLING = "MISSILE_EMPLACEMENT_2_TURRET_LR_AUTO_CANNON_X2", FLAMER = "MISSILE_EMPLACEMENT_1_TURRET_T_FLAME_THROWER1";
    const INSET = 0.5, SIZE_BOLTER = 1.1, SIZE_HEAVY = 1, SIZE_PLASMA = 0.7, SIZE_CHARGE = 0.8;
    return {

        // The new towers (rearmed): the Gatling tower's body with the bolter, the heavy bolter or the plasma rifle, and the
        // flame tower's with the electric charge. Their weapons grown to the tower's size.
        bolterTower: {
            line: "CONSTRUCTION MISSILE_EMPLACEMENT 2 TURRET LR_BOLTER_X2",
            make: colour => rearmed(colour, GATLING, [["r_gun", "AGGRESSOR_1_GRUNT_R_BOLTER", "r_gun", "right", SIZE_BOLTER, INSET, 1 / 8],
                ["l_gun", "AGGRESSOR_2_GRUNT_L_BOLTER", "l_gun", "left", SIZE_BOLTER, INSET, 1 / 8]]),
        },
        heavyBolterTower: {
            line: "CONSTRUCTION MISSILE_EMPLACEMENT 2 TURRET LR_HEAVY_BOLTER1_X2",
            make: colour => rearmed(colour, GATLING, [["r_gun", "AGGRESSOR_3_GRUNT_LR_HEAVY_BOLTER1_X2", "r_gun", "right", SIZE_HEAVY, INSET, -1 / 6],
                ["l_gun", "AGGRESSOR_3_GRUNT_LR_HEAVY_BOLTER1_X2", "l_gun", "left", SIZE_HEAVY, INSET, -1 / 6]]),
        },
        plasmaTower: {
            line: "CONSTRUCTION MISSILE_EMPLACEMENT 2 TURRET LR_PLASMA_RIFLE_X2",
            make: colour => rearmed(colour, GATLING, [["r_gun", "AGGRESSOR_3_ASSASSIN_LR_PLASMA_RIFLE_X2", "r_gun", "right", SIZE_PLASMA, INSET],
                ["l_gun", "AGGRESSOR_3_ASSASSIN_LR_PLASMA_RIFLE_X2", "l_gun", "left", SIZE_PLASMA, INSET]]),
        },
        chargeTower: {
            line: "CONSTRUCTION MISSILE_EMPLACEMENT 1 TURRET T_ELECTRIC_CHARGE",
            make: colour => rearmed(colour, FLAMER, [["gun", "AGGRESSOR_1_GRUNT_R_ELECTRIC_CHARGE", "r_gun", "top", SIZE_CHARGE]]),
        },
        // Sarge (Grunt 4): a little bigger than Grunt 3.
        sarge: {
            line: "MACHINE AGGRESSOR 4 GRUNT LR_HEAVY_BOLTER1_X2",
            make: colour => { const m = sarge(colour); roofMount(m, "body"); scale(m, 1.15); return m; },
        },
        // Old Iron (Grunt 5): Sarge with a bigger tower, a V-shaped dozer blade on two arms in front, bigger again.
        oldiron: {
            line: "MACHINE AGGRESSOR 5 GRUNT LR_HEAVY_BOLTER1_X2",
            make: colour => {
                const m = sarge(colour, false);
                stretch(m, "body", [1.2, 1.2, 1.2], [-1.1, 0, -0.6]);
                spread(m, ["l_gun", "r_gun"], [1, 1.2, 1]);
                move(m, ["l_gun", "r_gun"], [0.17, 0, 0.29]);
                move(m, "fplat", [0.54, 0, 0.14]);
                for (const [gun, s] of [["l_gun", -1], ["r_gun", 1]])
                    clearOut(m, gun, s, ["body"]);
                const blade = texture("oldiron_blade_b.bmp"), steel = texture("steel_b.bmp");
                // the blade's side outline, from its top edge down to its cutting edge: higher than a man
                const outline = [[3.1, 1.95], [2.9, 1.45], [2.8, 0.8], [2.85, 0.3], [3.05, 0.04]];
                // two halves meeting in a point in front, their ends swept back
                const bend = y => -0.4 * Math.abs(y);
                const [lo, hi] = boxOf(m, "body");
                inModel(m, "hip", () => {
                    for (const [y0, y1] of [[-2.7, 0], [0, 2.7]])
                        shell(m, "hip", outline, y0, y1, 0.14, 0, blade, [(y0 + 2.7) / 5.4, 0, (y1 + 2.7) / 5.4, 1], bend);
                    for (const y of [-0.85, 0.85]) {
                        const back = 2.8 + bend(y) - 0.05;
                        beam(m, "hip", [hi[0] - 0.9, y, lo[2] + 0.2], [back, y, 1.15], 0.3, steel, ALL);
                        beam(m, "hip", [0.1, y, 0.45], [back, y, 0.4], 0.26, steel, ALL);
                    }
                });
                roofMount(m, "body");
                scale(m, 1.3);
                return m;
            },
        },
        // Thresher (Reaper 4): a fifth bigger than Reaper 3, a shield over each knee.
        thresher: {
            line: "MACHINE AGGRESSOR 4 ASSASSIN LR_PLASMA_RIFLE_X2",
            make: colour => { const m = thresher(colour); scale(m, 1.2); return m; },
        },
        // Harvester (Reaper 5): the Thresher bigger again on thick legs made from the Reaper's own, a thicker and
        // higher body.
        harvester: {
            line: "MACHINE AGGRESSOR 5 ASSASSIN LR_PLASMA_RIFLE_X2",
            make: colour => {
                const m = thresher(colour, legArmour, 1.15);
                // the body grows from its foot, its guns and face plate with it
                stretch(m, "body", [1.1, 1.1, 1.35], [0, 0, -0.25]);
                spread(m, ["l_gun", "r_gun"], [1, 1.1, 1]);
                move(m, ["l_gun", "r_gun"], [0, 0, 0.31]);
                move(m, "fplat", [0.12, 0, 0.21]);
                ground(m, "hip", 0.04);
                roofMount(m, "body");
                scale(m, 1.32);
                return m;
            },
        },
        // Widow (Reaper line, the thin one): eight long thin legs, a slim front with lamps, a big round abdomen.
        widow: {
            line: "MACHINE AGGRESSOR 6 ASSASSIN LR_PLASMA_RIFLE_X2",
            make: colour => {
                const m = load(colour, REAPER);
                for (const [n] of nodes(m, LEGS)) {
                    const c = middle(n);
                    scaleShapes(n, [1.7, 0.7, 0.7], [0, c[1], c[2]]);
                }
                spread(m, SHINS, [1.7, 1, 1]);
                // four more legs between the four, walking as the leg each is copied from
                cloneLeg(m, "l1t", "l1s", 32);
                cloneLeg(m, "l2t", "l2s", -32);
                cloneLeg(m, "r1t", "r1s", -32);
                cloneLeg(m, "r2t", "r2s", 32);
                stretch(m, "body", [1, 0.6, 1], [0, 0, 0]);
                spread(m, ["l_gun", "r_gun"], [1, 0.75, 1]);
                ground(m, "hip", 0.04);
                const lamp = texture("lamp_b.bmp");
                inModel(m, "body", () => {
                    for (const y of [-0.4, 0.4])
                        box(m, "body", [0.98, y - 0.2, 3.98], [1.2, y + 0.2, 4.36], lamp, ALL);
                });
                const [lo, hi] = boxOf(m, "body"), z = (lo[2] + hi[2]) / 2 + 0.35, skin = texture("widow_abdomen_b.bmp");
                inModel(m, "body", () => {
                    ball(m, "body", [lo[0] - 1.9, 0, z], [2.6, 1.9, 1.8], 6, 12, skin, ALL);
                    ring(m, "body", [lo[0] + 0.1, 0, z - 0.2], 0, 0.95, -0.9, 0.35, 10, skin, ALL, "x");
                });
                return m;
            },
        },
        // Colossus (Ballista 5): the Goliath a quarter bigger on long flat tracks, its launchers out at the sides,
        // a ring on top of the dome for the third, top weapon (a Ballista 3's launcher half again as big).
        colossus: {
            line: "MACHINE AGGRESSOR 5 BALLISTA LRT_MULTI_LAUNCHER2_X3",
            make: colour => {
                const m = load(colour, "AGGRESSOR_4_BALLISTA_LR_MULTI_LAUNCHER2_X2");
                // long flat tracks, from under the rounded front to under the rounded back
                for (const side of ["l_trs", "l_trx", "r_trs", "r_trx"]) {
                    const [[n]] = nodes(m, side), c = middle(n);
                    scaleShapes(n, [1.39, 1.5, 0.5], [c[0], c[1], -2.51]);
                    spread(m, side, [1, 1.3, 1]);
                    move(m, side, [0.83, 0, 0]);
                }
                stretch(m, "hip", [1.05, 1.2, 1], [0, 0, 0]);
                spread(m, "fplat", [1.05, 1, 1]);
                inModel(m, "hip", () => {
                    ball(m, "hip", [3.7, 0, 4.3], [3.0, 3.3, 2.9], 6, 12, texture("colossus_dome_b.bmp"), ALL);
                    ball(m, "hip", [-1.7, 0, 4.0], [2.6, 3.3, 3.1], 6, 12, texture("colossus_back_b.bmp"), ALL);
                });
                // the launchers lower at the sides, their muzzles turned up, out until they clear the hull
                move(m, ["l_gun", "r_gun"], [0, 0, -1.8]);
                tilt(m, ["l_gun", "r_gun"], -30);
                for (const [gun, s] of [["l_gun", -1], ["r_gun", 1]])
                    clearOut(m, gun, s, ["hip"], 0.15);
                inModel(m, "hip", () => ring(m, "hip", [1.0, 0, 7.6], 0.95, 1.35, 0, 0.55, 12, texture("steel_b.bmp"), ALL));
                arm(m, load(colour, "AGGRESSOR_3_BALLISTA_T_MULTI_LAUNCHER1"), "top", mount(m, "hip", "gun", [0.3, 0, 8.1]), 1.5);
                scale(m, 1.25);
                return m;
            },
        },
        // Hornet (Boss 3): the Wasp two fifths bigger, wings further out, a longer sting, two gold horns, four wing
        // plates behind the turbines and a gun under each.
        hornet: {
            line: "MACHINE ADMINISTRATOR 3 BOSS T_WASP_LIGHT_STING",
            make: colour => {
                const m = load(colour, "ADMINISTRATOR_1_BOSS_T_WASP_LIGHT_STING");
                spread(m, ["l_wing", "r_wing"], [1, 1.2, 1]);
                // a longer sting: abdomen and tail grow downwards from where they hang, the sting's gun at its tip
                const ab = middle(nodes(m, "ab")[0][0]), tail = middle(nodes(m, "tail")[0][0]);
                stretch(m, "ab", [1, 1, 1.2], [ab[0], ab[1], 0]);
                move(m, "tail", [0, 0, -0.53]);
                stretch(m, "tail", [1, 1, 1.5], [tail[0], tail[1], 0]);
                move(m, "gun", [0, 0, -0.93]);
                const gold = texture("gold_b.bmp"), wing = texture("hornet_wing_b.bmp");
                inModel(m, "head", () => {
                    for (const y of [-0.7, 0.7])
                        spire(m, "head", [2.0, y, 20.5], 0.3, 0.25, 1.7, [-0.6, y * 0.6], gold, ALL);
                });
                inModel(m, "body", () => {
                    for (const s of [-1, 1]) {
                        // their roots sunk into the body
                        plate(m, "body", [[-0.6, s * 0.6, 20.3], [-1.9, s * 0.6, 19.9], [-3.9, s * 2.6, 24.2], [-2.4, s * 2.6, 25.2]], 0.12, wing);
                        plate(m, "body", [[-0.8, s * 1.2, 19.6], [-1.8, s * 1.2, 18.8], [-4.6, s * 4.4, 18.6], [-3.6, s * 4.6, 19.8]], 0.12, wing);
                    }
                });
                // under each turbine a Ballista 3's launcher, a stand-in for whatever weapon is fitted there
                const launcher = load(colour, "AGGRESSOR_3_BALLISTA_T_MULTI_LAUNCHER1");
                for (const [name, side] of [["r_wing", "right"], ["l_wing", "left"]]) {
                    const [[n, index]] = nodes(m, name);
                    // the Wasp's thin fin gives way to the wings
                    n.parts = n.parts.filter(p => !/kfbak\d_b/i.test(p.texture));
                    const w = world(m, index).slice(9);
                    // the launcher at 0.8 reaches 0.26 to 1.48 above its pivot and -0.81 to 1.41 ahead of it; the
                    // turbine's foot is 1.61 under the wing's pivot
                    arm(m, launcher, "top", mount(m, name, side[0] + "_gun", [w[0] - 0.3, w[1], w[2] - 1.61 - 1.48]), 0.8, side);
                }
                // it flies as high as the Wasp, its hip's bob about the Wasp's 20 m
                scale(m, 1.4, ["hip"]);
                return m;
            },
        },
        // Marshal (Commander 6): Commander 5 a quarter bigger, a broader chest, plates over its shoulders and four
        // gold spires off them.
        marshal: {
            line: "MACHINE ADMINISTRATOR 6 COMMANDER LR_PULSE_CANNON_X2",
            make: colour => {
                const m = load(colour, "ADMINISTRATOR_5_COMMANDER_LR_PULSE_CANNON_X2");
                stretch(m, "body", [1.1, 1.1, 1.1], [0, 0, 0]);
                spread(m, ["l_gun", "r_gun"], [1, 1.1, 1]);
                const gold = texture("gold_b.bmp"), pad = texture("marshal_shoulder_b.bmp");
                for (const [gun, s] of [["r_gun", 1], ["l_gun", -1]]) {
                    const [lo, hi] = boxOf(m, gun);
                    const a = Math.min(Math.abs(lo[1]), Math.abs(hi[1])), b = Math.max(Math.abs(lo[1]), Math.abs(hi[1])), top = hi[2];
                    // from the neck over the gun, down its outside and round under it
                    const cy = (a + b) / 2, cz = (lo[2] + hi[2]) / 2, out = (b - a) / 2 + 0.35, inn = cy - 0.95, rz = (hi[2] - lo[2]) / 2 + 0.35;
                    const profile = [...Array(13).keys()].map(k => {
                        const th = (170 - k * 285 / 12) * Math.PI / 180, c = Math.cos(th);
                        return [cy + (c > 0 ? out : Math.sin(th) > 0 ? inn : (b - a) / 2) * c, cz + rz * Math.sin(th)];
                    });
                    cowl(m, "body", profile.map(([y, z]) => [s * y, z]), [s * cy, cz], lo[0], hi[0] - 0.3, 0.16, pad);
                }
                inModel(m, "body", () => {
                    for (const s of [-1, 1]) {
                        spire(m, "body", [-0.5, s * 1.2, 5.6], 0.36, 0.3, 3.0, [-0.5, s * 0.4], gold, ALL);
                        spire(m, "body", [-0.6, s * 2.0, 5.5], 0.3, 0.26, 2.2, [-0.4, s * 0.6], gold, ALL);
                    }
                });
                roofMount(m, "body", -0.3);
                scale(m, 1.25);
                return m;
            },
        },
        // The Demon Warlord (the original's Commander 5 with the virus weapon, in its data but never drawn): the Judas
        // Warlord's body (the user: "use the Judas model but with different weapon"), the virus weapon in place of the
        // treachery arm on its right, the pulse cannon the data gives it in place of the launcher on its left.
        demon: {
            line: "MACHINE ADMINISTRATOR 5 COMMANDER L_PULSE_CANNON_R_VIRUS",
            make: colour => {
                const m = load(colour, "ADMINISTRATOR_4_COMMANDER_L_MULTI_LAUNCHER5_R_TREACHERY");
                const launcher = nodes(m, "mult5.cdf")[0][1];
                if (launcher !== m.rig.nodes.length - 1)
                    throw new Error("the Judas' launcher is no longer its last node");
                m.rig.nodes.pop();
                m.rig.weapons = [];
                const right = nodes(m, "r_gun")[0][0];
                right.parts = [];
                right.spinners = [];
                m.rig.weapons.push({ node: virus(m, "r_gun"), mounting: "right" });
                const cannon = load(colour, "ADMINISTRATOR_5_COMMANDER_LR_PULSE_CANNON_X2"), barrel = cannon.rig.weapons.find(w => w.mounting === "left");
                const map = h.graft(m, cannon, "l_gun", "l_gun");
                m.rig.nodes[map.get(nodes(cannon, "l_gun")[0][1])].name = "puls.cdf";
                m.rig.weapons.push({ ...barrel, node: map.get(barrel.node) });
                return m;
            },
        },
        // Phantom (end of the spy line): Spy 5 well over twice as big, a bigger upper body under a rounded roof with
        // a row of spikes, a pair of twin guns left and right in front.
        phantom: {
            line: "MACHINE SPY_LOCATOR 6",
            make: colour => {
                const m = load(colour, "SPY_LOCATOR_5");
                stretch(m, ["l_hv", "r_hv"], [1.3, 1.3, 1.3]);
                stretch(m, "head", [1.5, 1.3, 1.4], [0, 0, -0.22]);
                move(m, "fplat", [0.18, 0, 0.11]);
                const roof = texture("phantom_plate_b.bmp"), steel = texture("steel_b.bmp");
                const z = Math.max(...[[0, 0], [0, 0.8], [0, -0.8], [0.2, 0]].map(([x, y]) => surfaceZ(m, x, y, ["head"])));
                inModel(m, "head", () => {
                    ball(m, "head", [-0.1, 0, z + 0.14], [1.05, 1.85, 0.22], 2, 8, roof, ALL, 0.5);
                    for (const s of [-1, 1]) {
                        spire(m, "head", [-0.4, s * 0.5, z + 0.3], 0.14, 0.1, 1.2, [-0.5, s * 0.15], roof, ALL);
                        spire(m, "head", [-0.6, s * 1.1, z + 0.2], 0.12, 0.1, 0.9, [-0.4, s * 0.25], roof, ALL);
                        // a mount for whatever weapon is fitted, without one
                        box(m, "head", [0.15, s * 0.58, 1.95], [0.62, s * 1.08, 2.42], steel, ALL);
                    }
                });
                // the weapons' mounts low at the boxes' outer faces, bare until a weapon is fitted (the user: "Waffen
                // weiter unten"): a weapon hangs beside its box, held against its outer face, and under the wide roof even
                // the tallest (Multi Launcher 3) leaves 0.2 to spare. In the boxes, at their tops, the medium weapons stood
                // through the roof's edge, and lower down in them they sank into the boxes.
                for (const [gun, s] of [["l_gun", -1], ["r_gun", 1]])
                    mount(m, "head", gun, [0.385, s * 1.17, 1.75]);
                scale(m, 2.4);
                return m;
            },
        },
        // Titan (the constructor line's end): the Behemoth with a ring set into its back and a heavy launcher
        // standing in it, its one weapon (the Goliath's launcher).
        titan: {
            line: "MACHINE CONSTRUCTOR 6 BEHEMOTH",
            make: colour => {
                const m = load(colour, "CONSTRUCTOR_5_BEHEMOTH");
                m.rig.weapons ??= [];
                const c = [-2.6, 0], r = 2.3;
                const under = [...Array(16).keys()].map(k => surfaceZ(m, c[0] + r * Math.cos(k * Math.PI / 8), c[1] + r * Math.sin(k * Math.PI / 8), ["hip"]));
                const low = Math.min(...under), high = Math.max(...under), top = high + 0.55;
                inModel(m, "hip", () => ring(m, "hip", [c[0], c[1], low - 0.15], r - 0.55, r, 0, top - low + 0.15, 16, texture("steel_b.bmp"), ALL));
                arm(m, load(colour, "AGGRESSOR_4_BALLISTA_LR_MULTI_LAUNCHER2_X2"), "right", mount(m, "hip", "gun", [c[0], c[1], top]), 1.6, "top");
                // the launcher hangs off its pivot to one side; stand its middle over the ring, its foot on the rim
                const all = points(m, "mult2.cdf");
                const lo = [0, 1, 2].map(i => Math.min(...all.map(p => p[i]))), hi = [0, 1, 2].map(i => Math.max(...all.map(p => p[i])));
                move(m, "gun", [c[0] - (lo[0] + hi[0]) / 2, c[1] - (lo[1] + hi[1]) / 2, top - 0.25 - lo[2]]);
                // the mount itself in the ring's middle on its top, where a hero's weapon goes; the launcher stays
                shiftMount(m, "gun", [c[0], c[1], top]);
                return m;
            },
        },
        // The original's constructors and spies as Wired's heroes wear them: each the original unchanged with empty
        // mounts for the weapons it is given, under an id of its own (an original's id here would replace the
        // original in every match).
        // Dozer 1: a top mount on the cab's sloping roof.
        dozer: {
            line: "MACHINE CONSTRUCTOR 1 DOZER WIRED",
            make: colour => { const m = load(colour, "CONSTRUCTOR_1_DOZER"); roofMount(m, "head"); return m; },
        },
        // Builder 3: a top mount on the ridge of its hopper.
        builder: {
            line: "MACHINE CONSTRUCTOR 3 BUILDER WIRED",
            make: colour => { const m = load(colour, "CONSTRUCTOR_3_BUILDER"); roofMount(m, "head"); return m; },
        },
        // Behemoth 4: a top mount on the cab, whose flat roof runs from x -2.5 (the back's ridge ends there) to its
        // front edge at 0.85; it has no head, the cab is part of the hip.
        behemoth: {
            line: "MACHINE CONSTRUCTOR 4 BEHEMOTH WIRED",
            make: colour => { const m = load(colour, "CONSTRUCTOR_4_BEHEMOTH"); roofMount(m, "hip", 2.6); return m; },
        },
        // Spy 3: a top mount over the head's right half, raised to the tip of the short spike on its top (y 0.08 to
        // 0.28), which a weapon would otherwise pierce. The tall antenna rises on the head's left, its inner edge from
        // y -0.45 at z 2.2 to -0.38 at its tip (z 4.06): on the centre line a weapon reaching further than about 0.38 m
        // to that side stood into it. Over the right hover pod, which reaches further fore and aft than the head, a
        // weapon may also be longer before it hangs off the machine.
        spy3: {
            line: "MACHINE SPY_LOCATOR 3 WIRED",
            make: colour => {
                const m = load(colour, "SPY_LOCATOR_3");
                const [lo, hi] = boxOf(m, "head");
                const tip = Math.max(...points(m, "head").filter(p => Math.abs(p[1]) < 0.3).map(p => p[2]));
                mount(m, "head", "gun", [(lo[0] + hi[0]) / 2, 0.4, tip]);
                return m;
            },
        },
        // Spy 5: a mount on either side of the head, on its walls at half their height (z 1.64 to 2.35 on the left,
        // to 2.28 on the right, whose top falls away; the side blades reach further out, but thin as paper).
        spy5: {
            line: "MACHINE SPY_LOCATOR 5 WIRED",
            make: colour => {
                const m = load(colour, "SPY_LOCATOR_5");
                for (const [gun, s] of [["l_gun", -1], ["r_gun", 1]])
                    mount(m, "head", gun, [0, s * 0.8, 2.0]);
                return m;
            },
        },
        // The locators (geo1, geo3): the original's Geo Locator 1 and 3 unchanged with one empty top mount each, over
        // the right half of the roof, where nothing stands up through a weapon.
        // The crab: on its head's roof (box x -1.02 to 1.01, y -0.62 to 0.59, z 1.26 to 2.18), which goes along with the
        // walk. Its face looks along -y while it walks along +x, sideways, as the original's: the hero's front is +x, so
        // the weapon looks the way it walks, and +y is the crab's back. The middle of the roof (z 1.92) is no place for
        // a weapon: a tall antenna rod rises on the centre line at the back (x -0.77, from z 1.62 to 3.06), two short
        // ones on the face's side (x -0.2 and 0.2, y -0.45, up to z 2.5), and the bump with its flag stands ahead of them
        // (x 0.27 to 0.62, y -0.62 to -0.1, up to z 2.18); a weapon there stood through the rods and the bump. On the
        // back half, a little ahead of the middle (x 0.2, y 0.4, z 1.81), it keeps clear of all of them, its back end
        // of the tall rod (the smaller sizes in HeroDonors.Scale see to the rest).
        // Since 2026-12-01 (user: "L7s Turm soll drehbar sein und der Bolter in Richtung Sicht ausgerichtet sein. Bolter
        // an die Seite") the head is a turret, the rig's upper body: its faceplate, its block and its antennas turn where
        // the hero aims (the story's Locator, GameWorld.StoryTurret), over the hull that carries the legs. It is turned a
        // quarter round first, so its face looks ahead along +x instead of to the side (the hull's own frame is turned a
        // quarter the other way), its animations with it. The weapon hangs from the head on the hull's left side (-y here: the game's
        // import mirrors y, ClassicAssets.MeshFromParts; user: "Mach den Bolter lieber auf die linke Seite"),
        // out from its wall by a little and 0.3 m over its top (user: "Bolter höher"; the HD 0.5 m), its barrel about level with the
        // face, ahead of the middle, looking ahead; it swings round with
        // the head, and it hangs there as it is (HeroDonors.Hangs), not drawn in over the roof as a weapon on top is.
        crab: {
            line: "MACHINE GEO_LOCATOR 1 WIRED",
            // Made again from the HD Geo Locator (user 2026-12-01: "Für L7 kannst du auch das HD-Modell aus Main nehmen"):
            // the same rig, its antennas modelled rather than spinners.
            built: "GEO_LOCATOR_1",
            make: colour => {
                const m = load(colour, "GEO_LOCATOR_1");
                const [[head, index]] = nodes(m, "head");
                const turn = turnZ(90);
                head.transform = mul(head.transform, turn);
                for (const clip of Object.values(m.rig.animations ?? {}))
                    for (const track of clip.tracks.filter(t => t.node === index))
                        track.samples = track.samples.map(x => mul(x, turn));
                m.rig.upperBody = index;
                // The flat antenna that stood straight out of the head's side towards the weapon (along its -y, z 1.61)
                // went through it: it is left off; the other side's, the rods on the roof and the face's stay.
                head.spinners = head.spinners.filter(sp => !(Math.abs(sp.axis[1]) > 0.9 && sp.base[1] < 0));
                // The HD head models it as a flat blade beyond the block's side, low on the head (below its z 0.45, under
                // the tall rod that rises at y -0.8): its triangles are left out. The game draws a part's corners three by
                // three as they come (ClassicAssets.MeshFromParts), not by its indices, so the corners go.
                // The tall rod stood on that side too (head y -0.8, from its hub at z 0.3 up to z 1.7) and went through
                // the weapon's back: it stands mirrored on the other side, the spinner and the HD's modelled rod and hub.
                for (const sp of head.spinners.filter(sp => sp.axis[2] > 0.9 && sp.base[1] < -0.6))
                    sp.base[1] = -sp.base[1];
                for (const part of head.parts.filter(p => p.maps)) {
                    const per = { positions: 3, normals: 3, uvs: 2, ao: 1 }, kept = Object.fromEntries(Object.keys(per).map(k => [k, []]));
                    const count = part.positions.length / 3;
                    for (let t = 0; t + 2 < count; t += 3) {
                        const y = i => part.positions[i * 3 + 1], z = i => part.positions[i * 3 + 2];
                        if ([t, t + 1, t + 2].every(i => y(i) < -0.9 && z(i) < 0.45))
                            continue;
                        // Mirrored, the corners go the other way round, so the triangle still faces out.
                        const mirrored = [t, t + 1, t + 2].every(i => y(i) < -0.6);
                        for (const [key, size] of Object.entries(per))
                            if (part[key])
                                for (const i of mirrored ? [t, t + 2, t + 1] : [t, t + 1, t + 2]) {
                                    const values = part[key].slice(i * size, i * size + size);
                                    if (mirrored && (key === "positions" || key === "normals"))
                                        values[1] = -values[1];
                                    kept[key].push(...values);
                                }
                    }
                    for (const key of Object.keys(per))
                        if (part[key])
                            part[key] = kept[key];
                    part.indices = [...Array(part.positions.length / 3).keys()];
                }
                // The HD's eye box is smaller than the original's black eye plate, which it keeps: the plate lay in front
                // of the box's frame (front at x 0, y -0.34 to 0.34, z -0.18 to 0.16 on the faceplate) and over it at its
                // left and bottom. It is fitted into the frame's opening (y -0.30 to 0.31, z -0.14 to 0.12), on the HD's
                // own dark screen there, which is flush with the frame (x 0 to -0.01): just in front of it, as before.
                for (const plate of nodes(m, "fplat")[0][0].parts.filter(p => !p.maps && p.positions.length === 18 && m.rig.nodes.some(n => n.parts.some(q => q.maps))))
                    for (let k = 0; k < 18; k += 3) {
                        plate.positions[k] = 0.004;
                        plate.positions[k + 1] = plate.positions[k + 1] > 0 ? 0.31 : -0.30;
                        plate.positions[k + 2] = plate.positions[k + 2] > 0 ? 0.12 : -0.14;
                    }
                // Measured on the original's hull either way: the HD hull is smaller and lower, and a weapon hung by it
                // sat on the HD's front left thigh. Its thighs also rise steeper out of the hull: there the weapon hangs
                // 0.2 m higher still to keep off them.
                const [lo, hi] = boxOf(original(colour, "GEO_LOCATOR_1"), "hips");
                const lift = head.parts.some(p => p.maps) ? 0.5 : 0.3;
                mount(m, "head", "gun", [(lo[0] + hi[0]) / 2 + 0.35, lo[1] - 0.28, hi[2] + lift]);
                return m;
            },
        },
        // The glider: on its body, an upright egg that pitches and rolls in flight (the hip at z 20 only bobs). An
        // antenna fin stands on the centre line on top behind the middle (x -0.26 to -0.73, up to z 24.32) and the tail
        // flap behind it (x -0.84 to -2.12, z 21.32 to 22.33), sheets without thickness: on the centre line (x 0.3, z
        // 22.06) a long weapon pushed back over the egg went into the fin. Over the right half, ahead of the middle
        // (x 0.4, y 0.3, z 21.58), the weapons keep clear of both (the Pulse Rifle a little smaller, HeroDonors.Scale).
        glider: {
            line: "MACHINE GEO_LOCATOR 3 WIRED",
            make: colour => {
                const m = load(colour, "GEO_LOCATOR_3");
                const [x, y] = [0.4, 0.3];
                mount(m, "body", "gun", [x, y, surfaceZ(m, x, y, ["body"])]);
                return m;
            },
        },
        // The size module on a Reaper 3 (Masse Mk III, x1.5): nothing but bigger.
        masse: {
            line: "MACHINE AGGRESSOR 9 ASSASSIN LR_PLASMA_RIFLE_X2",
            make: colour => { const m = load(colour, REAPER); scale(m, 1.5); return m; },
        },
    };
};
