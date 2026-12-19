// Scrie starea marionetei pe fiecare cadru (aceeași funcție ca în clip) pentru randarea 3D din Blender.
import fs from 'node:fs';
import {END, FPS, puppetState} from '../src/timeline';
const out = process.argv[2] ?? '../blender/puppet_frames.json';
const n = Math.round(END * FPS);
const frames = Array.from({length: n}, (_, f) => {
	const s = puppetState(f / FPS, f);
	return {from: s.from, to: s.to, p: +s.p.toFixed(4), mouth: +s.mouth.toFixed(3), blink: +s.blink.toFixed(3), brow: +s.brow.toFixed(3), look: s.look.map((v) => +v.toFixed(3)), wave: +s.wave.toFixed(3)};
});
fs.writeFileSync(out, JSON.stringify(frames));
console.log(n, 'cadre ->', out);
