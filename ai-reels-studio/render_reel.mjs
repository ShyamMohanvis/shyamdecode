import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';

const script = fileURLToPath(new URL('./scripts/render.js', import.meta.url));
const output = fileURLToPath(new URL('./output/renders/test_reel.mp4', import.meta.url));
const {status, error} = spawnSync(process.execPath, [
  script, '--scene', 'reel', '--end-frame', '299', '--output', output,
  ...process.argv.slice(2),
], {stdio: 'inherit'});
if (error) console.error(error.message);
process.exitCode = status ?? 1;
