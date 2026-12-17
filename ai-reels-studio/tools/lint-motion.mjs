#!/usr/bin/env node
/**
 * Manifest and source-code preflight for SHYAM.CODE-ONLY-MOTION v2.
 * No external dependencies. DOES NOT certify visual quality, audio, licensing or factual claims.
 * Usage: node tools/lint-motion.mjs production/scene-manifest.json [path-to-source-dir]
 */
import fs from 'node:fs';
import path from 'node:path';

const manifestPath = path.resolve(process.argv[2] ?? 'production/scene-manifest.json');
const sourceDir = process.argv[3] ? path.resolve(process.argv[3]) : null;
const errors = [];
const warnings = [];
const error = (where, msg) => errors.push(`${where}: ${msg}`);
const warn = (where, msg) => warnings.push(`${where}: ${msg}`);
const value = (x) => typeof x === 'string' && x.trim().length > 0;
const positiveInt = (x) => Number.isInteger(x) && x > 0;
const nonnegInt = (x) => Number.isInteger(x) && x >= 0;
const types = new Set(['real_demo','causal_diagram','before_after','editorial_type','code_walkthrough','static_evidence']);
const bannedEffects = new Set(['bounce','float','orbit','particle','pulse','glitch','zoom-punch','generic-card-slide','parallax','glow-loop','spin-text']);

if (!fs.existsSync(manifestPath)) {
  console.error(`BLOCKED: no motion manifest found at ${manifestPath}`);
  process.exit(1);
}
let data;
try { data = JSON.parse(fs.readFileSync(manifestPath, 'utf8')); }
catch (err) { console.error(`BLOCKED: invalid JSON: ${err.message}`); process.exit(1); }
if (data.rules_version !== '2.0') error('manifest','rules_version must equal "2.0"');
if (!positiveInt(data.fps) || data.fps > 120) error('manifest','fps must be an integer in 1..120');
if (!positiveInt(data.width) || !positiveInt(data.height)) error('manifest','width/height must be positive integers');
if (!Array.isArray(data.scenes) || data.scenes.length === 0) error('manifest','scenes must be a nonempty array');

const seen = new Set();
for (const [index, scene] of (Array.isArray(data.scenes) ? data.scenes : []).entries()) {
  const where = `scenes[${index}] (${scene?.id ?? 'no-id'})`;
  if (!scene || typeof scene !== 'object') { error(where,'scene must be an object'); continue; }
  if (!value(scene.id)) error(where,'id is required');
  else if (seen.has(scene.id)) error(where,`duplicate scene id ${scene.id}`);
  seen.add(scene.id);
  if (!types.has(scene.type)) error(where,`type must be one of: ${[...types].join(', ')}`);
  for (const key of ['claim','viewer_takeaway','evidence','safe_zone_profile']) {
    if (!value(scene[key])) error(where,`${key} must be a nonempty string`);
  }
  if (!positiveInt(scene.duration_frames)) error(where,'duration_frames must be positive integer');
  if (!Number.isFinite(scene.readable_hold_ms) || scene.readable_hold_ms < 0) error(where,'readable_hold_ms must be nonnegative');
  if (positiveInt(scene.duration_frames) && Number.isFinite(scene.readable_hold_ms) && positiveInt(data.fps)) {
    const durMs = 1000 * scene.duration_frames / data.fps;
    if (scene.readable_hold_ms > durMs) error(where,'readable_hold_ms exceeds scene duration');
  }
  if (scene.type !== 'static_evidence' && !value(scene.motion_justification)) {
    error(where,'motion_justification is required except for static_evidence');
  }
  if (scene.evidence === 'verified_demo' && !value(scene.source_ref)) error(where,'verified_demo must have an asset or capture source_ref');
  if (!Array.isArray(scene.events)) error(where,'events must be an array (empty is valid for static_evidence)');
  const events = Array.isArray(scene.events) ? scene.events : [];
  if (scene.type !== 'static_evidence' && events.length === 0) warn(where,'non-static scene has no explicit motion/semantic events');
  if (scene.type === 'static_evidence' && events.some((e) => e?.duration_frames > 0)) warn(where,'static_evidence contains motion; confirm semantic justification');
  const eventIds = new Set();
  let lastVisualEnd = 0;
  for (const [j, evt] of events.entries()) {
    const loc = `${where}.events[${j}]`;
    if (!evt || typeof evt !== 'object') { error(loc,'event must be an object'); continue; }
    if (!value(evt.id)) error(loc,'id is required');
    else if (eventIds.has(evt.id)) error(loc,`duplicate event id ${evt.id}`);
    eventIds.add(evt.id);
    if (!value(evt.purpose)) error(loc,'purpose must state the editorial fact/change');
    if (!value(evt.object_id)) error(loc,'object_id required for tracked event continuity');
    if (!value(evt.effect)) error(loc,'effect name required');
    if (bannedEffects.has(evt.effect)) error(loc,`banned generic effect: ${evt.effect}`);
    if (!nonnegInt(evt.start_frame) || !nonnegInt(evt.duration_frames)) error(loc,'start_frame and duration_frames must be nonnegative integers');
    if (nonnegInt(evt.start_frame) && nonnegInt(evt.duration_frames) && positiveInt(scene.duration_frames)) {
      if (evt.start_frame + evt.duration_frames > scene.duration_frames) error(loc,'event exceeds scene duration');
      if (evt.duration_frames > 0 && evt.duration_frames * 1000 / data.fps > 650 && !value(evt.long_motion_reason)) {
        warn(loc,'motion >650ms: document long_motion_reason or use a hold');
      }
      if (evt.role === 'primary' && evt.start_frame < lastVisualEnd) {
        warn(loc,'primary motion overlaps previous primary motion: validate readability');
      }
      if (evt.role === 'primary') lastVisualEnd = evt.start_frame + evt.duration_frames;
    }
    if (evt.effect === 'spring' && !value(evt.spring_justification)) error(loc,'spring must document physical interaction spring_justification');
  }
  if (index > 0 && scene.template_id && scene.template_id === data.scenes[index-1]?.template_id && scene.template_id !== 'continuity') {
    warn(where,'same template_id as previous scene; verify repetition is narratively justified');
  }
}

if (sourceDir) {
  if (!fs.existsSync(sourceDir)) error('source-scan',`directory not found: ${sourceDir}`);
  else {
    const forbidden = [
      [/\bMath\.random\s*\(/g,'unseeded Math.random()'],
      [/\bDate\.now\s*\(/g,'wall clock Date.now()'],
      [/\brequestAnimationFrame\s*\(/g,'requestAnimationFrame()'],
      [/\bsetTimeout\s*\(/g,'setTimeout()'],
      [/@keyframes\b/g,'CSS keyframes'],
    ];
    const walk = (dir) => {
      for (const entry of fs.readdirSync(dir,{withFileTypes:true})) {
        if (['node_modules','.git','dist','build'].includes(entry.name)) continue;
        const filename = path.join(dir,entry.name);
        if (entry.isDirectory()) walk(filename);
        else if (/\.(ts|tsx|js|jsx|css)$/.test(filename)) {
          const body = fs.readFileSync(filename,'utf8');
          for (const [pattern,why] of forbidden) {
            pattern.lastIndex=0;
            const match = pattern.exec(body);
            if (match) {
              const line=body.slice(0,match.index).split('\n').length;
              // This is a conservative static scan; false positives (e.g. comments) need review.
              error(`${path.relative(process.cwd(),filename)}:${line}`,`forbidden/needs-exception in render path: ${why}`);
            }
          }
        }
      }
    };
    walk(sourceDir);
  }
}
console.log(`\nSHYAM MOTION v2 PRE-FLIGHT — ${manifestPath}`);
for (const msg of warnings) console.log(`WARN: ${msg}`);
for (const msg of errors) console.error(`ERROR: ${msg}`);
console.log(`Scanned ${Array.isArray(data.scenes)?data.scenes.length:0} scenes; ${warnings.length} warnings; ${errors.length} errors.`);
console.log(errors.length ? 'BLOCKED (preflight)' : 'PREFLIGHT_PASS — NOT A CREATIVE, VIDEO, AUDIO OR PUBLICATION APPROVAL');
process.exitCode = errors.length ? 1 : 0;
