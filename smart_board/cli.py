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

def parse_args():
    parser = argparse.ArgumentParser(description="Aagron Smart Board AI Teacher CLI")
    parser.add_argument("--lesson", type=str, help="Path to validated lesson JSON file")
    parser.add_argument("--topic", type=str, help="Curriculum topic title")
    parser.add_argument("--lang", type=str, default="en", choices=["en", "hi"], help="Narration language (en/hi)")
    parser.add_argument("--theme", type=str, default="whiteboard", choices=["whiteboard", "blackboard"], help="Board appearance")
    return parser.parse_args()

def main():
    args = parse_args()
    compiler = SmartBoardCompiler()

    lesson_file = args.lesson
    if not lesson_file:
        # Search registered lessons
        lessons_dir = os.path.abspath("smart_board/lessons")
        query = (args.topic or "").lower()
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
        print("⚠️  Lesson preparation required — educational content unavailable.")
        print("------------------------------------------------------")
        print(f"No validated lesson specification found for topic: '{args.topic}' ({args.lang})")
        print("Available prepared lessons in smart_board/lessons/:")
        for f in os.listdir("smart_board/lessons"):
            if f.endswith(".json"):
                print(f"  • {f}")
        print()
        sys.exit(1)

    with open(lesson_file, "r", encoding="utf-8") as f:
        spec = json.load(f)

    res = compiler.compile_lesson(spec, theme_name=args.theme)
    print(f"\n✅ Finished Video: {res['mp4_path']}")

if __name__ == "__main__":
    main()
