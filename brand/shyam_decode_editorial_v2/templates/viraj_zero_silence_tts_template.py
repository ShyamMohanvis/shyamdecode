"""Synthesize & loudnorm-normalize Viraj voiceover for EP018 with exact beat timestamps."""

import json
import os
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(os.environ.get("SHYAM_DECODE_ROOT", Path(__file__).resolve().parents[3]))
EP_DIR = ROOT / "episodes" / "ep018-ai-workflow-system"
AUDIO_DIR = EP_DIR / "audio"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

env_path = ROOT / ".env"
api_key = ""
for line in env_path.read_text(encoding="utf-8").splitlines():
    if line.startswith("ELEVENLABS_API_KEY="):
        api_key = line.split("=", 1)[1].strip()

if not api_key:
    raise RuntimeError("ELEVENLABS_API_KEY not found in .env")

VOICE_ID = "3AMU7jXQuQa3oRvRqUmb"  # Viraj
MODEL_ID = "eleven_multilingual_v2"
VOICE_SETTINGS = {
    "speed": 1.12,
    "stability": 0.45,
    "similarity_boost": 0.80,
    "style": 0.10,
    "use_speaker_boost": True,
}

# 12 tight, punchy spoken chunks with minimal micro-breaths (zero dead silence)
# Pronunciation rule: write "rupees" (not ₹/Rs) and lowercase/Devanagari for CTA keywords (e.g. "क्लोन" not "CLONE") so Viraj never spells letters out.
CHUNKS = [
    # Beat 0: Hook
    {"id": "01_hook", "beat": 0, "text": "Manual editing और uploading बंद करो — एक AI system दो pages चलाता है!", "pause_after": 0.06},
    # Beat 1: Dual Page Proof
    {"id": "02_shyam", "beat": 1, "text": "ये है Shyam Decode का AI tutorial,", "pause_after": 0.05},
    {"id": "03_pramaan", "beat": 1, "text": "और ये PramaanKatha की cinematic animation.", "pause_after": 0.08},
    # Beat 2: The Headfake
    {"id": "04_content", "beat": 2, "text": "दोनों का content बिल्कुल अलग है,", "pause_after": 0.05},
    {"id": "05_rules", "beat": 2, "text": "इसलिए दोनों के scripting style, voiceover और editing rules AI में पहले से lock हैं।", "pause_after": 0.08},
    # Beat 3: Connected Pipeline
    {"id": "06_noprompt", "beat": 3, "text": "जब भी नई video बनाता हूँ, मुझे बार बार AI को समझाना नहीं पड़ता!", "pause_after": 0.05},
    {"id": "07_pipeline", "beat": 3, "text": "Research, script, voiceover, animation और final edit — सब एक connected workflow में होता है।", "pause_after": 0.08},
    # Beat 4: Auto-Distribution
    {"id": "08_interrupt", "beat": 4, "text": "लेकिन मेरा favourite part ये भी नहीं है!", "pause_after": 0.06},
    {"id": "09_noupload", "beat": 4, "text": "Video बनते ही Instagram, YouTube और Facebook पर एक भी manual upload नहीं करना पड़ता!", "pause_after": 0.05},
    {"id": "10_goldendm", "beat": 4, "text": "मेरा system खुद golden time पर publish और DM automation set करता है।", "pause_after": 0.08},
    # Beat 5: Follow-Gate + Loop CTA
    {"id": "11_cta", "beat": 5, "text": "पूरा blueprint चाहिए? Follow करके comment करो WORKFLOW, वरना DM नहीं जाएगा!", "pause_after": 0.06},
    {"id": "12_loop", "beat": 5, "text": "मैं पूरा blueprint DM कर दूँगा — और time बचाना है तो...", "pause_after": 0.18},
]


def tts_elevenlabs(text: str, out_mp3: Path):
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}"
    payload = json.dumps({
        "text": text,
        "model_id": MODEL_ID,
        "voice_settings": VOICE_SETTINGS,
    }).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "xi-api-key": api_key,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        out_mp3.write_bytes(resp.read())


def get_duration(wav_path: Path) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(wav_path)],
        capture_output=True, text=True, check=True,
    )
    return float(res.stdout.strip())


def main():
    concat_list = []
    timeline = []
    curr_t = 0.0

    for ch in CHUNKS:
        mp3_path = AUDIO_DIR / f"{ch['id']}.mp3"
        wav_path = AUDIO_DIR / f"{ch['id']}_clean.wav"
        pad_path = AUDIO_DIR / f"{ch['id']}_pad.wav"

        if not mp3_path.exists():
            print(f"Synthesizing {ch['id']}...")
            tts_elevenlabs(ch["text"], mp3_path)

        # Strip dead silence (> 0.08s) with gentle -48dB threshold & 0.06s tail pad so soft endings never clip
        subprocess.run([
            "ffmpeg", "-y", "-i", str(mp3_path),
            "-af", "silenceremove=start_periods=1:start_threshold=-46dB:start_silence=0.04:stop_periods=-1:stop_duration=0.08:stop_threshold=-46dB,areverse,silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.08,areverse",
            "-ar", "48000", "-ac", "2", str(wav_path)
        ], check=True, capture_output=True)

        dur = get_duration(wav_path)
        pause = ch["pause_after"]

        # Append pause silence
        subprocess.run([
            "ffmpeg", "-y", "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo:d={pause}",
            "-ar", "48000", "-ac", "2", str(pad_path)
        ], check=True, capture_output=True)

        timeline.append({
            "id": ch["id"],
            "beat": ch["beat"],
            "start": round(curr_t, 3),
            "speech_end": round(curr_t + dur, 3),
            "end": round(curr_t + dur + pause, 3),
            "duration": round(dur + pause, 3),
        })
        curr_t += dur + pause
        concat_list.append(f"file '{wav_path.as_posix()}'")
        concat_list.append(f"file '{pad_path.as_posix()}'")

    list_file = AUDIO_DIR / "concat.txt"
    list_file.write_text("\n".join(concat_list), encoding="utf-8")

    raw_master = AUDIO_DIR / "ep018_voice_raw.wav"
    norm_master = AUDIO_DIR / "ep018_master_voice.wav"

    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(list_file),
        "-c:a", "pcm_s16le", str(raw_master)
    ], check=True, capture_output=True)

    # EBU R128 Loudness Normalization (-16.0 LUFS, -1.0 dBTP ceiling)
    subprocess.run([
        "ffmpeg", "-y", "-i", str(raw_master),
        "-af", "loudnorm=I=-16.0:TP=-1.0:LRA=7.0",
        "-ar", "48000", "-ac", "2", str(norm_master)
    ], check=True, capture_output=True)

    total_dur = get_duration(norm_master)
    meta = {
        "total_duration": round(total_dur, 3),
        "chunks": timeline,
    }
    ts_path = AUDIO_DIR / "voice_timestamps.json"
    ts_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"DONE! Master voice: {norm_master} ({total_dur:.2f}s)")
    print(f"Timestamps: {ts_path}")


if __name__ == "__main__":
    main()
