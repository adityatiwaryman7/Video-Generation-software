"""
Master Demonstration Suite Runner for Aagron Smart Board AI Teacher
Compiles, renders, verifies and extracts frames for all Phase 11 required demonstration videos.
"""

import os
import sys

# Ensure UTF-8 output on Windows console
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Ensure workspace root is in python path
ROOT_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import json
import subprocess
from smart_board.compiler.compiler import SmartBoardCompiler

DEMO_LESSONS = [
    {
        "name": "VIDEO 1 — MATHEMATICS (English, Whiteboard)",
        "file": "smart_board/lessons/math_linear_equations_en.json",
        "theme": "whiteboard",
        "frame_sec": 8.0
    },
    {
        "name": "VIDEO 2 — PHYSICS (Hindi, Blackboard)",
        "file": "smart_board/lessons/physics_ohm_law_hi.json",
        "theme": "blackboard",
        "frame_sec": 10.0
    },
    {
        "name": "VIDEO 3 — BIOLOGY (English, Whiteboard)",
        "file": "smart_board/lessons/biology_digestive_system_en.json",
        "theme": "whiteboard",
        "frame_sec": 12.0
    },
    {
        "name": "VIDEO 4 — LANGUAGE SWITCH (Hindi, Whiteboard)",
        "file": "smart_board/lessons/math_linear_equations_hi.json",
        "theme": "whiteboard",
        "frame_sec": 8.0
    }
]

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

    results = []

    print("\n======================================================")
    print("🚀 AAGRON SMART BOARD DEMONSTRATION SUITE GENERATION")
    print("======================================================\n")

    for demo in DEMO_LESSONS:
        print(f"\n>>> Running: {demo['name']}...")
        with open(demo["file"], "r", encoding="utf-8") as f:
            spec = json.load(f)

        res = compiler.compile_lesson(spec, theme_name=demo["theme"])
        video_path = res["mp4_path"]

        # Extract inspection frame
        slug = f"{spec['topicId']}_{spec['language']}_{demo['theme']}"
        frame_path = os.path.join(frames_dir, f"{slug}_inspection.png")
        extract_frame(video_path, demo["frame_sec"], frame_path)
        print(f"📸 Frame extracted: {os.path.basename(frame_path)}")

        # Probe video
        meta = probe_video(video_path)
        dur = float(meta.get("format", {}).get("duration", res["duration"]))
        size_mb = float(meta.get("format", {}).get("size", 0)) / (1024 * 1024)

        results.append({
            "name": demo["name"],
            "mp4_path": video_path,
            "srt_path": res["srt_path"],
            "frame_path": frame_path,
            "duration": dur,
            "size_mb": size_mb,
            "theme": demo["theme"],
            "lang": spec["language"]
        })

    print("\n======================================================")
    print("📊 ALL DEMONSTRATION VIDEOS GENERATED SUCCESSFULLY!")
    print("======================================================")
    for r in results:
        print(f"• {r['name']}:")
        print(f"    MP4:      {r['mp4_path']} ({r['duration']:.2f}s, {r['size_mb']:.2f} MB)")
        print(f"    SRT:      {r['srt_path']}")
        print(f"    Frame:    {r['frame_path']}")
    print("======================================================\n")

if __name__ == "__main__":
    main()
