"""
Runner for Master Complex Smart Board Lesson with Google Doodle Vector Sketches
Compiles full multi-stage biology chapter and extracts inspection frames.
"""

import os
import sys
import json
import subprocess

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

ROOT_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from smart_board.compiler.compiler import SmartBoardCompiler

def extract_frame(video_path: str, sec: float, out_img: str):
    subprocess.run([
        "ffmpeg", "-y", "-ss", f"00:00:{sec:06.3f}",
        "-i", video_path,
        "-vframes", "1",
        out_img
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def probe_video(video_path: str):
    r = subprocess.run([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration,size,bit_rate:stream=codec_name,codec_type,width,height,r_frame_rate",
        "-of", "json",
        video_path
    ], capture_output=True, text=True)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {}

def main():
    compiler = SmartBoardCompiler(output_dir="smart_board/output")
    frames_dir = os.path.abspath("smart_board/output/frames")
    os.makedirs(frames_dir, exist_ok=True)

    lesson_file = "smart_board/lessons/master_digestive_system_complex.json"
    print(f"\n======================================================")
    print(f"🌟 RENDERING MASTER COMPLEX SMART BOARD VIDEO")
    print(f"   (Google Doodle Hand-Sketched Vector Art + Neural Audio)")
    print(f"======================================================\n")

    with open(lesson_file, "r", encoding="utf-8") as f:
        spec = json.load(f)

    res = compiler.compile_lesson(spec, theme_name="whiteboard")
    video_path = res["mp4_path"]

    # Extract 3 inspection frames at key Google Doodle sketch moments
    f1 = os.path.join(frames_dir, "complex_01_full_canal_doodle.png")
    f2 = os.path.join(frames_dir, "complex_02_stomach_doodle.png")
    f3 = os.path.join(frames_dir, "complex_03_villus_doodle.png")

    extract_frame(video_path, 8.0, f1)
    extract_frame(video_path, 35.0, f2)
    extract_frame(video_path, 52.0, f3)

    meta = probe_video(video_path)
    dur = float(meta.get("format", {}).get("duration", res["duration"]))
    size_mb = float(meta.get("format", {}).get("size", 0)) / (1024 * 1024)

    print("\n======================================================")
    print(f"🎉 MASTER COMPLEX VIDEO COMPLETED SUCCESSFULLY!")
    print(f"   Video:    {video_path}")
    print(f"   Duration: {dur:.2f}s ({dur/60:.1f} minutes)")
    print(f"   Size:     {size_mb:.2f} MB")
    print(f"   Frames:   ")
    print(f"     1. {f1}")
    print(f"     2. {f2}")
    print(f"     3. {f3}")
    print("======================================================\n")

if __name__ == "__main__":
    main()
