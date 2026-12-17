import { execFileSync, spawnSync } from 'child_process';
import { randomUUID } from 'crypto';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import brandKit from '@brand/brand-kit.json';

const outputConfig = brandKit.output;
const projectRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');

export interface RenderOptions {
  scene: string;
  outputPath: string;
  width?: number;
  height?: number;
  fps?: number;
  startFrame?: number;
  endFrame?: number;
  quality?: 'draft' | 'preview' | 'production';
  format?: 'mp4' | 'webm' | 'gif';
  codec?: string;
  crf?: number;
  preset?: string;
  pixFmt?: string;
}

export interface RenderResult {
  success: boolean;
  outputPath: string;
  duration: number;
  fileSize: number;
  error?: string;
}

export interface VideoInfo {
  width: number;
  height: number;
  fps: number;
  duration: number;
  codec: string;
  bitrate: number;
  format: string;
}

export class VideoRenderer {
  private ffmpegPath: string;
  private ffprobePath: string;
  private renderScriptPath: string;

  constructor() {
    this.ffmpegPath = 'ffmpeg';
    this.ffprobePath = 'ffprobe';
    this.renderScriptPath = path.join(projectRoot, 'scripts', 'render.js');
  }

  async checkDependencies(): Promise<{ ffmpeg: boolean; motionCanvas: boolean }> {
    const ffmpeg = spawnSync(this.ffmpegPath, ['-version'], { stdio: 'ignore' }).status === 0;
    const motionCanvas = spawnSync(process.execPath, [this.renderScriptPath, '--help'], {
      cwd: projectRoot,
      stdio: 'ignore',
    }).status === 0;
    return { ffmpeg, motionCanvas };
  }

  async renderScene(options: RenderOptions): Promise<RenderResult> {
    const {
      scene,
      outputPath,
      width = outputConfig.video.width,
      height = outputConfig.video.height,
      fps = outputConfig.video.fps,
      startFrame = 0,
      endFrame,
      quality = 'production',
      format = 'mp4',
      codec = outputConfig.video.codec,
      crf = outputConfig.video.crf,
      preset = outputConfig.video.preset,
      pixFmt = outputConfig.video.pixFmt,
    } = options;

    const outputDir = path.dirname(outputPath);
    if (!fs.existsSync(outputDir)) {
      fs.mkdirSync(outputDir, { recursive: true });
    }

    const qualitySettings = {
      draft: { crf: 28, preset: 'ultrafast', scale: 0.5 },
      preview: { crf: 23, preset: 'fast', scale: 0.75 },
      production: { crf, preset, scale: 1 },
    };

    const settings = qualitySettings[quality];
    const renderWidth = Math.round(width * settings.scale);
    const renderHeight = Math.round(height * settings.scale);
    const outputExtension = path.extname(outputPath).toLowerCase();
    const expectedExtension = `.${format}`;
    if (outputExtension !== expectedExtension) {
      return {
        success: false,
        outputPath,
        duration: 0,
        fileSize: 0,
        error: `Output extension must be ${expectedExtension} for ${format} format.`,
      };
    }

    const sourcePath = path.join(
      outputDir,
      `.${path.basename(outputPath, outputExtension)}-${randomUUID()}.mp4`,
    );
    try {
      console.log(`Rendering scene: ${scene}...`);
      const renderArgs = [
        this.renderScriptPath,
        '--scene', scene,
        '--output', sourcePath,
        '--width', renderWidth.toString(),
        '--height', renderHeight.toString(),
        '--fps', fps.toString(),
        '--quality', 'production',
      ];
      if (endFrame !== undefined) {
        renderArgs.push('--end-frame', endFrame.toString());
      }
      if (startFrame > 0) {
        renderArgs.push('--start-frame', startFrame.toString());
      }
      execFileSync(process.execPath, renderArgs, { stdio: 'inherit', cwd: projectRoot });

      const ffmpegArgs = ['-i', sourcePath];
      if (format === 'mp4') {
        ffmpegArgs.push(
          '-c:v', codec,
          '-crf', settings.crf.toString(),
          '-preset', settings.preset,
          '-pix_fmt', pixFmt,
          '-c:a', 'aac',
          '-b:a', outputConfig.audio.bitrate,
          '-ar', outputConfig.audio.sampleRate.toString(),
          '-ac', outputConfig.audio.channels.toString(),
          '-movflags', '+faststart',
        );
      } else if (format === 'webm') {
        ffmpegArgs.push(
          '-c:v', codec === outputConfig.video.codec ? 'libvpx-vp9' : codec,
          '-crf', settings.crf.toString(),
          '-b:v', '0',
          '-c:a', 'libopus',
        );
      } else {
        ffmpegArgs.push(
          '-filter_complex',
          `[0:v]fps=15,scale=${renderWidth}:-1:flags=lanczos,split[s0][s1];[s0]palettegen[p];[s1][p]paletteuse`,
          '-an',
        );
      }
      ffmpegArgs.push('-y', outputPath);
      execFileSync(this.ffmpegPath, ffmpegArgs, { stdio: 'pipe' });

      const stats = fs.statSync(outputPath);
      const info = await this.getVideoInfo(outputPath);

      return {
        success: true,
        outputPath,
        duration: info.duration,
        fileSize: stats.size,
      };
    } catch (error) {
      return {
        success: false,
        outputPath,
        duration: 0,
        fileSize: 0,
        error: error instanceof Error ? error.message : String(error),
      };
    } finally {
      fs.rmSync(sourcePath, { force: true });
    }
  }

  async getVideoInfo(videoPath: string): Promise<VideoInfo> {
    const output = execFileSync(this.ffprobePath, [
      '-v', 'error',
      '-select_streams', 'v:0',
      '-show_entries', 'stream=width,height,r_frame_rate,codec_name,bit_rate',
      '-of', 'csv=p=0',
      videoPath,
    ], { encoding: 'utf-8' }).trim();
    if (!output) {
      throw new Error(`No video stream found in ${videoPath}.`);
    }
    const [width, height, fpsStr, codec, bitrate] = output.split(',');

    const durationOutput = execFileSync(this.ffprobePath, [
      '-v', 'error',
      '-show_entries', 'format=duration',
      '-of', 'csv=p=0',
      videoPath,
    ], { encoding: 'utf-8' }).trim();
    const duration = parseFloat(durationOutput);

    const [num, den] = fpsStr.split('/').map(Number);
    const fps = den ? num / den : 30;

    return {
      width: parseInt(width),
      height: parseInt(height),
      fps,
      duration,
      codec,
      bitrate: parseInt(bitrate) || 0,
      format: path.extname(videoPath).slice(1),
    };
  }

  async validateOutput(videoPath: string): Promise<{ valid: boolean; issues: string[] }> {
    const issues: string[] = [];

    if (!fs.existsSync(videoPath)) {
      return { valid: false, issues: ['File does not exist'] };
    }

    const stats = fs.statSync(videoPath);
    if (stats.size === 0) {
      return { valid: false, issues: ['File is empty'] };
    }

    try {
      const info = await this.getVideoInfo(videoPath);

      if (info.width !== outputConfig.video.width || info.height !== outputConfig.video.height) {
        issues.push(`Wrong dimensions: ${info.width}x${info.height} (expected ${outputConfig.video.width}x${outputConfig.video.height})`);
      }

      if (Math.abs(info.fps - outputConfig.video.fps) > 1) {
        issues.push(`Wrong FPS: ${info.fps} (expected ${outputConfig.video.fps})`);
      }

      if (info.duration < 1) {
        issues.push(`Video too short: ${info.duration}s`);
      }

      // Check for audio
      const audioOutput = execFileSync(this.ffprobePath, [
        '-v', 'error',
        '-select_streams', 'a:0',
        '-show_entries', 'stream=codec_name',
        '-of', 'csv=p=0',
        videoPath,
      ], { encoding: 'utf-8', stdio: ['pipe', 'pipe', 'ignore'] }).trim();
      if (!audioOutput) {
        issues.push('No audio stream found');
      }
    } catch (error) {
      issues.push(`Validation error: ${error instanceof Error ? error.message : String(error)}`);
    }

    return { valid: issues.length === 0, issues };
  }

  async createThumbnail(videoPath: string, outputPath: string, time = '00:00:01'): Promise<string> {
    execFileSync(this.ffmpegPath, ['-ss', time, '-i', videoPath, '-frames:v', '1',
      '-vf', `scale=${outputConfig.thumbnail.width}:${outputConfig.thumbnail.height}`,
      '-y', outputPath], {stdio: 'pipe'});
    return outputPath;
  }

  async createContactSheet(videoPath: string, outputPath: string, cols = 4, rows = 3): Promise<string> {
    const info = await this.getVideoInfo(videoPath);
    execFileSync(this.ffmpegPath, ['-i', videoPath, '-vf',
      `fps=${cols * rows / info.duration},scale=270:480,tile=${cols}x${rows}`,
      '-frames:v', '1', '-update', '1', '-y', outputPath], {stdio: 'pipe'});
    return outputPath;
  }

  async extractAudio(videoPath: string, outputPath: string): Promise<string> {
    execFileSync(this.ffmpegPath, ['-i', videoPath, '-map', '0:a:0',
      '-vn', '-y', outputPath], {stdio: 'pipe'});
    return outputPath;
  }

  async combineVideoAudio(videoPath: string, audioPath: string, outputPath: string): Promise<string> {
    execFileSync(this.ffmpegPath, ['-i', videoPath, '-i', audioPath,
      '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'aac',
      '-b:a', String(outputConfig.audio.bitrate), '-af', 'apad', '-shortest',
      '-y', outputPath], {stdio: 'pipe'});
    return outputPath;
  }
}

export const videoRenderer = new VideoRenderer();
