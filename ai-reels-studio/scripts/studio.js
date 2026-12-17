#!/usr/bin/env node

import { execSync } from 'child_process';
import fs from 'fs';
import path from 'path';

console.log('🎬 AI Reels Studio - Environment Audit\n');

const checks = [
  { name: 'Node.js', cmd: 'node --version', required: true },
  { name: 'npm', cmd: 'npm --version', required: true },
  { name: 'FFmpeg', cmd: 'ffmpeg -version', required: true },
  { name: 'FFprobe', cmd: 'ffprobe -version', required: true },
  { name: 'Python', cmd: 'python --version', required: true },
  { name: 'Motion Canvas', cmd: 'node -e "import(\'@motion-canvas/vite-plugin\').then(()=>console.log(\'Vite editor available\'))"', required: true },
  { name: 'Playwright', cmd: 'node -e "import(\'playwright\')"', required: true },
];

const results = [];

for (const check of checks) {
  try {
    const output = execSync(check.cmd, { encoding: 'utf-8', stdio: ['pipe', 'pipe', 'ignore'] });
    const version = output.split('\n')[0].trim();
    results.push({ ...check, status: '✅', version });
  } catch {
    results.push({ ...check, status: check.required ? '❌' : '⚠️', version: 'NOT FOUND' });
  }
}

// GPU Check
try {
  const gpuOutput = execSync('nvidia-smi --query-gpu=name,memory.total --format=csv,noheader', { encoding: 'utf-8' });
  results.push({ name: 'GPU', status: '✅', version: gpuOutput.trim(), required: false });
} catch {
  results.push({ name: 'GPU', status: '⚠️', version: 'No NVIDIA GPU detected', required: false });
}

// Check project structure
const projectDirs = [
  'src/avatar', 'src/components', 'src/scenes', 'src/templates', 'src/audio', 'src/rendering',
  'brand/avatar', 'brand/fonts', 'brand/graphics',
  'content/research', 'content/scripts', 'content/storyboards',
  'assets/music', 'assets/sfx', 'assets/icons',
  'output/drafts', 'output/renders', 'output/thumbnails', 'output/captions',
  'reference', 'scripts',
];

console.log('\n📁 Project Structure:');
for (const dir of projectDirs) {
  const fullPath = path.join(process.cwd(), dir);
  const exists = fs.existsSync(fullPath);
  console.log(`  ${exists ? '✅' : '❌'} ${dir}`);
}

// Check reference video
const refVideo = path.join(process.cwd(), 'reference/reference_reel.mp4');
const refExists = fs.existsSync(refVideo);
console.log(`\n📹 Reference Video: ${refExists ? '✅' : '❌'} reference/reference_reel.mp4`);
if (refExists) {
  const stats = fs.statSync(refVideo);
  console.log(`   Size: ${(stats.size / 1024 / 1024).toFixed(2)} MB`);
}

// Check brand kit
const brandKit = path.join(process.cwd(), 'brand/brand-kit.json');
const brandExists = fs.existsSync(brandKit);
console.log(`🎨 Brand Kit: ${brandExists ? '✅' : '❌'} brand/brand-kit.json`);

// Print results table
console.log('\n🔧 Dependencies:');
console.log('┌──────────────────┬────────┬────────────────────────────────────┐');
console.log('│ Component        │ Status │ Version                            │');
console.log('├──────────────────┼────────┼────────────────────────────────────┤');
for (const r of results) {
  const name = r.name.padEnd(18);
  const status = r.status.padEnd(6);
  const version = r.version.substring(0, 38).padEnd(38);
  console.log(`│ ${name} │ ${status} │ ${version} │`);
}
console.log('└──────────────────┴────────┴────────────────────────────────────┘');

// Summary
const missing = results.filter(r => r.required && r.status === '❌').length;
const optional = results.filter(r => !r.required && r.status !== '✅').length;

console.log('\n📋 Summary:');
if (missing === 0) {
  console.log('  ✅ All required dependencies installed');
} else {
  console.log(`  ❌ ${missing} required dependencies missing`);
  process.exitCode = 1;
}
if (optional > 0) {
  console.log(`  ⚠️ ${optional} optional dependencies missing`);
}

console.log('\n🚀 Next Steps:');
if (missing > 0) {
  console.log('  1. Install missing required dependencies');
  console.log('  2. Run: npm install');
  console.log('  3. Run: npm run dev (to start Motion Canvas editor)');
} else {
  console.log('  1. Run: npm install');
  console.log('  2. Run: npm run dev (to start Motion Canvas editor)');
  console.log('  3. Run: npm run reel -- --topic "Your AI Topic" (to create a draft)');
}
