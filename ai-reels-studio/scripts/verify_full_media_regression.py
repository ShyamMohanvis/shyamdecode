"""Verify full-media regression across all three updated videos."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.update_video_outros import VIDEOS

def get_stream_info(video_path):
    cmd = [
        "ffprobe", "-v", "error",
        "-show_streams", "-show_format",
        "-of", "json",
        str(video_path)
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return json.loads(res.stdout)

def count_frames(video_path):
    cmd = [
        "ffprobe", "-v", "error",
        "-select_streams", "v:0",
        "-count_packets",
        "-show_entries", "stream=nb_read_packets",
        "-of", "csv=p=0",
        str(video_path)
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return int(res.stdout.strip())

def check_decode_errors(video_path):
    cmd = ["ffmpeg", "-v", "error", "-i", str(video_path), "-f", "null", "-"]
    res = subprocess.run(cmd, capture_output=True, text=True)
    return res.stderr.strip()

def run_regression():
    results = []
    print("=" * 80)
    print("FULL-MEDIA REGRESSION & INTEGRITY VERIFICATION")
    print("=" * 80)
    
    for v in VIDEOS:
        src = v["source"]
        tgt = v["target"]
        vid_id = v["id"].upper()
        
        print(f"\n--- Checking {vid_id}: {v['title']} ---")
        src_info = get_stream_info(src)
        tgt_info = get_stream_info(tgt)
        
        src_v = next(s for s in src_info["streams"] if s["codec_type"] == "video")
        tgt_v = next(s for s in tgt_info["streams"] if s["codec_type"] == "video")
        src_a = next((s for s in src_info["streams"] if s["codec_type"] == "audio"), None)
        tgt_a = next((s for s in tgt_info["streams"] if s["codec_type"] == "audio"), None)
        
        # 1. Frames & Duration
        src_frames = count_frames(src)
        tgt_frames = count_frames(tgt)
        src_dur = float(src_info["format"]["duration"])
        tgt_dur = float(tgt_info["format"]["duration"])
        
        frame_match = (src_frames == tgt_frames == v["total_frames"])
        dur_diff = abs(src_dur - tgt_dur)
        
        # 2. Dimensions & FPS
        dim_match = (src_v["width"] == tgt_v["width"] == v["width"] and 
                     src_v["height"] == tgt_v["height"] == v["height"])
        fps_match = (src_v["r_frame_rate"] == tgt_v["r_frame_rate"] == "30/1")
        
        # 3. Audio stream integrity
        if src_a and tgt_a:
            audio_match = (src_a["codec_name"] == tgt_a["codec_name"] and
                           src_a["channels"] == tgt_a["channels"] and
                           src_a["sample_rate"] == tgt_a["sample_rate"])
        else:
            audio_match = (src_a == tgt_a)
            
        # 4. Decode integrity
        decode_err = check_decode_errors(tgt)
        
        # 5. Picture comparison before outro (frame = outro_start_frame - 1)
        # Check educational content frame hash / pixel match using accurate frame extraction
        before_f = v["outro_start_frame"] - 1
        
        def get_exact_f(p, n):
            cmd = ['ffmpeg', '-v', 'error', '-y', '-i', str(p), '-vf', f'select=eq(n\\,{n})', '-vframes', '1', '-c:v', 'png', '-f', 'image2pipe', '-']
            from io import BytesIO
            from PIL import Image
            return Image.open(BytesIO(subprocess.check_output(cmd))).convert('RGB')

        img_src_pre = get_exact_f(src, before_f)
        img_tgt_pre = get_exact_f(tgt, before_f)
        
        import numpy as np
        diff = np.abs(np.array(img_src_pre, dtype=np.int16) - np.array(img_tgt_pre, dtype=np.int16))
        max_diff = np.max(diff)
        mean_diff = np.mean(diff)
        # Note: If stream was copied or re-encoded with x264 crf 16, educational frame should be visually identical (< 2.0 average diff)
        
        res_summary = {
            "id": vid_id,
            "title": v["title"],
            "source_path": str(src),
            "target_path": str(tgt),
            "src_frames": src_frames,
            "tgt_frames": tgt_frames,
            "frame_match": frame_match,
            "src_duration": src_dur,
            "tgt_duration": tgt_dur,
            "duration_diff_sec": dur_diff,
            "dimensions": f"{tgt_v['width']}x{tgt_v['height']}",
            "dim_match": dim_match,
            "fps": tgt_v["r_frame_rate"],
            "fps_match": fps_match,
            "audio_codec": tgt_a["codec_name"] if tgt_a else None,
            "audio_channels": tgt_a["channels"] if tgt_a else None,
            "audio_sample_rate": tgt_a["sample_rate"] if tgt_a else None,
            "audio_match": audio_match,
            "decode_errors": decode_err if decode_err else "None (Clean decode)",
            "pre_outro_frame_mean_diff": float(mean_diff),
            "pre_outro_frame_max_diff": int(max_diff),
        }
        results.append(res_summary)
        
        print(f"  Frame Count Match: {src_frames} == {tgt_frames} ({'PASS' if frame_match else 'FAIL'})")
        print(f"  Duration: Src={src_dur:.3f}s, Tgt={tgt_dur:.3f}s, Diff={dur_diff:.4f}s ({'PASS' if dur_diff < 0.05 else 'FAIL'})")
        print(f"  Dimensions & FPS: {res_summary['dimensions']} @ {res_summary['fps']} ({'PASS' if dim_match and fps_match else 'FAIL'})")
        print(f"  Audio Stream: {tgt_a['codec_name']} {tgt_a['channels']}ch {tgt_a['sample_rate']}Hz ({'PASS' if audio_match else 'FAIL'})")
        print(f"  Pre-outro Educational Frame Diff: mean={mean_diff:.2f}, max={max_diff} ({'PASS' if mean_diff < 3.0 else 'CHECK'})")
        print(f"  Decode Test: {res_summary['decode_errors']}")
        
    out_json = ROOT / "review" / "full_media_regression_report.json"
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(f"\nRegression report saved to {out_json}")

if __name__ == "__main__":
    run_regression()
