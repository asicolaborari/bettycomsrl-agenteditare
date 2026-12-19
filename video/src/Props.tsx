// Ilustrațiile Betty-Com, în stilul bibliotecii Mr. Loophole: vector flat, contur gros #1b2030, umbre simple.
import React from 'react';
import {OUT} from './Puppet';

const S = {stroke: OUT, strokeWidth: 6, strokeLinejoin: 'round' as const, strokeLinecap: 'round' as const};

// ---------- produse ----------
export const Loaf: React.FC<{w?: number}> = ({w = 170}) => (
	<svg width={w} height={w * 0.62} viewBox="0 0 200 124" style={{overflow: 'visible'}}>
		<path d="M 10 92 C 10 40 50 14 100 14 C 150 14 190 40 190 92 C 190 112 160 118 100 118 C 40 118 10 112 10 92 Z" fill="#c98035" {...S} />
		<path d="M 26 70 C 30 40 60 24 100 22" stroke="#e6a95f" strokeWidth={8} fill="none" strokeLinecap="round" />
		{[50, 92, 134].map((x) => (
			<path key={x} d={`M ${x} 56 q 14 -22 34 -26 q -4 18 -34 26 Z`} fill="#f6d9a3" {...S} strokeWidth={5} />
		))}
	</svg>
);
export const Cozonac: React.FC<{w?: number}> = ({w = 170}) => (
	<svg width={w} height={w * 0.7} viewBox="0 0 200 140" style={{overflow: 'visible'}}>
		<rect x={14} y={40} width={172} height={92} rx={26} fill="#a65a22" {...S} />
		<path d="M 20 70 C 20 26 60 14 100 14 C 140 14 180 26 180 70 Z" fill="#8a4618" {...S} />
		<path d="M 40 46 C 60 28 90 26 110 30" stroke="#c07a3c" strokeWidth={8} fill="none" strokeLinecap="round" />
		{/* felia cu spirala de nucă */}
		<circle cx={150} cy={98} r={28} fill="#f4dcae" {...S} strokeWidth={5} />
		<path d="M 150 98 m -4 0 a 4 4 0 1 1 8 0 a 9 9 0 1 1 -17 0 a 14 14 0 1 1 27 0 a 19 19 0 1 1 -36 2" stroke="#6b3a17" strokeWidth={4} fill="none" />
		{[50, 80, 110].map((x) => (
			<circle key={x} cx={x} cy={24 + (x % 3) * 3} r={4} fill="#fff6e0" />
		))}
	</svg>
);
export const Amandina: React.FC<{w?: number}> = ({w = 130}) => (
	<svg width={w} height={w * 0.95} viewBox="0 0 140 133" style={{overflow: 'visible'}}>
		<path d="M 14 46 L 70 22 L 126 46 L 126 110 L 70 128 L 14 110 Z" fill="#4a2412" {...S} />
		<path d="M 14 46 L 70 22 L 126 46 L 70 68 Z" fill="#6b3418" {...S} />
		<path d="M 14 46 L 70 68 L 70 128 L 14 110 Z" fill="#3a1b0c" {...S} />
		<path d="M 20 62 L 70 82 M 20 80 L 70 100" stroke="#e9c98f" strokeWidth={5} />
		<path d="M 70 82 L 120 62 M 70 100 L 120 80" stroke="#e9c98f" strokeWidth={5} />
		<ellipse cx={70} cy={42} rx={14} ry={7} fill="#fff4dc" {...S} strokeWidth={4} />
		<circle cx={70} cy={36} r={6} fill="#c0182a" {...S} strokeWidth={3} />
	</svg>
);
export const Ecler: React.FC<{w?: number}> = ({w = 190}) => (
	<svg width={w} height={w * 0.4} viewBox="0 0 220 88" style={{overflow: 'visible'}}>
		<rect x={10} y={22} width={200} height={58} rx={29} fill="#e0a25a" {...S} />
		<path d="M 18 40 C 18 24 30 16 46 16 L 174 16 C 190 16 202 24 202 40 C 170 48 50 48 18 40 Z" fill="#4a2412" {...S} />
		<path d="M 50 24 L 150 24" stroke="#7a4424" strokeWidth={5} strokeLinecap="round" />
		<path d="M 26 66 q 90 10 168 0" stroke="#f3cd8e" strokeWidth={6} fill="none" strokeLinecap="round" />
	</svg>
);
export const Savarina: React.FC<{w?: number}> = ({w = 150}) => (
	<svg width={w} height={w * 0.9} viewBox="0 0 160 144" style={{overflow: 'visible'}}>
		<ellipse cx={80} cy={106} rx={70} ry={30} fill="#c27a2c" {...S} />
		<path d="M 10 106 L 10 88 C 10 70 40 58 80 58 C 120 58 150 70 150 88 L 150 106" fill="#d89040" {...S} />
		<ellipse cx={80} cy={86} rx={70} ry={28} fill="#e3a250" {...S} />
		<path d="M 40 84 C 36 50 56 30 80 30 C 104 30 124 50 120 84 C 104 92 56 92 40 84 Z" fill="#fff8ea" {...S} />
		<path d="M 58 62 q 10 -16 24 -10" stroke="#e9dcc2" strokeWidth={5} fill="none" strokeLinecap="round" />
		<circle cx={80} cy={26} r={13} fill="#c0182a" {...S} strokeWidth={5} />
		<path d="M 80 14 q 6 -14 18 -16" stroke="#3a6b2a" strokeWidth={5} fill="none" strokeLinecap="round" />
	</svg>
);
export const PRODUCTS = [
	{key: 'paine', C: Loaf, w: 150, label: 'PÂINE'},
	{key: 'cozonac', C: Cozonac, w: 150, label: 'COZONAC'},
	{key: 'amandina', C: Amandina, w: 112, label: 'AMANDINE'},
	{key: 'ecler', C: Ecler, w: 160, label: 'ECLERE'},
	{key: 'savarina', C: Savarina, w: 124, label: 'SAVARINE'},
];

// ---------- calendar ----------
export const Calendar: React.FC<{year: number; font: string; mont: string}> = ({year, font, mont}) => (
	<div style={{position: 'relative', width: 360, height: 400}}>
		<svg width={360} height={400} viewBox="0 0 360 400" style={{position: 'absolute'}}>
			<rect x={10} y={30} width={340} height={360} rx={30} fill="#fbf3e2" {...S} strokeWidth={8} />
			<path d="M 10 60 Q 10 30 40 30 L 320 30 Q 350 30 350 60 L 350 120 L 10 120 Z" fill="#e0483a" {...S} strokeWidth={8} />
			{[90, 270].map((x) => (
				<rect key={x} x={x - 12} y={6} width={24} height={52} rx={12} fill="#c9ccd6" {...S} />
			))}
			<path d="M 40 340 L 320 340" stroke="#e5d8bd" strokeWidth={6} />
		</svg>
		<div style={{position: 'absolute', top: 62, width: 360, textAlign: 'center', fontFamily: mont, fontWeight: 900, fontSize: 34, letterSpacing: 8, color: '#fff'}}>ANUL</div>
		<div style={{position: 'absolute', top: 140, width: 360, textAlign: 'center', fontFamily: font, fontSize: 150, color: OUT, lineHeight: 1.2}}>{year}</div>
	</div>
);

// ---------- brutăria mică din 1992 ----------
export const OldShop: React.FC<{font: string; sign: number}> = ({font, sign}) => (
	<div style={{position: 'relative', width: 420, height: 420}}>
		<svg width={420} height={420} viewBox="0 0 420 420" style={{position: 'absolute', overflow: 'visible'}}>
			<rect x={300} y={40} width={44} height={90} fill="#8a4a2a" {...S} />
			<path d="M 20 170 L 210 40 L 400 170 Z" fill="#b5462e" {...S} strokeWidth={8} />
			<path d="M 60 150 L 210 64 L 360 150" stroke="#d2664a" strokeWidth={8} fill="none" />
			<rect x={44} y={168} width={332} height={236} fill="#f2dcb0" {...S} strokeWidth={8} />
			{/* copertina cu dungi */}
			{Array.from({length: 7}, (_, i) => (
				<path key={i} d={`M ${70 + i * 40} 250 L ${110 + i * 40} 250 L ${104 + i * 40} 282 L ${76 + i * 40} 282 Z`} fill={i % 2 ? '#fbf3e2' : '#e0483a'} {...S} strokeWidth={5} />
			))}
			{/* vitrina cu pâini */}
			<rect x={190} y={290} width={160} height={90} rx={8} fill="#ffd98a" {...S} />
			{[220, 270, 320].map((x) => (
				<ellipse key={x} cx={x} cy={350} rx={22} ry={14} fill="#c98035" {...S} strokeWidth={4} />
			))}
			<rect x={74} y={290} width={84} height={114} rx={8} fill="#7a3f1d" {...S} />
			<circle cx={142} cy={350} r={6} fill="#f5c542" />
		</svg>
		<div
			style={{
				position: 'absolute',
				left: 74,
				top: 186,
				width: 272,
				height: 54,
				borderRadius: 12,
				background: '#2a1a10',
				border: `6px solid ${OUT}`,
				display: 'flex',
				alignItems: 'center',
				justifyContent: 'center',
				fontFamily: font,
				fontSize: 40,
				letterSpacing: 4,
				color: '#f5c542',
				opacity: sign,
				textShadow: `0 0 ${18 * sign}px rgba(245,197,66,.8)`,
			}}
		>
			BETTY-COM
		</div>
	</div>
);

// ---------- fabrica ----------
export const Factory: React.FC<{lit: number; font: string; w?: number}> = ({lit, font, w = 620}) => {
	const win = (i: number) => (lit > i / 10 ? '#ffd76a' : '#2b3550');
	return (
		<div style={{position: 'relative', width: w, height: w * 0.72}}>
			<svg width={w} height={w * 0.72} viewBox="0 0 620 446" style={{position: 'absolute', overflow: 'visible'}}>
				{[430, 500].map((x) => (
					<g key={x}>
						<rect x={x} y={40} width={44} height={160} fill="#9aa3b5" {...S} />
						<rect x={x} y={62} width={44} height={16} fill="#e0483a" {...S} strokeWidth={4} />
					</g>
				))}
				{[0, 1, 2, 3, 4].map((i) => (
					<path key={i} d={`M ${30 + i * 112} 190 L ${30 + i * 112} 120 L ${142 + i * 112} 190 Z`} fill={i % 2 ? '#c94a34' : '#b03f2c'} {...S} />
				))}
				<rect x={20} y={188} width={580} height={250} fill="#e9e4d8" {...S} strokeWidth={8} />
				<rect x={20} y={200} width={580} height={46} fill="#e0483a" {...S} />
				{Array.from({length: 10}, (_, i) => (
					<rect key={i} x={46 + (i % 5) * 110} y={268 + Math.floor(i / 5) * 76} width={74} height={54} rx={6} fill={win(i)} {...S} strokeWidth={5} />
				))}
				<rect x={262} y={350} width={96} height={88} fill="#7d8599" {...S} />
				<path d="M 262 372 L 358 372 M 262 394 L 358 394 M 262 416 L 358 416" stroke="#5c6377" strokeWidth={4} />
			</svg>
			<div style={{position: 'absolute', top: (204 / 446) * w * 0.72, width: w, textAlign: 'center', fontFamily: font, fontSize: w * 0.062, letterSpacing: 10, color: '#fff'}}>BETTY</div>
		</div>
	);
};

// ---------- banda ----------
export const Belt: React.FC<{offset: number; w?: number}> = ({offset, w = 1180}) => {
	const rollers = Array.from({length: 24}, (_, i) => i);
	return (
		<svg width={w} height={150} viewBox={`0 0 ${w} 150`} style={{overflow: 'visible'}}>
			{[80, 380, 680, 980].map((x) => (
				<rect key={x} x={x} y={60} width={26} height={90} fill="#7d8599" {...S} />
			))}
			<rect x={0} y={30} width={w} height={40} rx={20} fill="#2a2f3d" {...S} />
			{rollers.map((i) => {
				const x = ((i * 52 - offset * 1.4) % (w + 52) + w + 52) % (w + 52) - 26;
				return <circle key={i} cx={x} cy={50} r={10} fill="#9aa3b5" stroke={OUT} strokeWidth={4} />;
			})}
			<rect x={0} y={18} width={w} height={14} rx={7} fill="#f5c542" {...S} strokeWidth={4} />
		</svg>
	);
};

// ---------- cartea cu regula ----------
export const RuleBook: React.FC<{font: string}> = ({font}) => (
	<div style={{position: 'relative', width: 300, height: 360}}>
		<svg width={300} height={360} viewBox="0 0 300 360" style={{position: 'absolute', overflow: 'visible'}}>
			<rect x={40} y={20} width={230} height={320} rx={18} fill="#fbf3e2" {...S} strokeWidth={8} />
			<rect x={20} y={10} width={240} height={320} rx={18} fill="#b8322a" {...S} strokeWidth={8} />
			<rect x={20} y={10} width={36} height={320} rx={12} fill="#8e231d" {...S} strokeWidth={6} />
			<rect x={80} y={60} width={150} height={4} fill="#f5c542" />
			<rect x={80} y={170} width={150} height={4} fill="#f5c542" />
			{/* lacăt */}
			<path d="M 120 236 L 120 214 C 120 190 190 190 190 214 L 190 236" stroke={OUT} strokeWidth={18} fill="none" />
			<path d="M 120 236 L 120 214 C 120 190 190 190 190 214 L 190 236" stroke="#c9ccd6" strokeWidth={8} fill="none" />
			<rect x={102} y={232} width={106} height={80} rx={14} fill="#f5c542" {...S} />
			<circle cx={155} cy={265} r={10} fill={OUT} />
			<rect x={150} y={268} width={10} height={24} rx={4} fill={OUT} />
		</svg>
		<div style={{position: 'absolute', top: 76, left: 56, width: 200, textAlign: 'center', fontFamily: font, fontSize: 46, lineHeight: 1.05, color: '#f5c542'}}>
			REGULA
			<br />
			NR. 1
		</div>
	</div>
);

// ---------- grâu, vatră, secară, cartof ----------
export const Wheat: React.FC<{sway: number}> = ({sway}) => (
	<svg width={260} height={380} viewBox="0 0 260 380" style={{overflow: 'visible'}}>
		{[-28, -14, 0, 14, 28].map((a, i) => (
			<g key={i} transform={`rotate(${a + sway * (i % 2 ? 3 : -3)} 130 300)`}>
				<path d="M 130 300 L 130 90" stroke="#b9862e" strokeWidth={12} strokeLinecap="round" />
				<path d="M 130 300 L 130 90" stroke={OUT} strokeWidth={18} strokeLinecap="round" opacity={0} />
				{Array.from({length: 6}, (_, k) => (
					<g key={k}>
						<ellipse cx={116} cy={100 + k * 24} rx={12} ry={20} transform={`rotate(-28 116 ${100 + k * 24})`} fill="#f0b443" stroke={OUT} strokeWidth={5} />
						<ellipse cx={144} cy={100 + k * 24} rx={12} ry={20} transform={`rotate(28 144 ${100 + k * 24})`} fill="#e3a232" stroke={OUT} strokeWidth={5} />
					</g>
				))}
				<ellipse cx={130} cy={78} rx={10} ry={20} fill="#f6c45a" stroke={OUT} strokeWidth={5} />
			</g>
		))}
		<rect x={96} y={252} width={68} height={30} rx={10} fill="#e0483a" {...S} />
	</svg>
);
export const Hearth: React.FC<{flicker: number}> = ({flicker}) => (
	<svg width={380} height={330} viewBox="0 0 380 330" style={{overflow: 'visible'}}>
		<rect x={150} y={10} width={60} height={80} fill="#9a4a2c" {...S} />
		<path d="M 20 300 L 20 170 C 20 70 100 40 190 40 C 280 40 360 70 360 170 L 360 300 Z" fill="#c4553a" {...S} strokeWidth={8} />
		{Array.from({length: 5}, (_, r) =>
			Array.from({length: 6}, (_, c) => <rect key={`${r}${c}`} x={36 + c * 52 + (r % 2) * 26} y={120 + r * 34} width={40} height={20} rx={4} fill="#ad4630" opacity={0.7} />),
		)}
		<path d="M 90 300 L 90 210 C 90 160 130 136 190 136 C 250 136 290 160 290 210 L 290 300 Z" fill="#2a1410" {...S} />
		<path d={`M 120 300 C 120 ${250 - flicker * 14} 150 ${236 - flicker * 10} 165 ${206 - flicker * 18} C 176 ${240 - flicker * 6} 186 ${232 + flicker * 6} 196 ${196 + flicker * 10} C 210 ${236} 236 ${244 - flicker * 10} 240 ${214 + flicker * 12} C 262 250 266 280 262 300 Z`} fill="#ff8a1f" {...S} strokeWidth={5} />
		<path d={`M 150 300 C 150 ${270 - flicker * 8} 170 ${258 - flicker * 6} 182 ${236 - flicker * 10} C 196 260 220 ${262 - flicker * 6} 230 300 Z`} fill="#ffd14a" />
		{[140, 190, 240].map((x) => (
			<ellipse key={x} cx={x} cy={296} rx={26} ry={13} fill="#c98035" {...S} strokeWidth={4} />
		))}
		<rect x={10} y={296} width={360} height={26} rx={8} fill="#8a3a26" {...S} />
	</svg>
);
export const Rye: React.FC = () => (
	<svg width={120} height={260} viewBox="0 0 120 260" style={{overflow: 'visible'}}>
		<path d="M 60 250 L 60 70" stroke="#9c7a3a" strokeWidth={10} strokeLinecap="round" />
		{Array.from({length: 7}, (_, k) => (
			<g key={k}>
				<ellipse cx={47} cy={70 + k * 22} rx={10} ry={17} transform={`rotate(-30 47 ${70 + k * 22})`} fill="#a98a52" stroke={OUT} strokeWidth={5} />
				<ellipse cx={73} cy={70 + k * 22} rx={10} ry={17} transform={`rotate(30 73 ${70 + k * 22})`} fill="#967846" stroke={OUT} strokeWidth={5} />
				<path d={`M 40 ${60 + k * 22} L 14 ${30 + k * 22} M 80 ${60 + k * 22} L 106 ${30 + k * 22}`} stroke="#c9b07a" strokeWidth={3} />
			</g>
		))}
	</svg>
);
export const Potato: React.FC = () => (
	<svg width={170} height={130} viewBox="0 0 170 130" style={{overflow: 'visible'}}>
		<path d="M 20 70 C 14 30 60 10 100 16 C 150 22 166 56 152 88 C 138 120 80 126 50 112 C 30 102 22 88 20 70 Z" fill="#d9a75e" {...S} strokeWidth={7} />
		{[[60, 50], [110, 44], [96, 86], [130, 76], [52, 90]].map(([x, y], i) => (
			<ellipse key={i} cx={x} cy={y} rx={5} ry={3} fill="#9a6a2e" />
		))}
		<path d="M 40 50 q 20 -24 52 -26" stroke="#f0cd90" strokeWidth={7} fill="none" strokeLinecap="round" />
	</svg>
);
export const Pin: React.FC<{w?: number}> = ({w = 120}) => (
	<svg width={w} height={w * 1.4} viewBox="0 0 120 168" style={{overflow: 'visible'}}>
		<path d="M 60 162 C 40 120 10 96 10 60 C 10 30 32 8 60 8 C 88 8 110 30 110 60 C 110 96 80 120 60 162 Z" fill="#e0483a" {...S} strokeWidth={8} />
		<circle cx={60} cy={58} r={22} fill="#fbf3e2" {...S} />
	</svg>
);

// ---------- iconițe pentru card ----------
export const Icon: React.FC<{kind: 'pin' | 'tel' | 'web' | 'ig'}> = ({kind}) => (
	<svg width={64} height={64} viewBox="0 0 64 64">
		<circle cx={32} cy={32} r={30} fill="#e0483a" />
		{kind === 'pin' ? <path d="M 32 50 C 26 40 18 34 18 26 C 18 18 24 12 32 12 C 40 12 46 18 46 26 C 46 34 38 40 32 50 Z M 32 20 a 6 6 0 1 0 0.1 0 Z" fill="#fff" fillRule="evenodd" /> : null}
		{kind === 'tel' ? <path d="M 22 14 L 29 14 L 32 23 L 27 27 C 29 33 32 36 37 38 L 41 33 L 50 36 L 50 43 C 50 47 47 50 43 50 C 30 49 15 34 14 21 C 14 17 17 14 22 14 Z" fill="#fff" /> : null}
		{kind === 'web' ? (
			<g fill="none" stroke="#fff" strokeWidth={4}>
				<circle cx={32} cy={32} r={16} />
				<ellipse cx={32} cy={32} rx={7} ry={16} />
				<path d="M 16 32 L 48 32" />
			</g>
		) : null}
		{kind === 'ig' ? (
			<g fill="none" stroke="#fff" strokeWidth={4}>
				<rect x={16} y={16} width={32} height={32} rx={9} />
				<circle cx={32} cy={32} r={7} />
				<circle cx={41.5} cy={22.5} r={1.5} fill="#fff" />
			</g>
		) : null}
	</svg>
);
