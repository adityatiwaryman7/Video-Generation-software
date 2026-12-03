#!/usr/bin/env python
"""
Aagron Smart Board AI Teacher — Unified CLI
Renders curriculum lessons using the Manim Whiteboard / Blackboard engine.

Usage:
  python smart_board/cli.py --lesson smart_board/lessons/math_linear_equations_en.json --theme whiteboard
  python smart_board/cli.py --topic "Ohm's Law" --lang hi --theme blackboard
"""

import os
import sys
import argparse
import json

# Ensure UTF-8 output on Windows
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
from smart_board.compiler.multi_scene_orchestrator import MultiSceneOrchestrator

def parse_args():
    parser = argparse.ArgumentParser(description="Aagron Smart Board AI Teacher CLI")
    parser.add_argument("--lesson", type=str, help="Path to validated lesson JSON file")
    parser.add_argument("--topic", type=str, help="Curriculum topic title (e.g. 'Water Cycle', 'Digestive System', 'Newton's Laws')")
    parser.add_argument("--duration", type=int, default=5, help="Target video duration in minutes (e.g. 2, 5, 10)")
    parser.add_argument("--lang", type=str, default="en", choices=["en", "hi"], help="Narration language (en/hi)")
    parser.add_argument("--theme", type=str, default="whiteboard", choices=["whiteboard", "blackboard"], help="Board appearance")
    parser.add_argument("--quality", type=str, default="fast", choices=["fast", "hd"], help="Render profile: fast (720p/24fps, high speed) or hd (1080p/30fps)")
    parser.add_argument("--provider", type=str, default="auto", choices=["auto", "gemini", "openai", "custom", "none"], help="LLM API provider for dynamic topic generation")
    parser.add_argument("--api-key", type=str, default=None, help="LLM API key (optional if set in .env / environment)")
    parser.add_argument("--model", type=str, default=None, help="LLM model name (e.g. gemini-2.5-flash, gpt-4o-mini)")
    parser.add_argument("--base-url", type=str, default=None, help="Custom OpenAI-compatible base URL (e.g. Groq, Ollama)")
    parser.add_argument("--subtitles", type=str, default="on", choices=["on", "off"], help="Embed toggleable soft subtitles (CC) in MP4 and output .srt (on/off)")
    return parser.parse_args()

def main():
    args = parse_args()

    # If topic is provided directly and duration >= 1, run the 4-Rule Multi-Scene Orchestrator
    if args.topic and not args.lesson:
        print(f"\n🚀 Invoking Two-Pass Multi-Scene Architecture for: '{args.topic}'")
        orchestrator = MultiSceneOrchestrator()
        res = orchestrator.generate_full_lesson_video(
            topic=args.topic,
            duration_minutes=args.duration,
            lang=args.lang,
            theme_name=args.theme,
            quality=args.quality,
            llm_provider=args.provider,
            api_key=args.api_key,
            llm_model=args.model,
            base_url=args.base_url,
            subtitles=(args.subtitles == "on"),
        )
        print(f"\n✅ Finished Video: {res['mp4_path']}")
        return

    compiler = SmartBoardCompiler()

    lesson_file = args.lesson
    if not lesson_file and args.topic:
        # Search registered lessons
        lessons_dir = os.path.abspath("smart_board/lessons")
        query = args.topic.lower()
        matched = None
        for f in os.listdir(lessons_dir):
            if f.endswith(".json"):
                fpath = os.path.join(lessons_dir, f)
                with open(fpath, "r", encoding="utf-8") as jf:
                    data = json.load(jf)
                    title = data.get("topic", "").lower()
                    if query in title and data.get("language", "en") == args.lang:
                        matched = fpath
                        break
        lesson_file = matched

    if not lesson_file or not os.path.exists(lesson_file):
        print("\n------------------------------------------------------")
        print("⚠️  Lesson file not found — fallback to dynamic Multi-Scene Orchestrator.")
        print("------------------------------------------------------")
        topic_name = args.topic or "Science Lesson"
        orchestrator = MultiSceneOrchestrator()
        res = orchestrator.generate_full_lesson_video(
            topic=topic_name,
            duration_minutes=args.duration,
            lang=args.lang,
            theme_name=args.theme,
            quality=args.quality
        )
        print(f"\n✅ Finished Video: {res['mp4_path']}")
        return

    with open(lesson_file, "r", encoding="utf-8") as f:
        spec = json.load(f)

    res = compiler.compile_lesson(spec, theme_name=args.theme)
    print(f"\n✅ Finished Video: {res['mp4_path']}")

if __name__ == "__main__":
    main()
