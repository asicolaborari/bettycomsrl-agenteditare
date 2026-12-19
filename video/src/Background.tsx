// Fundalul clipului: galben de brutărie, cu iconițe de pâine (ton pe ton) care plutesc în diagonală și se leagănă.
import React from 'react';

const W = 1080;
const H = 1920;
export const FLOOR = 1462;
const ICON = '#eba51c';

// iconițe flat, un singur ton, desenate în cutia 0..100
const ICONS: React.ReactNode[] = [
	// pâine rotundă cu crestături
	<g key="paine">
		<path d="M 8 66 C 8 34 30 18 50 18 C 70 18 92 34 92 66 C 92 80 76 84 50 84 C 24 84 8 80 8 66 Z" />
		<path d="M 30 46 l 10 -12 M 46 42 l 10 -12 M 62 46 l 10 -12" stroke="#ffc93c" strokeWidth={6} strokeLinecap="round" />
	</g>,
	// baghetă
	<g key="bagheta" transform="rotate(-30 50 50)">
		<rect x={4} y={36} width={92} height={28} rx={14} />
		<path d="M 22 44 l 8 10 M 40 44 l 8 10 M 58 44 l 8 10 M 76 44 l 8 10" stroke="#ffc93c" strokeWidth={5} strokeLinecap="round" />
	</g>,
	// croissant
	<g key="corn">
		<path d="M 10 62 C 14 34 34 22 50 22 C 66 22 86 34 90 62 C 82 66 74 60 70 54 C 66 64 58 68 50 68 C 42 68 34 64 30 54 C 26 60 18 66 10 62 Z" />
		<path d="M 40 30 l 4 30 M 60 30 l -4 30" stroke="#ffc93c" strokeWidth={5} strokeLinecap="round" />
	</g>,
	// covrig
	<g key="covrig">
		<path d="M 50 86 C 20 86 8 66 14 46 C 20 26 40 22 50 40 C 60 22 80 26 86 46 C 92 66 80 86 50 86 Z M 50 72 C 64 72 74 64 72 52 C 70 42 60 44 54 54 L 50 60 L 46 54 C 40 44 30 42 28 52 C 26 64 36 72 50 72 Z" fillRule="evenodd" />
	</g>,
	// spic de grâu
	<g key="spic">
		<rect x={47} y={40} width={6} height={56} rx={3} />
		{[0, 1, 2, 3].map((k) => (
			<g key={k}>
				<ellipse cx={40} cy={22 + k * 14} rx={7} ry={11} transform={`rotate(-30 40 ${22 + k * 14})`} />
				<ellipse cx={60} cy={22 + k * 14} rx={7} ry={11} transform={`rotate(30 60 ${22 + k * 14})`} />
			</g>
		))}
		<ellipse cx={50} cy={12} rx={6} ry={11} />
	</g>,
	// brioșă / cozonac
	<g key="briosa">
		<path d="M 22 54 L 30 90 L 70 90 L 78 54 Z" />
		<path d="M 16 56 C 10 40 26 22 42 28 C 46 14 66 14 70 28 C 84 24 94 42 84 56 Z" />
		<path d="M 38 62 l 2 22 M 50 62 l 0 22 M 62 62 l -2 22" stroke="#ffc93c" strokeWidth={4} strokeLinecap="round" />
	</g>,
];

const STEP = 210;
const COLS = Math.ceil(W / STEP) + 2;
const ROWS = Math.ceil(H / STEP) + 2;

export const BreadBackground: React.FC<{t: number; chStart: number}> = ({t, chStart}) => {
	const dx = (t * 38) % STEP;
	const dy = (t * 26) % STEP;
	// la fiecare capitol iconițele fac un mic „pop”
	const k = Math.min(1, Math.max(0, (t - chStart) / 0.45));
	const chPop = chStart > 0 ? 1 + 0.25 * Math.sin(k * Math.PI) : 1;
	const cells: React.ReactNode[] = [];
	for (let r = -1; r < ROWS; r++)
		for (let c = -1; c < COLS; c++) {
			const i = ((r * 7 + c * 3) % ICONS.length + ICONS.length) % ICONS.length;
			const x = c * STEP + (r % 2 ? STEP / 2 : 0) + dx;
			const y = r * STEP - dy;
			const rot = ((r * 31 + c * 17) % 40) - 20 + Math.sin(t * 1.4 + r + c * 0.7) * 12;
			const s = (0.95 + 0.08 * Math.sin(t * 2 + r * 1.3 + c)) * chPop;
			cells.push(
				<g key={`${r}_${c}`} transform={`translate(${x} ${y}) rotate(${rot}) scale(${s * 0.95}) translate(-50 -50)`}>
					{ICONS[i]}
				</g>,
			);
		}
	return (
		<svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
			<defs>
				<radialGradient id="glowY" cx="0.5" cy="0.55" r="0.65">
					<stop offset="0" stopColor="#ffe17a" />
					<stop offset="0.6" stopColor="#ffc93c" />
					<stop offset="1" stopColor="#f6b52a" />
				</radialGradient>
				<linearGradient id="floorY" x1="0" y1="0" x2="0" y2="1">
					<stop offset="0" stopColor="#f0a024" />
					<stop offset="1" stopColor="#d9861a" />
				</linearGradient>
			</defs>
			<rect width={W} height={H} fill="url(#glowY)" />
			<g fill={ICON} opacity={0.75}>{cells}</g>
			<rect x={0} y={FLOOR} width={W} height={H - FLOOR} fill="url(#floorY)" />
			<rect x={0} y={FLOOR} width={W} height={8} fill="#1b2030" opacity={0.85} />
		</svg>
	);
};
