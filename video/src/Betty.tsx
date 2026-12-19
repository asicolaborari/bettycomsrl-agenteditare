// Betty-Com – reel 9:16 în stilul Mr. Loophole (skill-reels-finance): personaj central, carduri aurii,
// progress tracker, ilustrații vector pe cuvinte, subtitrare cu cuvântul curent în galben.
import React from 'react';
import {AbsoluteFill, Audio, Easing, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame} from 'remotion';
import {loadFont as loadAnton} from '@remotion/google-fonts/Anton';
import {loadFont as loadMont} from '@remotion/google-fonts/Montserrat';
import {BLINKS, BROWS, END, FPS, POSES, T, Wd, at, clamp, eio, eout, lerp, lin, norm, puppetState, rng, words} from './timeline';
import {OUT} from './Puppet';
import {BreadBackground} from './Background';
import {Amandina, Belt, Calendar, Cozonac, Ecler, Factory, Hearth, Icon, Loaf, OldShop, Pin, Potato, PRODUCTS, RuleBook, Rye, Savarina, Wheat} from './Props';

const {fontFamily: ANTON} = loadAnton('normal', {subsets: ['latin', 'latin-ext']});
const {fontFamily: MONT} = loadMont('normal', {weights: ['700', '800', '900'], subsets: ['latin', 'latin-ext']});

const W = 1080;
const H = 1920;
const FLOOR = 1462;
const GOLD = '#f5c542';
const RED = '#ff5a4f';

// ---------- utilitare ----------
export {END, FPS};
// pop cu overshoot (0 → 1.1 → 1), ca în biblioteca finance
const popS = (t: number, t0: number, d = 0.38) => {
	if (t < t0) return 0;
	const x = (t - t0) / d;
	if (x >= 1) return 1;
	return x < 0.6 ? eout(x / 0.6) * 1.1 : 1.1 - 0.1 * eio((x - 0.6) / 0.4);
};
// fereastră de vizibilitate cu ieșire: intră la a, iese la b
const vis = (t: number, a: number, b: number, dOut = 0.22) => (t < a ? 0 : t > b ? 1 - eio(lin(t, b, b + dOut)) : popS(t, a));
const INK = '#1b2030';
const BRED = '#e0483a';
// text „sticker” pe fundalul galben: alb, contur închis, umbră plină dedesubt
const outline = (r: number, c = INK) => Array.from({length: 16}, (_, i) => `${(Math.cos((i / 16) * Math.PI * 2) * r).toFixed(1)}px ${(Math.sin((i / 16) * Math.PI * 2) * r).toFixed(1)}px 0 ${c}`).join(',');
const popText = (fill = '#fff', r = 6): React.CSSProperties => ({color: fill, textShadow: `${outline(r)}, 0 ${r + 6}px 0 ${INK}`});
// ---------- card auriu (ca în finance) ----------
const Card: React.FC<{label: string; value: React.ReactNode; color?: string; size?: number}> = ({label, value, color = INK, size = 80}) => {
	const hot = color === RED; // card roșu, pentru momentele de tensiune
	return (
		<div style={{background: hot ? BRED : '#fffaf0', border: `6px solid ${INK}`, borderRadius: 30, padding: '12px 46px 8px', boxShadow: `0 10px 0 ${INK}`, textAlign: 'center', minWidth: 500}}>
			<div style={{fontFamily: MONT, fontWeight: 900, fontSize: 30, letterSpacing: 6, color: hot ? 'rgba(255,255,255,.9)' : BRED}}>{label}</div>
			<div style={{fontFamily: ANTON, fontSize: size, lineHeight: 1.12, color: hot ? '#fff' : color === BRED ? BRED : INK}}>{value}</div>
		</div>
	);
};
const Chip: React.FC<{text: string}> = ({text}) => (
	<div style={{background: '#fffaf0', border: `4px solid ${INK}`, borderRadius: 16, padding: '4px 16px', fontFamily: MONT, fontWeight: 900, fontSize: 26, letterSpacing: 3, color: INK, whiteSpace: 'nowrap', boxShadow: `0 5px 0 ${INK}`}}>{text}</div>
);

// ---------- 3D din Blender ----------
// produsele (blender/props3d.py), decupate pe conținut
const P3: React.FC<{k: string; w: number; style?: React.CSSProperties}> = ({k, w, style}) => (
	<Img src={staticFile(`props3d/${k}.png`)} style={{width: w, display: 'block', filter: 'drop-shadow(0 16px 14px rgba(0,0,0,.45))', ...style}} />
);
// Urâta 3D (blender/urata3d.py): un PNG transparent pe cadru, 900×820, picioarele la (427.7, 669.9) – vezi public/urata3d/foot.json
const U_W = 900, U_H = 820, U_FX = 427.7, U_FY = 669.9;
const Urata3D: React.FC<{frame: number; x: number; y: number; s: number}> = ({frame, x, y, s}) => (
	<div style={{position: 'absolute', left: x - U_FX * s, top: y - U_FY * s, width: U_W * s, height: U_H * s}}>
		<div style={{position: 'absolute', left: U_FX * s - 190 * s, top: U_FY * s - 26 * s, width: 380 * s, height: 52 * s, borderRadius: '50%', background: 'radial-gradient(closest-side, rgba(0,0,0,.55), rgba(0,0,0,0))'}} />
		<Img src={staticFile(`urata3d/${String(Math.min(frame, 1289)).padStart(4, '0')}.png`)} style={{position: 'absolute', left: 0, top: 0, width: '100%', height: '100%'}} />
	</div>
);

// ---------- poziționare ----------
const Place: React.FC<{x: number; y: number; s?: number; o?: number; r?: number; children: React.ReactNode; anchor?: 'center' | 'bottom'}> = ({x, y, s = 1, o = 1, r = 0, children, anchor = 'center'}) =>
	s <= 0.001 || o <= 0.001 ? null : (
		<div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%, ${anchor === 'bottom' ? '-100%' : '-50%'}) scale(${s}) rotate(${r}deg)`, transformOrigin: anchor === 'bottom' ? '50% 100%' : '50% 50%', opacity: o}}>
			{children}
		</div>
	);

// ---------- SFX ----------
const SFX: [number, string, number][] = [
	[0.02, 'whoosh', 0.35], [0.25, 'pop', 0.4], [T.galati, 'pop', 0.4], [T.galati + 1.3, 'pop', 0.35], [T.betty, 'pop', 0.5], [T.betty + 0.02, 'chime', 0.25], [T.cine, 'pop', 0.4],
	[T.ch1 - 0.25, 'whoosh_wide', 0.45], [T.ch1 + 0.1, 'click', 0.5], [T.ch1 + 0.3, 'pop', 0.35],
	[T.noua - 0.6, 'page', 0.35], [T.noua - 0.25, 'page', 0.35], [T.noua + 0.1, 'page', 0.35], [T.doi, 'chime', 0.3],
	[T.bettycom, 'pop', 0.45], [T.bettycom + 0.05, 'chime', 0.3], [T.bettycom + 0.2, 'coin', 0.25], [T.bettycom + 0.45, 'pop', 0.3], [T.moderne, 'whoosh', 0.35], [T.oras, 'pop', 0.4],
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

	// cameră: push-in lent pe capitol + punch-uri pe momente
	let cam = 1 + 0.03 * (0.5 - 0.5 * Math.cos((t / 14) * Math.PI * 2)); // push lent continuu, fără salt la capitol
	cam += 0.05 * eio(lin(t, T.betty, T.betty + 0.25)) * (1 - eio(lin(t, T.cine + 1.0, T.ch1)));
	cam += 0.12 * eio(lin(t, T.iar, T.iar + 0.35)) * (1 - eio(lin(t, T.urata2 - 0.1, T.urata2 + 0.25)));
	const shake = (a: number) => (t >= a && t < a + 0.25 ? Math.sin((t - a) * 90) * 10 * (1 - (t - a) / 0.25) : 0);
	const sh = shake(T.regula + 0.22) + shake(T.urata2 + 0.2) + shake(T.nu + 0.2);

	// marioneta
	const ps = puppetState(t, frame);
	const heroX = ch === 4 ? 0 : 540 - 180 * eio(lin(t, T.ch1, T.ch1 + 0.4)) * (1 - eio(lin(t, T.ch2 - 0.15, T.ch2 + 0.65))) - 40 * eio(lin(t, T.bettycom - 0.25, T.bettycom + 0.1)) * (1 - eio(lin(t, T.moderne - 0.3, T.moderne))); // alunecă, fără salt între capitole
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
		{a: T.noua + 0.3, b: T.bettycom - 0.2, el: <Card label="ÎNFIINȚATĂ ÎN" value="1992" />},
		{a: T.bettycom + 0.05, b: T.dar1 - 0.15, el: <Card label="SE DESCHIDE" value="BETTY-COM" size={96} />},
		{a: T.schimbat, b: T.sai - 0.15, el: <Card label="LINIA DE FABRICAȚIE" value="SCHIMBATĂ" />},
		{a: T.sai, b: T.dar2 - 0.15, el: <Card label="PRODUSE" color={BRED} value={`${Math.round(lerp(0, 60, eout(lin(t, T.sai, T.sai + 1.0))))}+`} size={100} />},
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

			{/* fundalul: același pe tot clipul, nu se mișcă odată cu camera */}
			<BreadBackground t={t} />
			<div style={{position: 'absolute', inset: 0, transform: `translate(${sh}px, 0) scale(${cam})`, transformOrigin: '50% 62%'}}>

				{/* ---- hook: pâinea misterioasă, apoi numele ei ---- */}
				<Place x={830} y={780} s={vis(t, T.galati + 1.3, T.ch1 - 0.25)} r={Math.sin(t * 3) * 4}>
					<div style={{display: 'flex', flexDirection: 'column-reverse', alignItems: 'center', gap: 12}}>
						{/* poza produsului de pe bettycom.ro, într-un card sticker; ascunsă („???”) până la nume */}
						<div style={{position: 'relative', width: 270, height: 420, background: '#fff', border: `6px solid ${INK}`, borderRadius: 26, boxShadow: `0 10px 0 ${INK}`, overflow: 'hidden'}}>
							<Img src={staticFile('assets/urata_produs.jpg')} style={{position: 'absolute', left: 0, top: 0, width: '100%', height: '100%', objectFit: 'cover', filter: `brightness(${lerp(0.12, 1, eout(lin(t, T.betty - 0.05, T.betty + 0.2)))}) blur(${lerp(6, 0, eout(lin(t, T.betty - 0.05, T.betty + 0.2)))}px)`}} />
							{t < T.betty + 0.2 ? (
								<div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: ANTON, fontSize: 150, opacity: 1 - lin(t, T.betty - 0.05, T.betty + 0.15), ...popText('#fff', 6)}}>?</div>
							) : null}
						</div>
						<Chip text={t < T.betty ? '???' : 'BETTY CEA URÂTĂ'} />
					</div>
				</Place>
				{t >= T.betty && t < T.betty + 0.5 ? (
					<div style={{position: 'absolute', left: 830 - 200, top: 810 - 200, width: 400, height: 400, borderRadius: 200, border: `8px solid #fff`, opacity: 1 - lin(t, T.betty, T.betty + 0.5), transform: `scale(${0.5 + lin(t, T.betty, T.betty + 0.5)})`}} />
				) : null}

				{/* ---- capitolul 1: calendar, brutăria, fabrica întunecată ---- */}
				<Place x={790} y={1000} s={0.78 * vis(t, T.ch1 + 0.35, T.bettycom - 0.25)}>
					<Calendar year={Math.round(lerp(2026, 1992, eio(lin(t, T.ch1 + 0.7, T.doi))))} font={ANTON} mont={MONT} />
				</Place>
				{/* deschiderea brutăriei: raze aurii în spate, firma se aprinde, scântei, „DESCHIS” pe ușă */}
				{(() => {
					const sv = vis(t, T.bettycom, T.moderne - 0.25);
					if (sv <= 0) return null;
					const sx = 700, sy = FLOOR - 230;
					return (
						<div style={{position: 'absolute', left: 0, top: 0, width: W, height: FLOOR, overflow: 'hidden'}}><div style={{position: 'absolute', left: sx - 520, top: sy - 520, width: 1040, height: 1040, borderRadius: '50%', opacity: 0.55 * clamp(sv), transform: `rotate(${t * 14}deg) scale(${0.6 + 0.4 * eout(lin(t, T.bettycom, T.bettycom + 0.5))})`, background: 'repeating-conic-gradient(rgba(255,255,255,.8) 0deg 9deg, rgba(255,255,255,0) 9deg 24deg)', WebkitMaskImage: 'radial-gradient(closest-side, #000 25%, transparent 100%)', maskImage: 'radial-gradient(closest-side, #000 25%, transparent 100%)'}} /></div>
					);
				})()}
				<Place x={700} y={FLOOR} anchor="bottom" s={0.9 * vis(t, T.bettycom, T.moderne - 0.25)}>
					<OldShop font={ANTON} sign={eout(lin(t, T.bettycom + 0.15, T.bettycom + 0.5))} />
				</Place>
				{(() => {
					const d = t - (T.bettycom + 0.2);
					if (d < 0 || d > 0.9 || t > T.moderne - 0.25) return null;
					const r = rng(77);
					return Array.from({length: 16}, (_, i) => {
						const a = (i / 16) * Math.PI * 2 + r() * 0.3;
						const dist = eout(clamp(d / 0.9)) * (160 + r() * 140);
						const sz = 14 + r() * 14;
						return (
							<div key={i} style={{position: 'absolute', left: 700 + Math.cos(a) * dist * 1.2 - sz / 2, top: FLOOR - 190 + Math.sin(a) * dist - sz / 2, width: sz, height: sz, background: '#fff', opacity: 1 - lin(d, 0.55, 0.9), transform: `rotate(${45 + d * 300}deg)`, border: `3px solid ${INK}`, borderRadius: 3}} />
						);
					});
				})()}
				<Place x={700 - 210 * 0.9 + 116 * 0.9} y={FLOOR - 420 * 0.9 + 312 * 0.9} s={vis(t, T.bettycom + 0.45, T.moderne - 0.25)} r={Math.sin((t - T.bettycom) * 7) * 10 * Math.exp(-(t - T.bettycom) * 1.2)} anchor="center">
					<div style={{background: '#fbf3e2', border: `4px solid ${OUT}`, borderRadius: 8, padding: '2px 10px', fontFamily: MONT, fontWeight: 900, fontSize: 20, letterSpacing: 2, color: '#2f8a3a'}}>DESCHIS</div>
				</Place>
				<Place x={760} y={FLOOR} anchor="bottom" s={0.78 * vis(t, T.moderne, T.ch2 - 0.1)}>
					<div style={{position: 'relative', filter: 'brightness(.55) saturate(.6)'}}>
						<Factory lit={0} font={ANTON} w={520} />
					</div>
				</Place>
				{[0, 1, 2].map((k) => (
					<Place key={k} x={[660, 820, 960][k]} y={[880, 800, 900][k]} s={popS(t, T.moderne + 0.3 + k * 0.15)} o={1 - lin(t, T.ch2 - 0.3, T.ch2)} r={Math.sin(t * 3 + k) * 8}>
						<div style={{fontFamily: ANTON, fontSize: [110, 150, 90][k], ...popText('#fff', 5)}}>?</div>
					</Place>
				))}

				{/* ---- capitolul 2: fabrica se aprinde, banda, produsele, regula ---- */}
				<Place x={540} y={760} s={vis(t, T.ch2 + 0.05, T.linia + 0.35)}>
					<Factory lit={lin(t, T.schimbat, T.schimbat + 1.0)} font={ANTON} w={640} />
				</Place>
				{t > T.linia - 0.1 && t < T.ch3 + 0.8 ? (
					<div style={{position: 'absolute', left: -50, top: FLOOR - 250, transform: `translateX(${(1 - eio(lin(t, T.linia, T.linia + 0.45))) * 1200 - eio(lin(t, T.ch3 - 0.15, T.ch3 + 0.7)) * 1250}px)`, opacity: 1 - lin(t, T.ch3 + 0.45, T.ch3 + 0.7)}}>
						<Belt offset={t * 220} />
						{Array.from({length: 9}, (_, i) => {
							const k = ['paine', 'cozonac', 'amandina', 'ecler', 'savarina'][i % 5];
							const x = (((i * 150 - t * 220) % 1350) + 1350) % 1350 - 100;
							return (
								<div key={i} style={{position: 'absolute', left: x, top: 26, transform: 'translateY(-100%)'}}>
									<P3 k={k} w={[150, 130, 72, 160, 110][i % 5]} />
								</div>
							);
						})}
					</div>
				) : null}
				{PRODUCTS.map((p, k) => {
					const tIn = [T.paine, T.cozonac, T.amandine, T.eclere, T.savarine][k];
					const pos = [[200, 670], [540, 670], [880, 670], [200, 965], [880, 965]][k]; // 3 sus, 2 jos (mijlocul de jos e capul Urâtei)
					const s = vis(t, tIn, T.dar2 - 0.1 + k * 0.04);
					return (
						<Place key={p.key} x={pos[0]} y={pos[1]} s={s} r={Math.sin(t * 2 + k) * 3}>
							<div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6}}>
								{/* poza reală a produsului de pe bettycom.ro, card sticker */}
								<div style={{width: 200, height: 200, background: '#fff', border: `6px solid ${INK}`, borderRadius: 22, boxShadow: `0 8px 0 ${INK}`, overflow: 'hidden'}}>
									<Img src={staticFile(`assets/prod_${p.key}.jpg`)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
								</div>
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
							<div style={{background: '#fffaf0', border: `6px solid ${INK}`, borderRadius: 32, padding: '16px 40px 12px', textAlign: 'center', boxShadow: `0 10px 0 ${INK}`}}>
								<div style={{fontFamily: MONT, fontWeight: 800, fontSize: 28, letterSpacing: 7, color: BRED}}>REGULA LOR</div>
								<div style={{fontFamily: ANTON, fontSize: 78, lineHeight: 1.12, opacity: l1, transform: `translateY(${(1 - l1) * 20}px)`, color: INK}}>„DOAR CE-I FIRESC</div>
								<div style={{fontFamily: ANTON, fontSize: 78, lineHeight: 1.12, opacity: l2, transform: `translateY(${(1 - l2) * 20}px)`, color: BRED}}>SĂ FIE ÎN PÂINE”</div>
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
				<Place x={880} y={1040} s={vis(t, T.cartofi, T.cta - 0.2)} r={Math.sin(t * 2 + 1) * 4}>
					<div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6}}>
						<P3 k="cartof" w={200} />
						<Chip text="CARTOFI" />
					</div>
				</Place>

				{/* marioneta */}
				{ch < 4 ? (
					<div style={{position: 'absolute', inset: 0, transform: `scale(${heroIn})`}}><Urata3D frame={frame} x={heroX} y={heroY - 20} s={0.9} /></div>
				) : null}

				{/* texte plutitoare */}
				{[
					{a: T.cine + 0.1, b: T.ch1 - 0.2, x: 290, y: 760, txt: 'CINE?!'},
					{a: T.oras, b: T.ch2 - 0.1, x: 300, y: 700, txt: 'CUM?'},
					{a: T.care, b: T.ch3 - 0.1, x: 300, y: 820, txt: 'CARE?'},
					{a: T.iar + 0.15, b: T.secara - 0.1, x: 800, y: 760, txt: 'URÂTA?'},
				].map((f, i) => (
					<Place key={i} x={f.x} y={f.y - 30 * lin(t, f.a, f.b)} s={vis(t, f.a, f.b)} r={-6}>
						<div style={{fontFamily: ANTON, fontSize: 96, letterSpacing: 2, ...popText()}}>{f.txt}</div>
					</Place>
				))}

				{/* ștampile */}
				{[
					{a: T.urata2 + 0.2, b: T.nu + 0.15, txt: 'URÂTĂ LA VEDERE', col: RED},
					{a: T.nu + 0.2, b: T.cta - 0.15, txt: 'NU ȘI LA GUST ✓', col: '#2f8a3a'},
				].map((s, i) => {
					const d = t - s.a;
					if (d < 0 || t > s.b + 0.2) return null;
					const p = Easing.in(Easing.quad)(lin(d, 0, 0.2));
					const ring = lin(d, 0.2, 0.7);
					const o = p * (1 - lin(t, s.b, s.b + 0.2));
					return (
						<div key={i} style={{position: 'absolute', width: W, top: 600, display: 'flex', justifyContent: 'center'}}>
							{ring > 0 && ring < 1 ? <div style={{position: 'absolute', top: -50, width: 700, height: 240, borderRadius: 40, border: `6px solid ${s.col}`, opacity: 1 - ring, transform: `scale(${0.8 + ring})`}} /> : null}
							<div style={{transform: `rotate(-10deg) scale(${lerp(2.6, 1, p)})`, opacity: o, padding: '6px 36px', border: `10px solid ${s.col}`, borderRadius: 22, background: '#fffaf0', boxShadow: `0 10px 0 ${INK}`, fontFamily: ANTON, fontSize: 96, letterSpacing: 4, color: s.col, whiteSpace: 'nowrap'}}>{s.txt}</div>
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
							<div key={s} style={{transform: `scale(${pulse})`, padding: '8px 26px', borderRadius: 40, fontFamily: MONT, fontWeight: 900, fontSize: 28, letterSpacing: 3, background: active ? BRED : done ? INK : '#fffaf0', color: active ? '#fff' : done ? '#ffd34d' : 'rgba(27,32,48,.7)', border: `4px solid ${INK}`, boxShadow: `0 5px 0 ${INK}`}}>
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
						<div style={{fontFamily: MONT, fontWeight: 800, fontSize: 34, letterSpacing: 8, color: INK, opacity: lin(t, T.cta + 0.3, T.cta + 0.5)}}>FABRICA E ÎN</div>
						<div style={{fontFamily: ANTON, fontSize: 130, lineHeight: 1.1, transform: `scale(${popS(t, T.cta + 0.35)})`, ...popText('#fff', 7)}}>GALAȚI</div>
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
					<div style={{position: 'absolute', inset: 0, transform: `translateY(${(1 - popS(t, T.cta + 1.2)) * 400}px)`}}><Urata3D frame={frame} x={905} y={1835} s={0.5} /></div>
				</>
			) : null}

			{/* subtitrare (ca în finance) */}
			{sub ? (
				<div style={{position: 'absolute', left: 170, width: 740, top: 1482, textAlign: 'center'}}>
					<div style={{display: 'inline', background: 'rgba(27,32,48,.92)', boxDecorationBreak: 'clone', WebkitBoxDecorationBreak: 'clone', padding: '6px 16px', borderRadius: 12, fontFamily: MONT, fontWeight: 800, fontSize: 46, lineHeight: 1.5, color: '#fff'}}>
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
			{ch < 4 ? <div style={{position: 'absolute', top: 1648, width: W, textAlign: 'center', fontFamily: MONT, fontWeight: 700, fontSize: 34, color: INK, opacity: 0.55}}>@bettycom_galati</div> : null}
		</AbsoluteFill>
	);
};
