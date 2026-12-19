// Betty-Com – reel 9:16 în stilul Mr. Loophole (skill-reels-finance): personaj central, carduri aurii,
// progress tracker, ilustrații vector pe cuvinte, subtitrare cu cuvântul curent în galben.
import React from 'react';
import {AbsoluteFill, Audio, Easing, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame} from 'remotion';
import {loadFont as loadAnton} from '@remotion/google-fonts/Anton';
import {loadFont as loadMont} from '@remotion/google-fonts/Montserrat';
import WORDS from './words.json';
import ENV from './env.json';
import {OUT, Pose, Puppet} from './Puppet';
import {Amandina, Belt, Calendar, Cozonac, Ecler, Factory, Hearth, Icon, Loaf, OldShop, Pin, Potato, PRODUCTS, RuleBook, Rye, Savarina, Wheat} from './Props';

const {fontFamily: ANTON} = loadAnton('normal', {subsets: ['latin', 'latin-ext']});
const {fontFamily: MONT} = loadMont('normal', {weights: ['700', '800', '900'], subsets: ['latin', 'latin-ext']});

export const FPS = 30;
export const END = 43.0;
const W = 1080;
const H = 1920;
const FLOOR = 1462;
const GOLD = '#f5c542';
const RED = '#ff5a4f';

// ---------- utilitare ----------
const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lin = (t: number, a: number, b: number) => clamp((t - a) / (b - a));
const lerp = (a: number, b: number, p: number) => a + (b - a) * p;
const eio = Easing.bezier(0.45, 0, 0.2, 1);
const eout = Easing.out(Easing.cubic);
// pop cu overshoot (0 → 1.1 → 1), ca în biblioteca finance
const popS = (t: number, t0: number, d = 0.38) => {
	if (t < t0) return 0;
	const x = (t - t0) / d;
	if (x >= 1) return 1;
	return x < 0.6 ? eout(x / 0.6) * 1.1 : 1.1 - 0.1 * eio((x - 0.6) / 0.4);
};
// fereastră de vizibilitate cu ieșire: intră la a, iese la b
const vis = (t: number, a: number, b: number, dOut = 0.22) => (t < a ? 0 : t > b ? 1 - eio(lin(t, b, b + dOut)) : popS(t, a));
const goldText = (c = GOLD): React.CSSProperties => ({
	background: c === GOLD ? 'linear-gradient(180deg,#fff1b8 0%,#f5c542 45%,#c98a12 100%)' : c === RED ? 'linear-gradient(180deg,#ffb3ab 0%,#ff5a4f 50%,#c22a20 100%)' : 'linear-gradient(180deg,#ffffff,#d9e2ea)',
	WebkitBackgroundClip: 'text',
	backgroundClip: 'text',
	color: 'transparent',
	filter: `drop-shadow(0 0 18px ${c === GOLD ? 'rgba(245,197,66,.55)' : c === RED ? 'rgba(255,90,79,.5)' : 'rgba(255,255,255,.3)'})`,
});
function rng(seed: number) {
	return () => {
		seed |= 0;
		seed = (seed + 0x6d2b79f5) | 0;
		let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
		t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
		return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
	};
}

// ---------- timpii din voce ----------
type Wd = {w: string; start: number; end: number};
const words = WORDS as Wd[];
const norm = (s: string) => s.toLowerCase().replace(/[^a-zăâîșț0-9]/g, '');
const at = (txt: string, nth = 1) => {
	let seen = 0;
	for (const w of words) if (norm(w.w) === norm(txt) && ++seen === nth) return w.start;
	throw new Error(`cuvânt negăsit: ${txt}#${nth}`);
};
const T = {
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

// ---------- fundaluri ----------
const STARS = (() => {
	const r = rng(3);
	return Array.from({length: 80}, () => [r() * W, r() * 1000, 1 + r() * 2.5, 0.3 + r() * 0.6]);
})();
const city = (seed: number, minH: number, maxH: number, pitched = false) => {
	const r = rng(seed);
	const arr: {x: number; w: number; h: number; wins: [number, number][]; roof: boolean}[] = [];
	let x = -30;
	while (x < W + 40) {
		const w = 90 + r() * 130;
		const h = minH + r() * (maxH - minH);
		const wins: [number, number][] = [];
		for (let yy = FLOOR - h + 34; yy < FLOOR - 50; yy += 50) for (let xx = x + 18; xx < x + w - 26; xx += 36) if (r() < 0.3) wins.push([xx, yy]);
		arr.push({x, w, h, wins, roof: pitched && r() < 0.8});
		x += w + r() * 16;
	}
	return arr;
};
const CITY_NIGHT = city(11, 240, 700);
const CITY_OLD = city(5, 170, 420, true);

const NightScene: React.FC<{t: number}> = ({t}) => (
	<svg width={W} height={H} style={{position: 'absolute'}}>
		<defs>
			<linearGradient id="skyN" x1="0" y1="0" x2="0" y2="1">
				<stop offset="0" stopColor="#060c22" />
				<stop offset="0.72" stopColor="#14275a" />
			</linearGradient>
			<radialGradient id="moonG">
				<stop offset="0" stopColor="rgba(255,240,200,.45)" />
				<stop offset="1" stopColor="rgba(255,240,200,0)" />
			</radialGradient>
			<linearGradient id="river" x1="0" y1="0" x2="0" y2="1">
				<stop offset="0" stopColor="#1d3a78" />
				<stop offset="1" stopColor="#0b1838" />
			</linearGradient>
		</defs>
		<rect width={W} height={H} fill="url(#skyN)" />
		{STARS.map(([x, y, r, o], i) => (
			<circle key={i} cx={x} cy={y} r={r} fill="#fff" opacity={o * (0.7 + 0.3 * Math.sin(t * 2 + i))} />
		))}
		<circle cx={790} cy={720} r={260} fill="url(#moonG)" />
		<circle cx={790} cy={720} r={92} fill="#f6efd6" />
		<circle cx={762} cy={700} r={16} fill="#e6dcbc" />
		<circle cx={815} cy={745} r={11} fill="#e6dcbc" />
		{CITY_NIGHT.map((b, i) => (
			<g key={i}>
				<rect x={b.x} y={FLOOR - 120 - b.h} width={b.w} height={b.h} fill={i % 2 ? '#0c1838' : '#101f47'} />
				{b.wins.map(([x, y], j) => (
					<rect key={j} x={x} y={y - 120} width={14} height={22} rx={2} fill="#f5d77a" opacity={0.65} />
				))}
			</g>
		))}
		{/* Dunărea */}
		<rect x={0} y={FLOOR - 120} width={W} height={120} fill="url(#river)" />
		{Array.from({length: 14}, (_, i) => (
			<rect key={i} x={((i * 97 + t * 30) % (W + 100)) - 60} y={FLOOR - 104 + (i % 4) * 26} width={60 + (i % 3) * 30} height={4} rx={2} fill="#f5d77a" opacity={0.25} />
		))}
		<rect x={0} y={FLOOR} width={W} height={H - FLOOR} fill="#0a1230" />
		<rect x={0} y={FLOOR} width={W} height={4} fill="#2b4a8f" opacity={0.7} />
	</svg>
);

const OldScene: React.FC = () => (
	<svg width={W} height={H} style={{position: 'absolute'}}>
		<defs>
			<linearGradient id="skyO" x1="0" y1="0" x2="0" y2="1">
				<stop offset="0" stopColor="#1e1030" />
				<stop offset="0.5" stopColor="#5a2a3a" />
				<stop offset="0.85" stopColor="#c0603a" />
			</linearGradient>
			<radialGradient id="sunG">
				<stop offset="0" stopColor="rgba(255,190,110,.6)" />
				<stop offset="1" stopColor="rgba(255,190,110,0)" />
			</radialGradient>
		</defs>
		<rect width={W} height={H} fill="url(#skyO)" />
		<circle cx={300} cy={1100} r={330} fill="url(#sunG)" />
		<circle cx={300} cy={1100} r={120} fill="#ffb466" />
		{CITY_OLD.map((b, i) => (
			<g key={i}>
				<rect x={b.x} y={FLOOR - b.h} width={b.w} height={b.h} fill={i % 2 ? '#2a1420' : '#341a26'} />
				{b.roof ? <path d={`M ${b.x - 8} ${FLOOR - b.h} L ${b.x + b.w / 2} ${FLOOR - b.h - 60} L ${b.x + b.w + 8} ${FLOOR - b.h} Z`} fill={i % 2 ? '#2a1420' : '#341a26'} /> : null}
				{b.wins.map(([x, y], j) => (
					<rect key={j} x={x} y={y} width={14} height={20} rx={2} fill="#ffb466" opacity={0.6} />
				))}
			</g>
		))}
		<rect x={0} y={FLOOR} width={W} height={H - FLOOR} fill="#1d0e16" />
		<rect x={0} y={FLOOR} width={W} height={4} fill="#c0603a" opacity={0.6} />
	</svg>
);

const FactoryScene: React.FC<{t: number}> = ({t}) => {
	const on = (i: number) => lin(t, T.schimbat + i * 0.09, T.schimbat + i * 0.09 + 0.08);
	return (
		<svg width={W} height={H} style={{position: 'absolute'}}>
			<defs>
				<linearGradient id="wallF" x1="0" y1="0" x2="0" y2="1">
					<stop offset="0" stopColor="#0b1a24" />
					<stop offset="1" stopColor="#163444" />
				</linearGradient>
				<radialGradient id="cone" cx="0.5" cy="0" r="1">
					<stop offset="0" stopColor="rgba(255,226,150,.38)" />
					<stop offset="1" stopColor="rgba(255,226,150,0)" />
				</radialGradient>
			</defs>
			<rect width={W} height={H} fill="url(#wallF)" />
			{/* ferestre mari de hală */}
			{[90, 400, 710].map((x) => (
				<g key={x}>
					<rect x={x} y={420} width={280} height={520} rx={10} fill="#10303f" stroke="#1d4a5c" strokeWidth={8} />
					<path d={`M ${x + 140} 420 L ${x + 140} 940 M ${x} 680 L ${x + 280} 680`} stroke="#1d4a5c" strokeWidth={8} />
				</g>
			))}
			{/* țevi */}
			<rect x={0} y={330} width={W} height={26} fill="#22465a" />
			<rect x={0} y={1010} width={W} height={18} fill="#22465a" />
			{/* lămpi */}
			{[180, 540, 900].map((x, i) => (
				<g key={x}>
					<rect x={x - 3} y={0} width={6} height={160} fill="#0d1f2a" />
					<path d={`M ${x - 70} 200 L ${x + 70} 200 L ${x + 40} 160 L ${x - 40} 160 Z`} fill="#0d1f2a" />
					<ellipse cx={x} cy={204} rx={40} ry={12} fill={on(i) > 0.5 ? '#ffe39a' : '#3a4a55'} />
					<path d={`M ${x - 60} 206 L ${x + 60} 206 L ${x + 330} ${FLOOR} L ${x - 330} ${FLOOR} Z`} fill="url(#cone)" opacity={on(i)} />
				</g>
			))}
			<rect x={0} y={FLOOR} width={W} height={H - FLOOR} fill="#0a1820" />
			<rect x={0} y={FLOOR} width={W} height={4} fill="#3a8aa0" opacity={0.6} />
		</svg>
	);
};

const BakeryScene: React.FC = () => (
	<svg width={W} height={H} style={{position: 'absolute'}}>
		<defs>
			<linearGradient id="wallB" x1="0" y1="0" x2="0" y2="1">
				<stop offset="0" stopColor="#1f0f08" />
				<stop offset="1" stopColor="#3d1f10" />
			</linearGradient>
			<radialGradient id="lampB">
				<stop offset="0" stopColor="rgba(255,200,120,.35)" />
				<stop offset="1" stopColor="rgba(255,200,120,0)" />
			</radialGradient>
		</defs>
		<rect width={W} height={H} fill="url(#wallB)" />
		{/* rafturi cu pâini în umbră */}
		{[560, 820, 1080, 1340].map((y) => (
			<g key={y}>
				<rect x={0} y={y} width={W} height={16} fill="#4a2614" />
				{Array.from({length: 9}, (_, i) => (
					<ellipse key={i} cx={60 + i * 120 + (y % 3) * 20} cy={y - 26} rx={46} ry={28} fill="#55301a" />
				))}
			</g>
		))}
		<circle cx={540} cy={300} r={520} fill="url(#lampB)" />
		<rect x={537} y={0} width={6} height={210} fill="#140804" />
		<path d="M 470 270 L 610 270 L 580 210 L 500 210 Z" fill="#140804" />
		<ellipse cx={540} cy={272} rx={52} ry={12} fill="#ffd98a" />
		<rect x={0} y={FLOOR} width={W} height={H - FLOOR} fill="#1a0c06" />
		<rect x={0} y={FLOOR} width={W} height={4} fill="#c77a3a" opacity={0.6} />
	</svg>
);

const CtaScene: React.FC<{t: number}> = ({t}) => (
	<svg width={W} height={H} style={{position: 'absolute'}}>
		<defs>
			<radialGradient id="ctaG" cx="0.5" cy="0.38" r="0.8">
				<stop offset="0" stopColor="#6a2a14" />
				<stop offset="0.6" stopColor="#2a1008" />
				<stop offset="1" stopColor="#140604" />
			</radialGradient>
		</defs>
		<rect width={W} height={H} fill="url(#ctaG)" />
		{Array.from({length: 26}, (_, i) => {
			const r = rng(100 + i);
			const x = r() * W;
			const y = ((r() * H - (t - T.cta) * (40 + r() * 60)) % H + H) % H;
			return <circle key={i} cx={x} cy={y} r={2 + r() * 4} fill="#ffe2a8" opacity={0.25 + r() * 0.3} />;
		})}
	</svg>
);

// ---------- card auriu (ca în finance) ----------
const Card: React.FC<{label: string; value: React.ReactNode; color?: string; size?: number}> = ({label, value, color = GOLD, size = 80}) => (
	<div
		style={{
			background: 'rgba(14,10,6,.86)',
			border: `4px solid ${color === RED ? 'rgba(255,90,79,.9)' : color === '#fff' ? 'rgba(255,255,255,.55)' : 'rgba(245,197,66,.8)'}`,
			borderRadius: 28,
			padding: '14px 44px 10px',
			boxShadow: '0 12px 40px rgba(0,0,0,.45)',
			textAlign: 'center',
			minWidth: 500,
		}}
	>
		<div style={{fontFamily: MONT, fontWeight: 800, fontSize: 30, letterSpacing: 7, color: 'rgba(255,255,255,.78)'}}>{label}</div>
		<div style={{fontFamily: ANTON, fontSize: size, lineHeight: 1.12, ...goldText(color)}}>{value}</div>
	</div>
);
const Chip: React.FC<{text: string}> = ({text}) => (
	<div style={{background: 'rgba(14,10,6,.86)', border: '3px solid rgba(245,197,66,.8)', borderRadius: 16, padding: '4px 16px', fontFamily: MONT, fontWeight: 900, fontSize: 26, letterSpacing: 3, color: GOLD, whiteSpace: 'nowrap'}}>{text}</div>
);

// ---------- poziționare ----------
const Place: React.FC<{x: number; y: number; s?: number; o?: number; r?: number; children: React.ReactNode; anchor?: 'center' | 'bottom'}> = ({x, y, s = 1, o = 1, r = 0, children, anchor = 'center'}) =>
	s <= 0.001 || o <= 0.001 ? null : (
		<div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%, ${anchor === 'bottom' ? '-100%' : '-50%'}) scale(${s}) rotate(${r}deg)`, transformOrigin: anchor === 'bottom' ? '50% 100%' : '50% 50%', opacity: o}}>
			{children}
		</div>
	);

// ---------- marioneta: poze și emoții pe timeline ----------
const POSES: [number, Pose][] = [
	[0, 'idle'], [T.betty, 'up'], [T.betty + 0.9, 'idle'], [T.cine, 'shrug'], [T.ch1 - 0.2, 'idle'],
	[T.noua, 'point'], [T.doi + 0.5, 'idle'], [T.bettycom, 'point'], [T.dar1 - 0.2, 'idle'], [T.moderne, 'think'], [T.oras, 'shrug'],
	[T.ch2, 'idle'], [T.schimbat, 'point'], [T.linia + 0.8, 'idle'], [T.sai, 'up'], [T.paine - 0.3, 'idle'],
	[T.regula, 'think'], [T.care, 'shrug'], [T.ch3 + 0.3, 'idle'], [T.grane, 'point'], [T.iar - 0.2, 'idle'],
	[T.secara, 'point'], [T.urata2 - 0.1, 'idle'], [T.nu, 'up'], [T.cta, 'wave'],
];
const BROWS: [number, number, number][] = [
	[T.betty, T.betty + 1.1, 1], [T.cine, T.ch1, 1], [T.moderne, T.oras, -0.7], [T.oras, T.ch2, 1],
	[T.regula, T.care, -0.7], [T.care, T.ch3, 1], [T.iar, T.secara, 1], [T.urata2, T.nu, -0.6], [T.nu, T.cta, 0.8],
];
const BLINKS = (() => {
	const r = rng(9);
	const out: number[] = [];
	for (let x = 1.2; x < END; x += 2.2 + r() * 2.2) out.push(x);
	return out;
})();

function puppetState(t: number, frame: number) {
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

// ---------- SFX ----------
const SFX: [number, string, number][] = [
	[0.02, 'whoosh', 0.35], [0.25, 'pop', 0.4], [T.galati, 'pop', 0.4], [T.galati + 1.3, 'pop', 0.35], [T.betty, 'pop', 0.5], [T.betty + 0.02, 'chime', 0.25], [T.cine, 'pop', 0.4],
	[T.ch1 - 0.25, 'whoosh_wide', 0.45], [T.ch1 + 0.1, 'click', 0.5], [T.ch1 + 0.3, 'pop', 0.35],
	[T.noua - 0.6, 'page', 0.35], [T.noua - 0.25, 'page', 0.35], [T.noua + 0.1, 'page', 0.35], [T.doi, 'chime', 0.3],
	[T.bettycom, 'pop', 0.45], [T.bettycom + 0.05, 'chime', 0.22], [T.moderne, 'whoosh', 0.35], [T.oras, 'pop', 0.4],
	[T.ch2 - 0.25, 'whoosh_wide', 0.45], [T.ch2 + 0.05, 'click', 0.5], [T.schimbat, 'switch', 0.5], [T.linia, 'whoosh', 0.3],
	[T.sai, 'pop', 0.45], [T.sai + 0.15, 'coin', 0.3], [T.paine, 'pop', 0.4], [T.cozonac, 'pop', 0.4], [T.amandine, 'pop', 0.4],
	[T.eclere, 'pop', 0.4], [T.savarine, 'pop', 0.4], [T.dar2, 'whoosh', 0.3], [T.regula + 0.22, 'stamp', 0.6], [T.care, 'pop', 0.4],
	[T.ch3 - 0.25, 'whoosh_wide', 0.45], [T.ch3 + 0.05, 'click', 0.5], [T.grane, 'pop', 0.4], [T.coapte, 'pop', 0.4],
	[T.iar, 'whoosh', 0.3], [T.secara, 'pop', 0.4], [T.cartofi, 'pop', 0.4], [T.urata2 + 0.2, 'stamp', 0.55], [T.nu + 0.2, 'stamp', 0.55],
	[T.nu + 0.3, 'chime', 0.3], [T.cta - 0.25, 'whoosh_wide', 0.5], [T.cta + 0.3, 'pop', 0.45], [T.cta + 0.6, 'whoosh', 0.35],
	[T.cta + 1.0, 'pop', 0.3], [T.cta + 1.15, 'pop', 0.3], [T.cta + 1.3, 'pop', 0.3], [T.cta + 1.45, 'pop', 0.3], [T.cta + 1.8, 'chime', 0.35],
];

// ---------- subtitrare ----------
const CAPW: Wd[] = (() => {
	const out: Wd[] = [];
	for (let i = 0; i < words.length; i++) {
		const n = norm(words[i].w);
		if (n === 'o' && words[i + 1] && norm(words[i + 1].w) === 'mie') {
			let j = i;
			while (j < words.length && norm(words[j].w) !== 'doi') j++;
			out.push({w: '1992,', start: words[i].start, end: words[j].end});
			i = j;
			continue;
		}
		out.push(n === 'șaizeci' ? {...words[i], w: '60'} : words[i]);
	}
	return out;
})();
const CHUNKS = (() => {
	const out: {words: Wd[]; start: number; end: number}[] = [];
	let cur: Wd[] = [];
	const flush = () => {
		if (cur.length) out.push({words: cur, start: cur[0].start, end: cur[cur.length - 1].end});
		cur = [];
	};
	for (const w of CAPW) {
		cur.push(w);
		const punct = /[.,!?:;”]$/.test(w.w);
		if ((punct && cur.length >= 2) || cur.length >= 5 || /[.!?]”?$/.test(w.w)) flush();
	}
	flush();
	return out;
})();

// ---------- compoziția ----------
export const Betty: React.FC<{music?: string; musicVol?: number}> = ({music, musicVol = 0.13}) => {
	const frame = useCurrentFrame();
	const t = frame / FPS;
	const ch = t < T.ch1 ? 0 : t < T.ch2 ? 1 : t < T.ch3 ? 2 : t < T.cta ? 3 : 4;
	const chStart = [0, T.ch1, T.ch2, T.ch3, T.cta][ch];
	const sceneIn = ch === 0 ? 1 : eio(lin(t, chStart - 0.02, chStart + 0.22));

	// cameră: push-in lent pe capitol + punch-uri pe momente
	let cam = 1 + 0.035 * lin(t, chStart, chStart + 8);
	cam += 0.05 * eio(lin(t, T.betty, T.betty + 0.25)) * (1 - eio(lin(t, T.cine + 1.0, T.ch1)));
	cam += 0.12 * eio(lin(t, T.iar, T.iar + 0.35)) * (1 - eio(lin(t, T.urata2 - 0.1, T.urata2 + 0.25)));
	const shake = (a: number) => (t >= a && t < a + 0.25 ? Math.sin((t - a) * 90) * 10 * (1 - (t - a) / 0.25) : 0);
	const sh = shake(T.regula + 0.22) + shake(T.urata2 + 0.2) + shake(T.nu + 0.2);

	// marioneta
	const ps = puppetState(t, frame);
	const heroX = ch === 1 ? lerp(540, 360, eio(lin(t, T.ch1, T.ch1 + 0.4))) : ch === 4 ? 0 : 540;
	const heroIn = 1; // primul cadru e deja plin (retenție)
	const breathe = 1 + 0.012 * Math.sin(t * 2.6);
	const hop = (a: number) => (t >= a && t < a + 0.35 ? -Math.sin(((t - a) / 0.35) * Math.PI) * 38 : 0);
	const heroY = FLOOR + hop(T.betty) + hop(T.sai) + hop(T.nu) - ps.e * 6;

	// bara de progres
	const steps = ['1992', 'FABRICA', 'REGULA'];
	const trackerIn = popS(t, T.ch1 + 0.1, 0.4) * (1 - eio(lin(t, T.cta - 0.1, T.cta + 0.2)));

	// cardurile de sus (max 2 deodată)
	const cards: {a: number; b: number; el: React.ReactNode}[] = [
		{a: T.galati, b: T.betty - 0.3, el: <Card label="UNDEVA ÎN" value="GALAȚI" />},
		{a: T.betty, b: T.ch1 - 0.2, el: <Card label="O PÂINE NUMITĂ" value="„BETTY CEA URÂTĂ”" size={70} />},
		{a: T.noua + 0.3, b: T.dar1 - 0.15, el: <Card label="ÎNFIINȚATĂ ÎN" value="1992" />},
		{a: T.bettycom, b: T.dar1 - 0.15, el: <Card label="FIRMA" value="BETTY-COM" color="#fff" />},
		{a: T.schimbat, b: T.sai - 0.15, el: <Card label="LINIA DE FABRICAȚIE" value="SCHIMBATĂ" />},
		{a: T.sai, b: T.dar2 - 0.15, el: <Card label="PRODUSE" value={`${Math.round(lerp(0, 60, eout(lin(t, T.sai, T.sai + 1.0))))}+`} size={100} />},
		{a: T.regula, b: T.ch3 - 0.2, el: <Card label="EXISTĂ O" value="REGULĂ" color={RED} />},
	];
	const shown = cards.filter((c) => t >= c.a && t < c.b + 0.25);

	// subtitrare
	const sub = t < T.cta ? CHUNKS.find((c, i) => t >= c.start - 0.05 && t < (CHUNKS[i + 1]?.start ?? c.end + 0.4)) : undefined;

	return (
		<AbsoluteFill style={{background: '#000', overflow: 'hidden'}}>
			<Audio src={staticFile('audio/voice.wav')} />
			{music ? (
				<Audio
					src={staticFile(music)}
					volume={(f) => {
						const tt = f / FPS;
						const base = tt < T.voiceEnd ? musicVol : lerp(musicVol, musicVol * 2.4, lin(tt, T.voiceEnd, T.voiceEnd + 0.6));
						return base * lin(tt, 0, 0.2) * (1 - lin(tt, END - 0.9, END));
					}}
				/>
			) : null}
			{SFX.map(([st, file, v], i) => (
				<Sequence key={i} from={Math.max(0, Math.round(st * FPS))} durationInFrames={90}>
					<Audio src={staticFile(`sfx/${file}.wav`)} volume={v} />
				</Sequence>
			))}

			<div style={{position: 'absolute', inset: 0, transform: `translate(${sh}px, 0) scale(${cam})`, transformOrigin: '50% 62%'}}>
				{/* fundalul capitolului (cu fade scurt peste cel vechi) */}
				{ch === 0 || t < T.ch1 + 0.25 ? <NightScene t={t} /> : null}
				{(ch === 1 || (ch === 2 && t < T.ch2 + 0.25)) && <div style={{position: 'absolute', inset: 0, opacity: ch === 1 ? sceneIn : 1}}><OldScene /></div>}
				{(ch === 2 || (ch === 3 && t < T.ch3 + 0.25)) && <div style={{position: 'absolute', inset: 0, opacity: ch === 2 ? sceneIn : 1}}><FactoryScene t={t} /></div>}
				{(ch === 3 || (ch === 4 && t < T.cta + 0.25)) && <div style={{position: 'absolute', inset: 0, opacity: ch === 3 ? sceneIn : 1}}><BakeryScene /></div>}
				{ch === 4 && <div style={{position: 'absolute', inset: 0, opacity: sceneIn}}><CtaScene t={t} /></div>}

				{/* ---- hook: pâinea misterioasă, apoi numele ei ---- */}
				<Place x={830} y={1180} s={vis(t, T.galati + 1.3, T.ch1 - 0.25)} r={Math.sin(t * 3) * 4}>
					<div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 8, filter: t < T.betty ? 'brightness(.35)' : 'none'}}>
						<Loaf w={260} />
						<Chip text={t < T.betty ? '???' : 'BETTY CEA URÂTĂ'} />
					</div>
				</Place>
				{t >= T.betty && t < T.betty + 0.5 ? (
					<div style={{position: 'absolute', left: 830 - 200, top: 1180 - 200, width: 400, height: 400, borderRadius: 200, border: `8px solid ${GOLD}`, opacity: 1 - lin(t, T.betty, T.betty + 0.5), transform: `scale(${0.5 + lin(t, T.betty, T.betty + 0.5)})`}} />
				) : null}

				{/* ---- capitolul 1: calendar, brutăria, fabrica întunecată ---- */}
				<Place x={790} y={1000} s={0.78 * vis(t, T.ch1 + 0.35, T.bettycom - 0.25)}>
					<Calendar year={Math.round(lerp(2026, 1992, eio(lin(t, T.ch1 + 0.7, T.doi))))} font={ANTON} mont={MONT} />
				</Place>
				<Place x={790} y={FLOOR} anchor="bottom" s={0.82 * vis(t, T.bettycom, T.moderne - 0.25)}>
					<OldShop font={ANTON} sign={eout(lin(t, T.bettycom + 0.15, T.bettycom + 0.5))} />
				</Place>
				<Place x={760} y={FLOOR} anchor="bottom" s={0.78 * vis(t, T.moderne, T.ch2 - 0.1)}>
					<div style={{position: 'relative', filter: 'brightness(.55) saturate(.6)'}}>
						<Factory lit={0} font={ANTON} w={520} />
					</div>
				</Place>
				{[0, 1, 2].map((k) => (
					<Place key={k} x={[660, 820, 960][k]} y={[880, 800, 900][k]} s={popS(t, T.moderne + 0.3 + k * 0.15)} o={1 - lin(t, T.ch2 - 0.3, T.ch2)} r={Math.sin(t * 3 + k) * 8}>
						<div style={{fontFamily: ANTON, fontSize: [110, 150, 90][k], ...goldText()}}>?</div>
					</Place>
				))}

				{/* ---- capitolul 2: fabrica se aprinde, banda, produsele, regula ---- */}
				<Place x={540} y={760} s={vis(t, T.ch2 + 0.05, T.linia + 0.35)}>
					<Factory lit={lin(t, T.schimbat, T.schimbat + 1.0)} font={ANTON} w={640} />
				</Place>
				{t > T.linia - 0.1 && t < T.ch3 + 0.3 ? (
					<div style={{position: 'absolute', left: -50, top: FLOOR - 250, transform: `translateX(${(1 - eio(lin(t, T.linia, T.linia + 0.45))) * 1200}px)`}}>
						<Belt offset={t * 220} />
						{Array.from({length: 9}, (_, i) => {
							const Pc = [Loaf, Cozonac, Amandina, Ecler, Savarina][i % 5];
							const x = (((i * 150 - t * 220) % 1350) + 1350) % 1350 - 100;
							return (
								<div key={i} style={{position: 'absolute', left: x, top: -[56, 70, 92, 44, 100][i % 5]}}>
									<Pc w={[110, 110, 80, 120, 90][i % 5]} />
								</div>
							);
						})}
					</div>
				) : null}
				{PRODUCTS.map((p, k) => {
					const tIn = [T.paine, T.cozonac, T.amandine, T.eclere, T.savarine][k];
					const pos = [[215, 690], [865, 690], [215, 960], [865, 960], [540, 820]][k];
					const s = vis(t, tIn, T.dar2 - 0.1 + k * 0.04);
					return (
						<Place key={p.key} x={pos[0]} y={pos[1]} s={s} r={Math.sin(t * 2 + k) * 3}>
							<div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6}}>
								<p.C w={p.w * 1.5} />
								<Chip text={p.label} />
							</div>
						</Place>
					);
				})}
				{(() => {
					const a = T.regula;
					const d = t - a;
					if (d < 0 || t > T.ch3 + 0.1) return null;
					const fall = Easing.in(Easing.quad)(lin(d, 0, 0.22));
					return (
						<Place x={830} y={lerp(420, 1000, fall)} s={lerp(1.4, 0.82, fall)} r={lerp(-20, -8, fall)} o={1 - lin(t, T.ch3 - 0.2, T.ch3)}>
							<RuleBook font={ANTON} />
						</Place>
					);
				})()}

				{/* ---- capitolul 3: citatul, grâul, vatra, secara, cartofii ---- */}
				{(() => {
					const o = (t >= T.ch3 ? 1 : 0) * (1 - eio(lin(t, T.iar - 0.2, T.iar + 0.1)));
					if (o <= 0) return null;
					const l1 = eout(lin(t, T.ch3, T.ch3 + 0.35));
					const l2 = eout(lin(t, T.pdoar - 0.65, T.pdoar - 0.3));
					return (
						<div style={{position: 'absolute', top: 330, width: W, display: 'flex', justifyContent: 'center', opacity: o}}>
							<div style={{background: 'rgba(14,10,6,.88)', border: '4px solid rgba(245,197,66,.85)', borderRadius: 32, padding: '18px 40px 14px', textAlign: 'center', boxShadow: '0 12px 40px rgba(0,0,0,.45)'}}>
								<div style={{fontFamily: MONT, fontWeight: 800, fontSize: 28, letterSpacing: 7, color: 'rgba(255,255,255,.78)'}}>REGULA LOR</div>
								<div style={{fontFamily: ANTON, fontSize: 78, lineHeight: 1.12, opacity: l1, transform: `translateY(${(1 - l1) * 20}px)`, ...goldText('#fff')}}>„DOAR CE-I FIRESC</div>
								<div style={{fontFamily: ANTON, fontSize: 78, lineHeight: 1.12, opacity: l2, transform: `translateY(${(1 - l2) * 20}px)`, ...goldText()}}>SĂ FIE ÎN PÂINE”</div>
							</div>
						</div>
					);
				})()}
				<Place x={200} y={FLOOR - 10} anchor="bottom" s={0.9 * vis(t, T.grane, T.iar - 0.15)}>
					<div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 4}}>
						<Wheat sway={Math.sin(t * 2.2)} />
						<Chip text="GRÂNE ROMÂNEȘTI" />
					</div>
				</Place>
				<Place x={870} y={FLOOR - 10} anchor="bottom" s={0.78 * vis(t, T.coapte, T.iar - 0.15)}>
					<div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6}}>
						<Hearth flicker={Math.sin(t * 13) * 0.5 + Math.sin(t * 7.3) * 0.5} />
						<Chip text="COAPTE PE VATRĂ" />
					</div>
				</Place>
				<Place x={215} y={1150} s={vis(t, T.secara, T.cta - 0.2)} r={Math.sin(t * 2) * 4}>
					<div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6}}>
						<Rye />
						<Chip text="SECARĂ" />
					</div>
				</Place>
				<Place x={865} y={1220} s={vis(t, T.cartofi, T.cta - 0.2)} r={Math.sin(t * 2 + 1) * 4}>
					<div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6}}>
						<Potato />
						<Chip text="CARTOFI" />
					</div>
				</Place>

				{/* marioneta */}
				{ch < 4 ? (
					<div style={{position: 'absolute', left: heroX - 280, top: heroY - 560, width: 560, height: 560, transform: `scale(${heroIn * breathe}, ${heroIn / breathe})`, transformOrigin: '50% 100%'}}>
						<Puppet s={ps} size={560} />
					</div>
				) : null}

				{/* texte plutitoare */}
				{[
					{a: T.cine + 0.1, b: T.ch1 - 0.2, x: 830, y: 760, txt: 'CINE?!'},
					{a: T.oras, b: T.ch2 - 0.1, x: 300, y: 700, txt: 'CUM?'},
					{a: T.care, b: T.ch3 - 0.1, x: 300, y: 820, txt: 'CARE?'},
					{a: T.iar + 0.15, b: T.secara - 0.1, x: 800, y: 760, txt: 'URÂTA?'},
				].map((f, i) => (
					<Place key={i} x={f.x} y={f.y - 30 * lin(t, f.a, f.b)} s={vis(t, f.a, f.b)} r={-6}>
						<div style={{fontFamily: ANTON, fontSize: 96, letterSpacing: 2, ...goldText()}}>{f.txt}</div>
					</Place>
				))}

				{/* ștampile */}
				{[
					{a: T.urata2 + 0.2, b: T.nu + 0.15, txt: 'URÂTĂ LA VEDERE', col: RED},
					{a: T.nu + 0.2, b: T.cta - 0.15, txt: 'NU ȘI LA GUST ✓', col: GOLD},
				].map((s, i) => {
					const d = t - s.a;
					if (d < 0 || t > s.b + 0.2) return null;
					const p = Easing.in(Easing.quad)(lin(d, 0, 0.2));
					const ring = lin(d, 0.2, 0.7);
					const o = p * (1 - lin(t, s.b, s.b + 0.2));
					return (
						<div key={i} style={{position: 'absolute', width: W, top: 600, display: 'flex', justifyContent: 'center'}}>
							{ring > 0 && ring < 1 ? <div style={{position: 'absolute', top: -50, width: 700, height: 240, borderRadius: 40, border: `6px solid ${s.col}`, opacity: 1 - ring, transform: `scale(${0.8 + ring})`}} /> : null}
							<div style={{transform: `rotate(-10deg) scale(${lerp(2.6, 1, p)})`, opacity: o, padding: '6px 36px', border: `10px solid ${s.col}`, borderRadius: 22, background: 'rgba(0,0,0,.4)', boxShadow: `0 0 40px ${s.col}55`, fontFamily: ANTON, fontSize: 96, letterSpacing: 4, color: s.col, whiteSpace: 'nowrap'}}>{s.txt}</div>
						</div>
					);
				})}
			</div>

			{/* bara de progres */}
			{trackerIn > 0 ? (
				<div style={{position: 'absolute', top: 236, width: W, display: 'flex', justifyContent: 'center', gap: 20, transform: `scale(${trackerIn})`}}>
					{steps.map((s, i) => {
						const active = ch - 1 === i;
						const done = ch - 1 > i;
						const pulse = active ? 1 + 0.08 * Math.sin(clamp((t - chStart) / 0.35) * Math.PI) : 1;
						return (
							<div key={s} style={{transform: `scale(${pulse})`, padding: '8px 26px', borderRadius: 40, fontFamily: MONT, fontWeight: 900, fontSize: 28, letterSpacing: 3, background: active ? GOLD : 'rgba(14,10,6,.75)', color: active ? '#2a1a04' : done ? GOLD : 'rgba(255,255,255,.6)', border: `3px solid ${active || done ? GOLD : 'rgba(255,255,255,.3)'}`, boxShadow: active ? '0 0 24px rgba(245,197,66,.6)' : 'none'}}>
								{done ? '✓ ' : ''}
								{s}
							</div>
						);
					})}
				</div>
			) : null}

			{/* carduri */}
			<div style={{position: 'absolute', top: 330, width: W, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 16}}>
				{shown.map((c, i) => {
					const s = vis(t, c.a, c.b);
					return (
						<div key={i} style={{transform: `scale(${s})`, opacity: clamp(s * 1.5)}}>
							{c.el}
						</div>
					);
				})}
			</div>

			{/* CTA */}
			{ch === 4 ? (
				<>
					<div style={{position: 'absolute', top: 250, width: W, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
						<div style={{transform: `translateY(${(1 - popS(t, T.cta + 0.25)) * -200}px)`, opacity: clamp(popS(t, T.cta + 0.25) * 2)}}>
							<Pin w={90} />
						</div>
						<div style={{fontFamily: MONT, fontWeight: 800, fontSize: 34, letterSpacing: 8, color: 'rgba(255,255,255,.8)', opacity: lin(t, T.cta + 0.3, T.cta + 0.5)}}>FABRICA E ÎN</div>
						<div style={{fontFamily: ANTON, fontSize: 130, lineHeight: 1, transform: `scale(${popS(t, T.cta + 0.35)})`, ...goldText()}}>GALAȚI</div>
					</div>
					{(() => {
						const p = eio(lin(t, T.cta + 0.45, T.cta + 1.05)); // ease in/out, fără bounce (registru: card contact)
						const rows: {k: 'pin' | 'tel' | 'web' | 'ig'; txt: string}[] = [
							{k: 'pin', txt: 'Str. Lemnari 9, Galați'},
							{k: 'tel', txt: '0755 114 040'},
							{k: 'web', txt: 'bettycom.ro'},
							{k: 'ig', txt: '@bettycom_galati'},
						];
						return (
							<div style={{position: 'absolute', top: 640, left: 110, width: 860, transform: `translateY(${(1 - p) * 700}px)`, opacity: clamp(p * 2)}}>
								<div style={{background: '#fbf3e2', borderRadius: 44, border: `8px solid ${OUT}`, boxShadow: '0 24px 60px rgba(0,0,0,.55)', padding: '34px 40px 36px', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 16}}>
									<Img src={staticFile('assets/logo.png')} style={{width: 220, height: 220, marginTop: -10, transform: `scale(${0.6 + 0.4 * eio(lin(t, T.cta + 0.7, T.cta + 1.05))})`, opacity: eio(lin(t, T.cta + 0.7, T.cta + 0.95))}} />
									{rows.map((r, i) => {
										const q = eio(lin(t, T.cta + 0.95 + i * 0.15, T.cta + 1.3 + i * 0.15));
										return (
											<div key={r.k} style={{width: '100%', display: 'flex', alignItems: 'center', gap: 22, background: '#fff', border: `4px solid ${OUT}`, borderRadius: 26, padding: '10px 22px', transform: `translateX(${(1 - q) * 120}px) scale(${0.9 + 0.1 * q})`, opacity: clamp(q * 2)}}>
												<Icon kind={r.k} />
												<div style={{fontFamily: MONT, fontWeight: 800, fontSize: r.k === 'pin' ? 40 : 46, color: OUT}}>{r.txt}</div>
											</div>
										);
									})}
									<div style={{marginTop: 8, background: '#e0483a', border: `5px solid ${OUT}`, borderRadius: 40, padding: '12px 54px', fontFamily: ANTON, fontSize: 54, letterSpacing: 3, color: '#fff', transform: `scale(${popS(t, T.cta + 1.75) * (1 + 0.04 * Math.sin(t * 6))})`}}>COMANDĂ ACUM</div>
								</div>
							</div>
						);
					})()}
					<div style={{position: 'absolute', left: 900 - 170, top: 1470, width: 340, height: 340, transform: `translateY(${(1 - popS(t, T.cta + 1.2)) * 400}px)`}}>
						<Puppet s={{...ps, to: 'wave', from: 'wave', p: 1, mouth: ps.mouth}} size={340} />
					</div>
				</>
			) : null}

			{/* subtitrare (ca în finance) */}
			{sub ? (
				<div style={{position: 'absolute', left: 170, width: 740, top: 1482, textAlign: 'center'}}>
					<div style={{display: 'inline', background: 'rgba(0,0,0,.6)', boxDecorationBreak: 'clone', WebkitBoxDecorationBreak: 'clone', padding: '6px 16px', borderRadius: 12, fontFamily: MONT, fontWeight: 800, fontSize: 46, lineHeight: 1.5, color: '#fff'}}>
						{sub.words.map((w, i, arr) => (
							<span key={i} style={{color: t >= w.start && t < w.end + 0.08 ? GOLD : '#fff'}}>
								{w.w.replace(/[„”]/g, '')}
								{i < arr.length - 1 ? ' ' : ''}
							</span>
						))}
					</div>
				</div>
			) : null}

			{/* watermark */}
			{ch < 4 ? <div style={{position: 'absolute', top: 1648, width: W, textAlign: 'center', fontFamily: MONT, fontWeight: 700, fontSize: 34, color: '#fff', opacity: 0.4, textShadow: '0 2px 6px rgba(0,0,0,.6)'}}>@bettycom_galati</div> : null}
		</AbsoluteFill>
	);
};
