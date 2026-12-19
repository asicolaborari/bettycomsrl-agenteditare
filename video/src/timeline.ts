// Cronologia comună: timpii din voce, pozele și emoțiile marionetei.
// Folosită de clip (Betty.tsx) și de export pentru Blender (scripts/export_puppet.ts), ca 3D-ul să fie pe aceiași timpi.
import {Easing} from 'remotion';
import WORDS from './words.json';
import ENV from './env.json';
import type {Pose} from './Puppet';

export const FPS = 30;
export const END = 43.0;

export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lin = (t: number, a: number, b: number) => clamp((t - a) / (b - a));
export const lerp = (a: number, b: number, p: number) => a + (b - a) * p;
export const eio = Easing.bezier(0.45, 0, 0.2, 1);
export const eout = Easing.out(Easing.cubic);

export function rng(seed: number) {
	return () => {
		seed |= 0;
		seed = (seed + 0x6d2b79f5) | 0;
		let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
		t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
		return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
	};
}


// ---------- timpii din voce ----------
export type Wd = {w: string; start: number; end: number};
export const words = WORDS as Wd[];
export const norm = (s: string) => s.toLowerCase().replace(/[^a-zăâîșț0-9]/g, '');
export const at = (txt: string, nth = 1) => {
	let seen = 0;
	for (const w of words) if (norm(w.w) === norm(txt) && ++seen === nth) return w.start;
	throw new Error(`cuvânt negăsit: ${txt}#${nth}`);
};
export const T = {
	galati: at('Galați'),
	betty: at('Betty'),
	cine: at('Cine'),
	ch1: at('Povestea') - 0.06,
	noua: at('nouăzeci'),
	doi: at('doi'),
	bettycom: at('Betty-Com'),
	dar1: at('Dar'),
	moderne: at('moderne'),
	oras: at('oraș'),
	ch2: at('Au') - 0.08,
	schimbat: at('schimbat'),
	linia: at('linia'),
	sai: at('șaizeci'),
	paine: at('pâine', 2),
	cozonac: at('cozonac'),
	amandine: at('amandine'),
	eclere: at('eclere'),
	savarine: at('savarine'),
	dar2: at('Dar', 2),
	regula: at('regulă'),
	care: at('Care', 3),
	ch3: at('Doar') - 0.06,
	pdoar: at('pâine', 3),
	grane: at('Grâne'),
	coapte: at('coapte'),
	iar: at('Iar'),
	secara: at('Secară'),
	cartofi: at('cartofi'),
	urata2: at('Urâtă', 2),
	nu: at('nu', 2),
	gust: at('gust'),
	cta: at('Fabrica') - 0.3,
	voiceEnd: words[words.length - 1].end,
};


// ---------- marioneta: poze și emoții pe timeline ----------
export const POSES: [number, Pose][] = [
	[0, 'idle'], [T.betty, 'up'], [T.betty + 0.9, 'idle'], [T.cine, 'shrug'], [T.ch1 - 0.2, 'idle'],
	[T.noua, 'point'], [T.doi + 0.5, 'idle'], [T.bettycom, 'point'], [T.dar1 - 0.2, 'idle'], [T.moderne, 'think'], [T.oras, 'shrug'],
	[T.ch2, 'idle'], [T.schimbat, 'point'], [T.linia + 0.8, 'idle'], [T.sai, 'up'], [T.paine - 0.3, 'idle'],
	[T.regula, 'think'], [T.care, 'shrug'], [T.ch3 + 0.3, 'idle'], [T.grane, 'point'], [T.iar - 0.2, 'idle'],
	[T.secara, 'point'], [T.urata2 - 0.1, 'idle'], [T.nu, 'up'], [T.cta, 'wave'],
];
export const BROWS: [number, number, number][] = [
	[T.betty, T.betty + 1.1, 1], [T.cine, T.ch1, 1], [T.moderne, T.oras, -0.7], [T.oras, T.ch2, 1],
	[T.regula, T.care, -0.7], [T.care, T.ch3, 1], [T.iar, T.secara, 1], [T.urata2, T.nu, -0.6], [T.nu, T.cta, 0.8],
];
export const BLINKS = (() => {
	const r = rng(9);
	const out: number[] = [];
	for (let x = 1.2; x < END; x += 2.2 + r() * 2.2) out.push(x);
	return out;
})();

export function puppetState(t: number, frame: number) {
	let i = 0;
	while (i + 1 < POSES.length && POSES[i + 1][0] <= t) i++;
	const to = POSES[i][1];
	const from = i > 0 ? POSES[i - 1][1] : to;
	const p = eio(lin(t, POSES[i][0], POSES[i][0] + 0.2));
	let brow = 0;
	for (const [a, b, v] of BROWS) if (t >= a && t < b) brow = v * eio(lin(t, a, a + 0.12)) * (1 - eio(lin(t, b - 0.12, b)));
	let blink = 0;
	for (const b of BLINKS) if (t >= b && t < b + 0.14) blink = Math.sin(((t - b) / 0.14) * Math.PI);
	const e = t < T.voiceEnd + 0.05 ? (ENV as number[])[Math.min(frame, ENV.length - 1)] ?? 0 : 0;
	const look: [number, number] = to === 'point' ? [0.9, -0.1] : to === 'think' ? [0.5, -0.7] : [Math.sin(t * 0.7) * 0.25, 0.1];
	return {from, to, p, mouth: clamp(e * 1.25), blink, brow, look, wave: t * 9, e};
}

