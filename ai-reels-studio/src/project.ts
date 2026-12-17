/// <reference types="@motion-canvas/core/project" />

import { makeProject } from '@motion-canvas/core';

import template from './scenes/template?scene';
import reel from './scenes/reel?scene';
import googleOrchestratorDemo from './scenes/googleOrchestratorDemo?scene';

const availableScenes = { template, reel, googleOrchestratorDemo };
const requestedScene = import.meta.env.VITE_RENDER_SCENE;
const selectedScene = requestedScene
  ? Object.entries(availableScenes).find(([name]) => name === requestedScene)?.[1]
  : undefined;

if (requestedScene && !selectedScene) {
  throw new Error(`Unknown scene "${requestedScene}". Available scenes: ${Object.keys(availableScenes).join(', ')}`);
}

export default makeProject({
  name: import.meta.env.VITE_RENDER_NAME || 'AI Reels Studio',
  scenes: selectedScene ? [selectedScene] : Object.values(availableScenes),
  variables: import.meta.env.VITE_RENDER_STORYBOARD
    ? {storyboard: JSON.parse(import.meta.env.VITE_RENDER_STORYBOARD)}
    : {},
  plugins: ['@motion-canvas/ffmpeg/lib/client'],
});
