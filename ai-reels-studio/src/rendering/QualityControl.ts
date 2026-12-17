import { spawnSync } from 'child_process';
import fs from 'fs';
import brandKit from '@brand/brand-kit.json';
import { videoRenderer, VideoInfo } from './VideoRenderer';

const outputConfig = brandKit.output;

export interface QualityCheckResult {
  passed: boolean;
  checks: {
    technical: TechnicalCheck;
    visual: VisualCheck;
    audio: AudioCheck;
    content: ContentCheck;
  };
  summary: string;
  issues: string[];
  warnings: string[];
}

export interface TechnicalCheck {
  dimensions: boolean;
  fps: boolean;
  duration: boolean;
  codec: boolean;
  audioPresent: boolean;
  encoding: boolean;
  fileSize: boolean;
  details: VideoInfo;
}

export interface VisualCheck {
  avatarConsistent: null;
  noDistortedFaces: null;
  noOverlappingElements: null;
  noCutoffText: null;
  noMissingGraphics: null;
  noVisualGlitches: null;
  consistentColors: null;
  goodTransitions: null;
  correctSubtitles: null;
}

export interface AudioCheck {
  noClipping: boolean;
  clearNarration: null;
  noUnwantedSilence: boolean;
  noAudioCorruption: boolean;
  musicBelowNarration: null;
  appropriateSfx: null;
  loudnessCompliant: boolean;
}

export interface ContentCheck {
  hookUnderstandable: null;
  mainClaimVerified: null;
  narrationMatchesGraphics: null;
  noInventedDemos: null;
  ctaRelevant: null;
  noSpellingMistakes: null;
}

export class QualityControl {
  private videoRenderer: typeof videoRenderer;

  constructor() {
    this.videoRenderer = videoRenderer;
  }

  async runFullCheck(videoPath: string, storyboardPath?: string): Promise<QualityCheckResult> {
    const issues: string[] = [];
    const warnings: string[] = [];

    // Technical checks
    const technical = await this.runTechnicalChecks(videoPath, issues, warnings);

    // Visual checks (require manual review - provide checklist)
    const visual = this.runVisualChecks(issues, warnings);

    // Audio checks
    const audio = await this.runAudioChecks(videoPath, issues, warnings);

    // Content checks (require manual review - provide checklist)
    const content = this.runContentChecks(storyboardPath, issues, warnings);

    const passed = issues.length === 0;
    const summary = passed
      ? 'Automated quality checks passed. Manual release review is pending.'
      : `${issues.length} issue(s) found. Review required before publishing.`;

    return {
      passed,
      checks: { technical, visual, audio, content },
      summary,
      issues,
      warnings,
    };
  }

  private async runTechnicalChecks(
    videoPath: string,
    issues: string[],
    warnings: string[]
  ): Promise<TechnicalCheck> {
    const validation = await this.videoRenderer.validateOutput(videoPath);
    const decode = spawnSync('ffmpeg', ['-v', 'error', '-xerror', '-i', videoPath,
      '-map', '0:v:0', '-map', '0:a:0?', '-f', 'null', '-'], {encoding: 'utf8'});
    if (decode.status !== 0) issues.push('Full video and audio decode failed.');
    const info = await this.videoRenderer.getVideoInfo(videoPath);

    const checks: TechnicalCheck = {
      dimensions: info.width === outputConfig.video.width && info.height === outputConfig.video.height,
      fps: Math.abs(info.fps - outputConfig.video.fps) <= 1,
      duration: info.duration >= 10 && info.duration <= 120,
      codec: info.codec === 'h264' || info.codec === 'libx264',
      audioPresent: validation.valid || !validation.issues.includes('No audio stream found'),
      encoding: decode.status === 0,
      fileSize: info.bitrate > 0 && info.bitrate < 50000000,
      details: info,
    };

    if (!checks.audioPresent) issues.push('No audio stream found.');
    if (!checks.dimensions) {
      issues.push(`Wrong dimensions: ${info.width}x${info.height} (expected ${outputConfig.video.width}x${outputConfig.video.height})`);
    }
    if (!checks.fps) {
      issues.push(`Wrong FPS: ${info.fps} (expected ${outputConfig.video.fps})`);
    }
    if (!checks.duration) {
      issues.push(`Duration out of range: ${info.duration.toFixed(1)}s (expected 10-120s)`);
    }
    if (!checks.codec) {
      warnings.push(`Codec is ${info.codec}, expected H.264`);
    }
    if (info.bitrate < 500000) {
      warnings.push(`Low bitrate: ${(info.bitrate / 1000).toFixed(0)} kbps`);
    }

    return checks;
  }

  private runVisualChecks(issues: string[], warnings: string[]): VisualCheck {
    // These require manual review - providing checklist structure
    return {
      avatarConsistent: null, // Manual review pending
      noDistortedFaces: null, // Manual review pending
      noOverlappingElements: null, // Manual review pending
      noCutoffText: null, // Manual review pending
      noMissingGraphics: null, // Manual review pending
      noVisualGlitches: null, // Manual review pending
      consistentColors: null, // Manual review pending
      goodTransitions: null, // Manual review pending
      correctSubtitles: null, // Manual review pending
    };
  }

  private async runAudioChecks(
    videoPath: string,
    issues: string[],
    warnings: string[]
  ): Promise<AudioCheck> {
    const analysis = spawnSync('ffmpeg', [
      '-hide_banner', '-nostats', '-xerror', '-i', videoPath, '-map', '0:a:0',
      '-af', 'silencedetect=n=-50dB:d=1,loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json',
      '-f', 'null', '-',
    ], {encoding: 'utf8'});
    const stats = analysis.stderr?.match(/\{\s*"input_i"[\s\S]*?\}/);
    const measurements = stats ? JSON.parse(stats[0]) : {};
    const truePeak = Number(measurements.input_tp);
    const integrated = Number(measurements.input_i);
    const noClipping = Number.isFinite(truePeak) && truePeak < 0;
    const loudnessCompliant = integrated >= -17 && integrated <= -15;
    const noAudioCorruption = analysis.status === 0 && Boolean(stats);
    const noUnwantedSilence = noAudioCorruption && !analysis.stderr.includes('silence_start');
    if (!noAudioCorruption) issues.push('Audio analysis failed.');
    else if (!noClipping) issues.push('Audio true peak is invalid or reaches clipping.');
    if (!loudnessCompliant) warnings.push('Integrated loudness is outside -16 ±1 LUFS.');
    if (!noUnwantedSilence) warnings.push('Silence of at least one second or unavailable silence measurement.');
    return {noClipping, noUnwantedSilence, noAudioCorruption, loudnessCompliant,
      clearNarration: null, musicBelowNarration: null, appropriateSfx: null};
  }

  private runContentChecks(storyboardPath?: string, issues: string[] = [], warnings: string[] = []): ContentCheck {
    // These require manual review against storyboard
    if (storyboardPath && !fs.existsSync(storyboardPath)) {
      warnings.push('Storyboard unavailable for manual content review.');
    }

    return {
      hookUnderstandable: null, // Manual review pending
      mainClaimVerified: null, // Manual review pending
      narrationMatchesGraphics: null, // Manual review pending
      noInventedDemos: null, // Manual review pending
      ctaRelevant: null, // Manual review pending
      noSpellingMistakes: null, // Manual review pending
    };
  }

  generateReport(result: QualityCheckResult, outputPath: string): void {
    const report = `# Quality Control Report

## Summary
${result.summary}

**Status:** ${result.passed ? '✅ PASSED' : '❌ FAILED'}

## Issues (${result.issues.length})
${result.issues.map(i => `- ❌ ${i}`).join('\n') || 'None'}

## Warnings (${result.warnings.length})
${result.warnings.map(w => `- ⚠️ ${w}`).join('\n') || 'None'}

## Technical Checks
- Dimensions: ${result.checks.technical.dimensions ? '✅' : '❌'} (${result.checks.technical.details.width}x${result.checks.technical.details.height})
- FPS: ${result.checks.technical.fps ? '✅' : '❌'} (${result.checks.technical.details.fps.toFixed(1)})
- Duration: ${result.checks.technical.duration ? '✅' : '❌'} (${result.checks.technical.details.duration.toFixed(1)}s)
- Codec: ${result.checks.technical.codec ? '✅' : '❌'} (${result.checks.technical.details.codec})
- Audio Present: ${result.checks.technical.audioPresent ? '✅' : '❌'}
- Encoding: ${result.checks.technical.encoding ? '✅' : '❌'}
- File Size: ${result.checks.technical.fileSize ? '✅' : '❌'} (${(result.checks.technical.details.bitrate / 1000).toFixed(0)} kbps)

## Visual Checks (Manual Review Required)
- Avatar Consistent: Pending
- No Distorted Faces: Pending
- No Overlapping Elements: Pending
- No Cutoff Text: Pending
- No Missing Graphics: Pending
- No Visual Glitches: Pending
- Consistent Colors: Pending
- Good Transitions: Pending
- Correct Subtitles: Pending

## Audio Checks
- No Clipping: ${result.checks.audio.noClipping ? '✅' : '❌'}
- Clear Narration: Pending
- No Unwanted Silence: ${result.checks.audio.noUnwantedSilence ? '✅' : '❌'}
- No Audio Corruption: ${result.checks.audio.noAudioCorruption ? '✅' : '❌'}
- Music Below Narration: Pending
- Appropriate SFX: Pending
- Loudness Compliant: ${result.checks.audio.loudnessCompliant ? '✅' : '❌'}

## Content Checks (Manual Review Required)
- Hook Understandable: Pending
- Main Claim Verified: Pending
- Narration Matches Graphics: Pending
- No Invented Demos: Pending
- CTA Relevant: Pending
- No Spelling Mistakes: Pending

---

Generated: ${new Date().toISOString()}
`;

    fs.writeFileSync(outputPath, report);
  }

  async createVisualContactSheet(videoPath: string, outputPath: string): Promise<string> {
    return this.videoRenderer.createContactSheet(videoPath, outputPath);
  }
}

export const qualityControl = new QualityControl();