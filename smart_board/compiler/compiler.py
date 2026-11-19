"""
Universal Lesson-to-Board Compiler
Compiles validated educational lesson specifications into synchronized, narrated Smart Board MP4 videos.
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

ROOT_DIR = os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import json
import subprocess
from typing import Dict, Any, Optional

from manim import config
from smart_board.themes.theme_manager import get_theme
from smart_board.narration.speech_engine import SpeechEngine
from smart_board.synchronization.sync_manager import SyncManager
from smart_board.validation.math_validator import MathValidator
from smart_board.manim_renderer.board_scene import SmartBoardTeachingScene

class SmartBoardCompiler:
    def __init__(self, output_dir: str = "smart_board/output"):
        self.output_dir = os.path.abspath(output_dir)
        os.makedirs(self.output_dir, exist_ok=True)
        self.speech_engine = SpeechEngine(cache_dir=os.path.join(self.output_dir, "audio_cache"))
        self.math_validator = MathValidator()

    def compile_lesson(self, spec: Dict[str, Any], theme_name: str = "whiteboard") -> Dict[str, Any]:
        """
        Compiles a structured lesson package into a high-definition narrated Smart Board MP4.
        """
        topic_id = spec.get("topicId", "lesson_001")
        lang = spec.get("language", "en").lower()
        title = spec.get("topic", "Smart Board Lesson")

        print(f"\n======================================================")
        print(f"🎓 COMPILING SMART BOARD LESSON: '{title}'")
        print(f"   Board: {spec.get('board', 'CBSE')} Class {spec.get('class', '7')} {spec.get('subject', 'Math')}")
        print(f"   Language: {lang.upper()} | Theme: {theme_name.upper()}")
        print(f"======================================================\n")

        # 1. Validate Mathematical Steps with SymPy
        steps = spec.get("teaching_steps", [])
        print(f"[1/5] Validating pedagogical integrity & math steps ({len(steps)} steps)...")
        for st in steps:
            actions = st.get("board_actions", [])
            for a in actions:
                if a.get("type") == "TRANSFORM_EQUATION":
                    prev_eq = a.get("previous", "")
                    next_eq = a.get("expression", "")
                    if prev_eq and next_eq:
                        is_valid = self.math_validator.verify_transformation(prev_eq, next_eq)
                        if not is_valid:
                            print(f"      ⚠️ Warning: Step {st.get('step_id')} unverified transformation: {prev_eq} -> {next_eq}")

        # 2. Synthesize Natural Spoken Narration
        print(f"[2/5] Synthesizing natural neural narration ({lang.upper()})...")
        processed_segments = []
        audio_paths = []

        for idx, st in enumerate(steps):
            narration_text = st.get("narration", "")
            seg_id = f"{topic_id}_step_{idx + 1}"
            res = self.speech_engine.synthesize(narration_text, lang=lang, segment_id=seg_id)
            processed_segments.append(res)
            audio_paths.append(res["audio_path"])
            print(f"      Step {idx + 1}: {res['duration']:.2f}s | \"{narration_text[:45]}...\"")

        # 3. Assemble Master Audio & Subtitles
        print(f"[3/5] Assembling master soundtrack & synchronized subtitles...")
        master_audio_path = os.path.join(self.output_dir, f"{topic_id}_{lang}_{theme_name}_master_audio.mp3")
        total_audio_dur = SyncManager.concat_audio_tracks(audio_paths, master_audio_path)
        
        final_srt_path = os.path.join(self.output_dir, f"{topic_id}_{lang}_{theme_name}.srt")
        SyncManager.generate_subtitles(processed_segments, final_srt_path)
        print(f"      Total Narration Duration: {total_audio_dur:.2f}s")
        print(f"      Subtitles exported: {os.path.basename(final_srt_path)}")

        # 4. Render Smart Board Scene in Manim
        print(f"[4/5] Rendering progressive board writing & diagrams in Manim (1080p 30 FPS)...")
        video_dir = os.path.join(self.output_dir, "manim_raw")
        os.makedirs(video_dir, exist_ok=True)

        config.media_dir = video_dir
        config.pixel_width = 1920
        config.pixel_height = 1080
        config.frame_rate = 30
        config.verbosity = "WARNING"

        scene = SmartBoardTeachingScene(spec=spec, segments=processed_segments, theme_name=theme_name)
        scene.render()

        # Locate raw Manim MP4
        # Manim puts output in media_dir/videos/1080p30/SmartBoardTeachingScene.mp4
        raw_manim_mp4 = os.path.join(video_dir, "videos", "1080p30", "SmartBoardTeachingScene.mp4")
        if not os.path.exists(raw_manim_mp4):
            # Check recursive
            for root, dirs, files in os.walk(video_dir):
                for f in files:
                    if f.endswith(".mp4") and "SmartBoard" in f:
                        raw_manim_mp4 = os.path.join(root, f)
                        break

        if not os.path.exists(raw_manim_mp4):
            raise RuntimeError(f"Manim failed to render raw video at {raw_manim_mp4}")

        # 5. Mux Video and Master Audio
        print(f"[5/5] Muxing broadcast H.264 video with master soundtrack...")
        final_mp4_path = os.path.join(self.output_dir, f"{topic_id}_{lang}_{theme_name}.mp4")
        success = SyncManager.mux_video_audio(raw_manim_mp4, master_audio_path, final_mp4_path)

        if not success:
            raise RuntimeError(f"Failed to mux final video: {final_mp4_path}")

        print(f"\n======================================================")
        print(f"🎉 SMART BOARD TEACHING VIDEO READY!")
        print(f"   Video:     {final_mp4_path}")
        print(f"   Subtitles: {final_srt_path}")
        print(f"   Duration:  {total_audio_dur:.2f}s")
        print(f"   Theme:     {theme_name.upper()} | Language: {lang.upper()}")
        print(f"======================================================\n")

        return {
            "topic_id": topic_id,
            "title": title,
            "mp4_path": final_mp4_path,
            "srt_path": final_srt_path,
            "duration": total_audio_dur,
            "theme": theme_name,
            "language": lang
        }
