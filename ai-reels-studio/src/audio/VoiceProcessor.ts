import { execFileSync } from 'child_process';
import fs from 'fs';
import path from 'path';
import brandKit from '@brand/brand-kit.json';

const audioConfig = brandKit.audio;
const outputConfig = brandKit.output;

export interface VoiceOptions {
  text: string;
  voiceId?: string;
  language?: string;
  speed?: number;
  pitch?: number;
  outputPath: string;
}

export interface AudioMixOptions {
  voicePath: string;
  musicPath?: string;
  sfxPaths?: { path: string; time: number; volume?: number }[];
  outputPath: string;
  masterVolume?: number;
  musicVolume?: number;
  sfxVolume?: number;
}

export interface AudioInfo {
  duration: number;
  sampleRate: number;
  channels: number;
  format: string;
  bitrate: number;
}

export class VoiceProcessor {
  private kokoroPath: string;
  private ffmpegPath: string;

  constructor() {
    this.ffmpegPath = 'ffmpeg';
    this.kokoroPath = process.env.KOKORO_PATH || 'kokoro';
  }

  async checkDependencies(): Promise<{ ffmpeg: boolean; kokoro: boolean }> {
    let ffmpeg = false;
    let kokoro = false;

    try {
      execFileSync(this.ffmpegPath, ['-version'], {stdio: 'ignore'});
      ffmpeg = true;
    } catch {}

    try {
      execFileSync(this.kokoroPath, ['--version'], {stdio: 'ignore'});
      kokoro = true;
    } catch {}

    return { ffmpeg, kokoro };
  }

  async generateVoice(options: VoiceOptions): Promise<string> {
    const {
      text,
      voiceId = audioConfig.voice.voiceId,
      language = audioConfig.voice.language,
      speed = audioConfig.voice.speed,
      outputPath,
    } = options;

    const outputDir = path.dirname(outputPath);
    if (!fs.existsSync(outputDir)) {
      fs.mkdirSync(outputDir, { recursive: true });
    }

    // Using Kokoro TTS via Python
    const pythonScript = `
import json
import sys
sys.path.insert(0, sys.argv[1])
from kokoro import KPipeline
import numpy as np
import soundfile as sf

options = json.load(sys.stdin)
pipeline = KPipeline(lang_code=options["language"])
chunks = [audio for _, _, audio in pipeline(options["text"],
    voice=options["voiceId"], speed=options["speed"]) if audio is not None]
if not chunks:
    raise RuntimeError("Kokoro returned no narration")
sf.write(options["outputPath"], np.concatenate(chunks), options["sampleRate"])
`;

    try {
      execFileSync('python', ['-c', pythonScript, path.dirname(this.kokoroPath)], {
        input: JSON.stringify({text, language, voiceId, speed, outputPath,
          sampleRate: audioConfig.voice.sampleRate}),
        stdio: 'pipe',
      });
    } catch {
      console.warn('Kokoro failed, trying fallback...');
      await this.generateVoiceFallback(text, outputPath, voiceId, language, speed);
    }

    if (!fs.existsSync(outputPath)) {
      throw new Error(`Failed to generate voice audio: ${outputPath}`);
    }

    return outputPath;
  }

  private async generateVoiceFallback(
    text: string,
    outputPath: string,
    voiceId: string,
    language: string,
    speed: number
  ): Promise<void> {
    // Try using edge-tts if available
    try {
      const rate = Math.round((speed - 1) * 100);
      const voice = /^(hi|hindi)/i.test(language) ? 'hi-IN-SwaraNeural' : 'en-IN-NeerjaNeural';
      execFileSync('edge-tts', [`--text=${text}`, '--voice', voice,
        `--rate=${rate < 0 ? '' : '+'}${rate}%`, '--write-media', outputPath], {stdio: 'pipe'});
      return;
    } catch {}

    // Try using say (macOS) or espeak
    try {
      if (process.platform === 'darwin') {
        execFileSync('say', ['-v', voiceId, '-r', String(Math.round(speed * 200)),
          '-o', outputPath, '--', text], {stdio: 'pipe'});
        return;
      }
    } catch {}

    throw new Error('No speech synthesis engine produced narration.');
  }

  async getAudioInfo(audioPath: string): Promise<AudioInfo> {
    const {streams, format} = JSON.parse(execFileSync('ffprobe', [
      '-v', 'error', '-select_streams', 'a:0', '-show_streams', '-show_format',
      '-of', 'json', audioPath,
    ], {encoding: 'utf8'}));
    const stream = streams[0];
    if (!stream) throw new Error(`No audio stream in ${audioPath}`);

    return {
      duration: Number(stream.duration ?? format.duration ?? 0),
      sampleRate: Number(stream.sample_rate),
      channels: stream.channels,
      format: stream.codec_name,
      bitrate: Number(stream.bit_rate ?? format.bit_rate ?? 0),
    };
  }

  async mixAudio(options: AudioMixOptions): Promise<string> {
    const {
      voicePath,
      musicPath,
      sfxPaths = [],
      outputPath,
      masterVolume = 1.0,
      musicVolume = audioConfig.music.volume,
      sfxVolume = audioConfig.sfx.volume,
    } = options;

    const outputDir = path.dirname(outputPath);
    if (!fs.existsSync(outputDir)) {
      fs.mkdirSync(outputDir, { recursive: true });
    }

    // Build filter complex
    const inputs = ['-i', voicePath];
    let filterParts = ['[0:a]volume=1.0[voice]'];
    let inputIndex = 1;

    if (musicPath && fs.existsSync(musicPath)) {
      inputs.push('-i', musicPath);
      filterParts.push(`[${inputIndex}:a]volume=${musicVolume},aloop=loop=-1:size=2e+09[music]`);
      inputIndex++;
    }

    sfxPaths.forEach((sfx, i) => {
      if (fs.existsSync(sfx.path)) {
        inputs.push('-i', sfx.path);
        const delay = Math.round(sfx.time * 1000);
        const vol = sfx.volume ?? sfxVolume;
        filterParts.push(`[${inputIndex}:a]volume=${vol},adelay=${delay}|${delay}[sfx${i}]`);
        inputIndex++;
      }
    });

    // Mix all
    const allInputs = ['[voice]'];
    if (musicPath && fs.existsSync(musicPath)) allInputs.push('[music]');
    sfxPaths.forEach((_, i) => {
      if (fs.existsSync(sfxPaths[i].path)) allInputs.push(`[sfx${i}]`);
    });

    const mixFilter = `${allInputs.join('')}amix=inputs=${allInputs.length}:duration=first:dropout_transition=3,volume=${masterVolume}[out]`;
    filterParts.push(mixFilter);

    const filterComplex = filterParts.join(';');
    execFileSync(this.ffmpegPath, [...inputs, '-filter_complex', filterComplex,
      '-map', '[out]', '-c:a', 'aac', '-b:a', String(outputConfig.audio.bitrate),
      '-ar', String(outputConfig.audio.sampleRate), '-ac', String(outputConfig.audio.channels),
      '-y', outputPath], {stdio: 'pipe'});

    if (!fs.existsSync(outputPath)) {
      throw new Error(`Failed to mix audio: ${outputPath}`);
    }

    return outputPath;
  }

  async normalizeAudio(inputPath: string, outputPath: string, targetLoudness = audioConfig.mastering.targetLoudness): Promise<string> {
    execFileSync(this.ffmpegPath, ['-i', inputPath, '-af',
      `loudnorm=I=${targetLoudness}:TP=${audioConfig.mastering.truePeak}:LRA=11`,
      '-c:a', 'aac', '-b:a', String(outputConfig.audio.bitrate),
      '-ar', String(outputConfig.audio.sampleRate), '-y', outputPath], {stdio: 'pipe'});

    if (!fs.existsSync(outputPath)) {
      throw new Error(`Failed to normalize audio: ${outputPath}`);
    }

    return outputPath;
  }

  async addSilence(inputPath: string, outputPath: string, startSilence = 0, endSilence = 0): Promise<string> {
    const filters = [];
    if (startSilence > 0 || endSilence > 0) {
      filters.push('-af', `adelay=${Math.round(startSilence * 1000)}:all=1,apad=pad_dur=${endSilence}`);
    }
    execFileSync(this.ffmpegPath, ['-i', inputPath, ...filters, '-c:a', 'aac',
      '-b:a', String(outputConfig.audio.bitrate), '-y', outputPath], {stdio: 'pipe'});
    return outputPath;
  }

  async getDuration(audioPath: string): Promise<number> {
    return (await this.getAudioInfo(audioPath)).duration;
  }
}

export const voiceProcessor = new VoiceProcessor();
