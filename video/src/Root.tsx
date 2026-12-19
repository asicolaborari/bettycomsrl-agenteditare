import React from 'react';
import {Composition} from 'remotion';
import {Betty, END, FPS} from './Betty';

export const Root: React.FC = () => (
	<Composition id="Betty" component={Betty} durationInFrames={Math.round(END * FPS)} fps={FPS} width={1080} height={1920} defaultProps={{music: undefined as string | undefined, musicVol: 0.13}} />
);
