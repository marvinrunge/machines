#!/usr/bin/env node
// The old bunker under the graveyard (docs/STORY.md, "Der Bunker") as the player drew it in the editor (2026-12-17):
// levels/bunker.json is the drawing as it stood in the editor's database, unchanged. `node tools/dungeon/bunker.mjs` writes
// the level's deck, then `node tools/deck/deck.mjs data/planets/bunker/bunker.deck` the rest.
//
// A deck has nothing over anything else, so three parts that the drawing has over or under others lie elsewhere here; from
// inside nothing of it shows but ways that are a little longer:
//  - the armoury (Ebene -1) lay half under the archive and the store: it lies 20 m further north, and the ramp down to it is
//    that much longer (and less steep);
//  - the side passage behind the first ramp turned east and led under the passages above: it turns west instead, and the
//    lowest floor lies west of everything, its passage 16 m longer.
import { readFileSync } from 'node:fs';
import { Plan, toDeck } from './to-deck.mjs';

const plan = new Plan(JSON.parse(readFileSync(new URL('levels/bunker.json', import.meta.url), 'utf8')));

// Under the first ramp's top the floor below goes on as drawn; nobody can get there.
plan.fill(1, 6, 39, 6, 2);

// The workshop (user 2026-12-18): the prologue's repair station in the armoury, in front of the Gatling's shelf, where the
// hangar opens to put on what was found (Machines.Sim.Story.Workshop). Not in the drawing; the editor has the kind now.
plan.d.items.push({ id: "workshop90", k: "workshop", f: 1, x: 51, y: 5, a: 270, name: "Werkstatt" });

// The armoury and its ramp, 5 squares north.
plan.move(1, { x: 41, y: 0, w: 20, h: 10 }, 0, -5);
plan.fill(1, 49, 10, 4, 10);
plan.ramp('ramp45', { y: 5, h: 15 });

// The side passage turned over to the west, the ramp at its end and the lowest floor 20 squares west.
plan.mirror(1, { x: 12, y: 20, w: 6, h: 14 }, 17);
plan.fill(1, 0, 20, 2, 14);
plan.dig(1, -4, 30, 2, 4);
plan.dig(1, -4, 32, 8, 2);
plan.ramp('ramp33', { x: -4 });
plan.move(2, { x: 0, y: 0, w: 68, h: 48 }, -20, 0);

// The armoury's inner door shuts behind whoever takes the Gatling, and the drawing has nothing that opens it again: the two
// pulse towers that come out of the walls there do, once both are down.
plan.item('door67').all = true;
for (const id of ['pulse65', 'pulse66']) Object.assign(plan.item(id), { to: ['door67'], act: { door67: 'open' } });

toDeck(plan, {
  name: 'bunker', title: 'The old bunker under the graveyard',
  names: {
    exit12: 'exit', workshop90: 'workshop', find20: 'recorder', weapon21: 'weapon', weapon37: 'bolter', generator30: 'generator', console40: 'light_desk',
    bmu22: 'cache_60', bmu36: 'cache_20', bmu62: 'cache_50', trigger76: 'reaper_ambush', trigger84: 'shortcut', trigger31: 'flame_ambush',
  },
});
