#!/usr/bin/env node
/**
 * Editorial Motion V4 — Optimized Deterministic Chromium CDP Renderer
 *
 * Implements Section 4 optimizations atop Motionmaxxing's _cdp.mjs:
 *  - Default JPEG frame transport (`--format jpeg`) + lossless `--format png` option
 *  - Low-res draft rendering (`--draft` -> `--scale 0.5`)
 *  - Selective time-window / scene rendering (`--from S --to E`)
 *  - Atomic retry-safe writing via `.part.mp4` -> rename
 *  - Motion.selfTest() + DOM visual inspection (`inspectAt`) before/during capture
 *  - Memory & FPS performance profiling JSON (`--profile-out`)
 */

import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { launchChrome } from '../.agents/skills/motionmaxxing/scripts/_cdp.mjs';

const args = process.argv.slice(2);
if (!args.length || args.includes('-h') || args.includes('--help')) {
  console.log(`usage: node renderer.mjs <index.html> <out.mp4>
  [--fps 30] [--width 1080] [--height 1920]
  [--format jpeg|png] [--quality 92] [--draft] [--scale 1]
  [--from S] [--to E] [--audio FILE]
  [--grain 0.015] [--grain-seed 7] [--crf 18]
  [--profile-out PATH] [--inspect-out PATH] [--skip-selftest]`);
  process.exit(0);
}

const pos = [];
const opt = {};
const boolFlags = new Set(['draft', 'skip-selftest']);
for (let i = 0; i < args.length; i++) {
  const a = args[i];
  if (a.startsWith('--')) {
    const k = a.slice(2);
    if (boolFlags.has(k)) { opt[k] = true; continue; }
    if (i + 1 >= args.length) { console.error(`missing value for ${a}`); process.exit(2); }
    opt[k] = args[++i];
  } else {
    pos.push(a);
  }
}

const input = pos[0];
const output = pos[1];
if (!input || !output) {
  console.error('usage: node renderer.mjs <index.html> <out.mp4>');
  process.exit(2);
}

const fps = Number(opt.fps || 30);
const scale = opt.draft ? 0.5 : Number(opt.scale || 1);
const format = (opt.format || 'jpeg').toLowerCase() === 'png' ? 'png' : 'jpeg';
const quality = Number(opt.quality || 92);
const crf = Number(opt.crf || 18);
const grain = opt.grain !== undefined ? Number(opt.grain) : 0.014;
const grainSeed = Number(opt['grain-seed'] || 7);

const url = /^(https?|file):/i.test(input) ? input : pathToFileURL(path.resolve(input)).href;

let browser;
let ff;
const runStartMs = Date.now();
let peakRssMb = 0;
let peakJsHeapMb = 0;

function sampleMemory(extraJsHeapBytes = 0) {
  const rss = process.memoryUsage().rss / (1024 * 1024);
  if (rss > peakRssMb) peakRssMb = rss;
  const jsMb = extraJsHeapBytes / (1024 * 1024);
  if (jsMb > peakJsHeapMb) peakJsHeapMb = jsMb;
}

const PAGE_HARNESS = `(() => {
  const raf2 = () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  window.__v4Prepare = async () => {
    if (window.__ready && typeof window.__ready.then === 'function') await window.__ready;
    return true;
  };
  window.__v4Step = async (t) => {
    if (typeof window.__seek === 'function') await window.__seek(t);
    await raf2();
    return true;
  };
  return true;
})()`;

(async () => {
  fs.mkdirSync(path.dirname(path.resolve(output)), { recursive: true });
  const partOut = path.resolve(output) + `.part.${process.pid}.mp4`;

  browser = await launchChrome({ args: ['--allow-file-access-from-files'] });
  const W = Number(opt.width || 1080);
  const H = Number(opt.height || 1920);
  const page = await browser.newPage({ width: W, height: H, scale });

  const errors = [];
  page.on('Runtime.exceptionThrown', (p) => {
    errors.push(p.exceptionDetails?.exception?.description || p.exceptionDetails?.text || 'runtime exception');
  });
  page.on('Runtime.consoleAPICalled', (p) => {
    if (p.type === 'error') errors.push((p.args || []).map((a) => a.value ?? a.description ?? '').join(' '));
  });

  const loaded = await page.goto(url, { timeout: 45000 });
  if (!loaded) console.error('warn: load timed out, continuing');
  await page.eval(PAGE_HARNESS);
  await page.eval('window.__v4Prepare()', { timeout: 60000 });
  await page.setViewport(W, H, scale);

  const duration = opt.duration ? Number(opt.duration) : await page.eval('window.__duration');
  if (!(duration > 0)) throw new Error('Could not resolve video duration');

  // 1. Run pre-render Motion.selfTest (deterministic seek verification)
  let selfTestRes = { ok: true, skipped: true };
  if (!opt['skip-selftest']) {
    selfTestRes = await page.eval('window.__V4_FILM ? window.__V4_FILM.runSelfTest(8) : { ok: true, missing: true }', { timeout: 45000 });
    if (!selfTestRes.ok) {
      throw new Error('Motion.selfTest FAILED: ' + JSON.stringify(selfTestRes.mismatches?.slice(0, 3)));
    }
  }

  // 2. Multi-timestamp DOM layout/clipping/safe-zone audit
  const totalFrames = Math.ceil(duration * fps);
  const fromSec = opt.from !== undefined ? Math.max(0, Number(opt.from)) : 0;
  const toSec = opt.to !== undefined ? Math.min(duration, Number(opt.to)) : duration;
  const startF = Math.floor(fromSec * fps);
  const endF = Math.ceil(toSec * fps);

  const probeTimes = [];
  for (let i = 0; i < 9; i++) {
    probeTimes.push(Number((fromSec + ((toSec - fromSec) * i) / 8.2).toFixed(3)));
  }
  probeTimes[0] = fromSec;

  const inspectSamples = [];
  let totalInspectIssues = 0;
  for (const pt of probeTimes) {
    const rep = await page.eval(`window.__V4_FILM ? window.__V4_FILM.inspectAt(${pt}) : { issueCount: 0 }`);
    inspectSamples.push(rep);
    totalInspectIssues += Number(rep.issueCount || 0);
  }
  if (opt['inspect-out']) {
    fs.mkdirSync(path.dirname(path.resolve(opt['inspect-out'])), { recursive: true });
    fs.writeFileSync(
      opt['inspect-out'],
      JSON.stringify({ selfTest: selfTestRes, totalInspectIssues, samples: inspectSamples }, null, 2)
    );
  }

  // 3. Encode pipeline via FFmpeg
  const ffArgs = [
    '-y',
    '-f', 'image2pipe',
    '-vcodec', format === 'png' ? 'png' : 'mjpeg',
    '-framerate', String(fps),
    '-i', 'pipe:0',
  ];
  if (opt.audio) {
    if (fromSec > 0) ffArgs.push('-ss', String(fromSec));
    ffArgs.push('-i', path.resolve(opt.audio));
  }
  const vfParts = ['scale=trunc(iw/2)*2:trunc(ih/2)*2'];
  if (grain > 0) {
    const s = Math.round(grain * 100);
    vfParts.push(`noise=c0s=${s}:c0f=t+u:c0_seed=${grainSeed}`);
  }
  vfParts.push('format=yuv420p');
  ffArgs.push(
    '-vf', vfParts.join(','),
    '-t', ((endF - startF) / fps).toFixed(4),
    '-c:v', 'libx264',
    '-preset', opt.draft ? 'ultrafast' : 'medium',
    '-crf', String(crf),
    '-pix_fmt', 'yuv420p',
    '-color_range', 'tv',
    '-colorspace', 'bt709',
    '-color_primaries', 'bt709',
    '-color_trc', 'bt709',
    '-movflags', '+faststart'
  );
  if (opt.audio) {
    ffArgs.push('-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest');
  }
  ffArgs.push('-loglevel', 'error', partOut);

  ff = spawn('ffmpeg', ffArgs, { stdio: ['pipe', 'inherit', 'inherit'] });
  const ffExit = new Promise((res, rej) => {
    ff.on('error', rej);
    ff.on('exit', (code) => (code === 0 ? res() : rej(new Error(`ffmpeg exited ${code}`))));
  });

  const renderStartMs = Date.now();
  const nCapture = endF - startF;
  for (let i = 0; i < nCapture; i++) {
    const f = startF + i;
    const t = f / fps;
    await page.eval(`window.__v4Step(${t})`, { timeout: 30000 });
    const buf = await page.shot({ format, quality });
    if (!ff.stdin.write(buf)) {
      await new Promise((r) => ff.stdin.once('drain', r));
    }
    if (i % 60 === 0 || i === nCapture - 1) {
      let heapBytes = 0;
      try { heapBytes = await page.eval('(performance.memory && performance.memory.usedJSHeapSize) || 0'); } catch {}
      sampleMemory(heapBytes);
      const elSec = ((Date.now() - renderStartMs) / 1000).toFixed(1);
      const curFps = ((i + 1) / Math.max(0.05, (Date.now() - renderStartMs) / 1000)).toFixed(2);
      process.stderr.write(`\r[V4] frame ${i + 1}/${nCapture} (${curFps} fps, ${elSec}s)`);
    }
  }
  process.stderr.write('\n');
  ff.stdin.end();
  await ffExit;

  if (errors.length) {
    throw new Error('Runtime errors during capture: ' + errors.slice(0, 3).join('; '));
  }

  // Atomic rename for retry safety
  fs.renameSync(partOut, path.resolve(output));

  const totalSec = (Date.now() - runStartMs) / 1000;
  const encodeSec = (Date.now() - renderStartMs) / 1000;
  const profile = {
    output: path.resolve(output),
    width: Math.round(W * scale),
    height: Math.round(H * scale),
    fps,
    duration_rendered_s: Number(((endF - startF) / fps).toFixed(3)),
    frames_rendered: nCapture,
    transport_format: format,
    draft_mode: !!opt.draft,
    scale,
    wall_time_s: Number(totalSec.toFixed(2)),
    capture_time_s: Number(encodeSec.toFixed(2)),
    avg_render_fps: Number((nCapture / Math.max(0.05, encodeSec)).toFixed(2)),
    peak_node_rss_mb: Number(peakRssMb.toFixed(2)),
    peak_js_heap_mb: Number(peakJsHeapMb.toFixed(2)),
    selfTest_ok: !!selfTestRes.ok,
    dom_inspect_issues: totalInspectIssues,
  };
  if (opt['profile-out']) {
    fs.mkdirSync(path.dirname(path.resolve(opt['profile-out'])), { recursive: true });
    fs.writeFileSync(opt['profile-out'], JSON.stringify(profile, null, 2));
  }
  console.log(JSON.stringify(profile, null, 2));
})().catch((err) => {
  console.error('[V4 RENDER ERROR]', err);
  process.exitCode = 1;
}).finally(async () => {
  try { await browser?.close(); } catch {}
});
