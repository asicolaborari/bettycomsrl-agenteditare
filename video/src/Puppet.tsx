// „Urâta” – marioneta-pâine (pâinea Betty cea Urâtă: secară și cartofi), vector flat cu contur gros.
// Părți separate: corp, crestături, ochi (clipesc, se uită), sprâncene, gură (după energia vocii), brațe pe poze.
import React from 'react';

export const OUT = '#1b2030';
export type Pose = 'idle' | 'shrug' | 'point' | 'wave' | 'up' | 'think';

// pozițiile mâinilor (în viewBox 400×520), pentru fiecare poză: [stânga, dreapta]
const HANDS: Record<Pose, [[number, number], [number, number]]> = {
	idle: [[22, 410], [378, 410]],
	shrug: [[-10, 250], [410, 250]],
	point: [[22, 410], [455, 300]],
	wave: [[22, 410], [420, 170]],
	up: [[-5, 150], [405, 150]],
	think: [[22, 410], [255, 395]],
};
const ELBOW: Record<Pose, [[number, number], [number, number]]> = {
	idle: [[18, 365], [382, 365]],
	shrug: [[-20, 330], [420, 330]],
	point: [[18, 365], [420, 330]],
	wave: [[18, 365], [430, 270]],
	up: [[-25, 250], [425, 250]],
	think: [[18, 365], [330, 430]],
};

export type PuppetState = {
	from: Pose;
	to: Pose;
	p: number; // 0..1 tranziția între poze
	mouth: number; // 0..1 deschiderea gurii
	blink: number; // 0..1 (1 = închis)
	brow: number; // -1 încruntat … 0 … 1 mirat
	look: [number, number]; // -1..1
	wave: number; // oscilația mâinii la wave
};

const mix = (a: number, b: number, p: number) => a + (b - a) * p;
const mixPt = (a: [number, number], b: [number, number], p: number): [number, number] => [mix(a[0], b[0], p), mix(a[1], b[1], p)];

const Arm: React.FC<{sh: [number, number]; el: [number, number]; hd: [number, number]}> = ({sh, el, hd}) => (
	<g>
		<path d={`M ${sh[0]} ${sh[1]} Q ${el[0]} ${el[1]} ${hd[0]} ${hd[1]}`} fill="none" stroke={OUT} strokeWidth={30} strokeLinecap="round" />
		<path d={`M ${sh[0]} ${sh[1]} Q ${el[0]} ${el[1]} ${hd[0]} ${hd[1]}`} fill="none" stroke="#c97a35" strokeWidth={16} strokeLinecap="round" />
		<circle cx={hd[0]} cy={hd[1]} r={24} fill="#e0a05a" stroke={OUT} strokeWidth={7} />
		<path d={`M ${hd[0] - 10} ${hd[1] - 8} q 6 -6 14 -2`} stroke="#f4c98c" strokeWidth={5} fill="none" strokeLinecap="round" />
	</g>
);

export const Puppet: React.FC<{s: PuppetState; size?: number}> = ({s, size = 560}) => {
	const ph = s.p;
	let [hl, hr] = [mixPt(HANDS[s.from][0], HANDS[s.to][0], ph), mixPt(HANDS[s.from][1], HANDS[s.to][1], ph)];
	const [el, er] = [mixPt(ELBOW[s.from][0], ELBOW[s.to][0], ph), mixPt(ELBOW[s.from][1], ELBOW[s.to][1], ph)];
	if (s.to === 'wave') hr = [hr[0] + Math.sin(s.wave) * 26 * ph, hr[1] + Math.cos(s.wave) * 6 * ph];
	const eyeRy = 44 * (1 - 0.9 * s.blink);
	const browY = -s.brow * 16;
	const browTilt = s.brow < 0 ? -s.brow * 14 : 0;
	const mo = s.mouth;
	return (
		<svg width={size * (400 / 520)} height={size} viewBox="-60 0 520 520" style={{overflow: 'visible'}}>
			<defs>
				<linearGradient id="crust" x1="0" y1="0" x2="0" y2="1">
					<stop offset="0" stopColor="#e2a35c" />
					<stop offset="0.55" stopColor="#c47a37" />
					<stop offset="1" stopColor="#9a5a26" />
				</linearGradient>
				<radialGradient id="shine" cx="0.35" cy="0.25" r="0.6">
					<stop offset="0" stopColor="rgba(255,236,190,.55)" />
					<stop offset="1" stopColor="rgba(255,236,190,0)" />
				</radialGradient>
			</defs>
			{/* umbra pe podea */}
			<ellipse cx={200} cy={505} rx={150} ry={16} fill="rgba(0,0,0,.35)" />
			{/* picioare */}
			{[150, 250].map((x) => (
				<g key={x}>
					<rect x={x - 15} y={415} width={30} height={70} rx={14} fill="#c97a35" stroke={OUT} strokeWidth={7} />
					<path d={`M ${x - 32} 500 Q ${x - 32} 470 ${x} 472 Q ${x + 34} 472 ${x + 34} 500 Z`} fill="#5b3418" stroke={OUT} strokeWidth={7} strokeLinejoin="round" />
				</g>
			))}
			{/* brațul din spate (stânga) */}
			<Arm sh={[62, 330]} el={el} hd={hl} />
			{/* corpul */}
			<path d="M 40 330 C 34 180 112 92 200 92 C 288 92 366 180 360 330 C 358 410 300 440 200 440 C 100 440 42 410 40 330 Z" fill="url(#crust)" stroke={OUT} strokeWidth={8} strokeLinejoin="round" />
			<path d="M 40 330 C 34 180 112 92 200 92 C 288 92 366 180 360 330 C 358 410 300 440 200 440 C 100 440 42 410 40 330 Z" fill="url(#shine)" />
			{/* coaja crăpată, „urâtă” */}
			<path d="M 70 360 q 30 18 60 6 M 285 372 q 22 -4 40 -22 M 60 250 q 14 10 30 6" stroke="#7d4419" strokeWidth={5} fill="none" strokeLinecap="round" />
			{/* crestăturile de sus, cu miezul deschis */}
			{[
				'M 118 150 q 22 -34 58 -42 q -6 26 -58 42 Z',
				'M 178 128 q 30 -30 70 -26 q -14 26 -70 26 Z',
				'M 244 140 q 30 -18 62 -6 q -20 20 -62 6 Z',
			].map((d, i) => (
				<path key={i} d={d} fill="#f6d9a3" stroke={OUT} strokeWidth={6} strokeLinejoin="round" />
			))}
			{/* făină */}
			{[[150, 118, 7], [210, 106, 5], [262, 122, 6], [118, 170, 4], [300, 168, 5], [190, 150, 4], [235, 160, 3]].map(([x, y, r], i) => (
				<circle key={i} cx={x} cy={y} r={r} fill="#fffaf0" opacity={0.85} />
			))}
			{/* ochi */}
			{[150, 250].map((x, i) => (
				<g key={x}>
					<ellipse cx={x} cy={262} rx={38} ry={eyeRy} fill="#fff" stroke={OUT} strokeWidth={7} />
					{s.blink < 0.6 ? (
						<>
							<circle cx={x + s.look[0] * 12} cy={268 + s.look[1] * 10} r={18} fill={OUT} />
							<circle cx={x + s.look[0] * 12 + 7} cy={260 + s.look[1] * 10} r={6} fill="#fff" />
						</>
					) : null}
					{/* sprâncene */}
					<path
						d={`M ${x - 34} ${206 + browY + (i === 0 ? browTilt : -browTilt) * 0} q 34 ${-14 + (i === 0 ? browTilt : browTilt)} 68 ${i === 0 ? browTilt : -browTilt}`}
						transform={`rotate(${i === 0 ? -browTilt : browTilt} ${x} ${206 + browY})`}
						stroke={OUT}
						strokeWidth={13}
						fill="none"
						strokeLinecap="round"
					/>
				</g>
			))}
			{/* obraji */}
			<ellipse cx={100} cy={330} rx={24} ry={13} fill="#f07f6a" opacity={0.6} />
			<ellipse cx={300} cy={330} rx={24} ry={13} fill="#f07f6a" opacity={0.6} />
			{/* gura */}
			{mo < 0.08 ? (
				<path d="M 165 335 Q 200 362 235 335" stroke={OUT} strokeWidth={9} fill="none" strokeLinecap="round" />
			) : (
				<g>
					<path d={`M 160 330 Q 200 ${336 + 60 * mo} 240 330 Q 200 ${322 - 4 * mo} 160 330 Z`} fill="#5a1418" stroke={OUT} strokeWidth={8} strokeLinejoin="round" />
					<ellipse cx={200} cy={333 + 38 * mo} rx={22 * Math.min(1, mo * 1.6)} ry={9 * Math.min(1, mo * 1.6)} fill="#ec6b6b" />
				</g>
			)}
			{/* brațul din față (dreapta) */}
			<Arm sh={[338, 330]} el={er} hd={hr} />
		</svg>
	);
};
