#!/usr/bin/env python
"""
Universal Hand-Drawing Whiteboard Video Engine CLI
Implements:
  - 3-Tier Dynamic Vector Doodle Resolver (QuickDraw + SVG + VTracer)
  - Semantic Concept Extraction & Audio-First Timestamp Budgeting
  - Mathematical Marker Tip Tracking & Hand Gliding
  - Clean Canvas Multi-Chapter Architecture (Lossless FFmpeg Stitching)
  - English & Pure Hindi Voice/Text Support
"""

import os
import sys
import argparse

# Ensure UTF-8 on Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

ROOT_DIR = os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from smart_board.universal_engine.whiteboard_renderer import WhiteboardRenderer

def parse_args():
    parser = argparse.ArgumentParser(description="Universal Hand-Drawing Whiteboard Engine CLI")
    parser.add_argument("--topic", type=str, required=True, help="Any educational topic (e.g. 'Photosynthesis', 'Solar System', 'Vaccines')")
    parser.add_argument("--duration", type=int, default=2, help="Target duration in minutes (e.g. 2, 5, 10)")
    parser.add_argument("--lang", type=str, default="en", choices=["en", "hi"], help="Language (en/hi)")
    parser.add_argument("--fps", type=int, default=30, help="Video frame rate (default: 30)")
    return parser.parse_args()

def main():
    args = parse_args()
    renderer = WhiteboardRenderer()
    res = renderer.render_universal_video(
        topic=args.topic,
        duration_minutes=args.duration,
        lang=args.lang,
        fps=args.fps
    )
    print(f"\n✅ SUCCESS: Video generated at: {res['mp4_path']}")

if __name__ == "__main__":
    main()
