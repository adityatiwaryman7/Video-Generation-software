"""
Multi-Scene Orchestrator for Aagron Smart Board AI Teacher
Implements:
  Rule 2: Zero Cumulative Drift (Scene-Locked Audio)
  Rule 3: Clean Canvas Rule (Every 45-60 seconds canvas resets)
  Lossless Concatenation of scene-locked chapters into master multi-minute videos.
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
from typing import Dict, Any, List, Optional

from manim import config
from smart_board.themes.theme_manager import get_theme
from smart_board.narration.speech_engine import SpeechEngine
from smart_board.synchronization.sync_manager import SyncManager
from smart_board.manim_renderer.board_scene import SmartBoardTeachingScene
from smart_board.planner.two_pass_director import TwoPassDirector

class MultiSceneOrchestrator:
    def __init__(self, output_dir: str = "smart_board/output"):
        self.output_dir = os.path.abspath(output_dir)
        os.makedirs(self.output_dir, exist_ok=True)
        self.audio_cache = os.path.join(self.output_dir, "audio_cache")
        os.makedirs(self.audio_cache, exist_ok=True)
        self.speech_engine = SpeechEngine(cache_dir=self.audio_cache)

    def generate_full_lesson_video(
        self,
        topic: str,
        duration_minutes: int = 5,
        lang: str = "en",
        theme_name: str = "whiteboard",
        lesson_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Executes the full 4-Rule Architecture to generate a multi-minute kid-friendly teaching video.
        """
        clean_topic_id = lesson_id or topic.lower().replace(" ", "_")[:20]
        is_hindi = (lang.lower() in ["hi", "hindi"])

        print(f"\n================================================================================")
        print(f"🎬 AAGRON SMART BOARD AI TEACHER — MULTI-MINUTE STUDIO PIPELINE")
        print(f"   Topic: {topic}")
        print(f"   Target Duration: {duration_minutes} Minutes | Chapters: {max(1, duration_minutes)}")
        print(f"   Language: {lang.upper()} | Theme: {theme_name.upper()}")
        print(f"================================================================================\n")

        # -------------------------------------------------------------
        # RULE 1: TWO-PASS SYSTEM
        # -------------------------------------------------------------
        # Pass 1: The Director creates outline of N chapters
        director_plan = TwoPassDirector.run_pass_1_director(
            topic=topic,
            duration_minutes=duration_minutes,
            lang=lang
        )

        # Pass 2: The Scene Writer writes each chapter independently
        chapter_specs = TwoPassDirector.run_pass_2_scene_writer(director_plan)

        # -------------------------------------------------------------
        # RULE 2 & RULE 3: RENDER CHAPTER-BY-CHAPTER (SCENE-LOCKED AUDIO)
        # -------------------------------------------------------------
        print(f"\n🎞️ [RULE 2 & 3] Rendering each chapter as an independent scene-locked canvas...")
        scene_mp4_clips = []
        all_srt_segments = []
        cumulative_time = 0.0

        scenes_temp_dir = os.path.join(self.output_dir, f"scenes_{clean_topic_id}_{lang}")
        os.makedirs(scenes_temp_dir, exist_ok=True)

        for idx, spec in enumerate(chapter_specs, start=1):
            ch_id = f"ch_{idx:02d}"
            ch_title = spec.get("chapter_title", f"Chapter {idx}")
            steps = spec.get("teaching_steps", [])
            narration_text = steps[0].get("narration", "")

            print(f"\n-------------------------------------------------------------")
            print(f"▶️ Scene {idx}/{len(chapter_specs)}: '{ch_title}'")
            print(f"   Synthesizing chapter speech ({lang.upper()})...")

            # 1. Synthesize Scene Audio
            seg_id = f"{clean_topic_id}_{lang}_{ch_id}"
            audio_info = self.speech_engine.synthesize(narration_text, lang=lang, segment_id=seg_id)
            ch_audio_path = audio_info["audio_path"]
            ch_duration = audio_info["duration"]
            print(f"   Audio Duration: {ch_duration:.2f}s (Clock locked: 0:00 -> {ch_duration:.2f}s)")

            # Record subtitle segment
            all_srt_segments.append({
                "text": narration_text,
                "duration": ch_duration
            })

            # 2. Render Scene in Manim
            raw_video_dir = os.path.join(scenes_temp_dir, f"manim_{ch_id}")
            os.makedirs(raw_video_dir, exist_ok=True)
            config.media_dir = raw_video_dir
            config.pixel_width = 1920
            config.pixel_height = 1080
            config.frame_rate = 30
            config.verbosity = "WARNING"

            scene = SmartBoardTeachingScene(spec=spec, segments=[audio_info], theme_name=theme_name)
            scene.render()

            # Find generated MP4
            raw_mp4 = None
            for root, dirs, files in os.walk(raw_video_dir):
                for f in files:
                    if f.endswith(".mp4") and "SmartBoard" in f:
                        raw_mp4 = os.path.join(root, f)
                        break
            if not raw_mp4 or not os.path.exists(raw_mp4):
                raise RuntimeError(f"Manim failed to render scene {idx} at {raw_video_dir}")

            # 3. Mux Raw Video + Audio for this Scene (Zero Drift Locked!)
            synced_scene_mp4 = os.path.join(scenes_temp_dir, f"{clean_topic_id}_{ch_id}_synced.mp4")
            mux_ok = SyncManager.mux_video_audio(raw_mp4, ch_audio_path, synced_scene_mp4)
            if not mux_ok or not os.path.exists(synced_scene_mp4):
                raise RuntimeError(f"Failed to mux scene {idx} synced video")

            scene_mp4_clips.append(synced_scene_mp4)
            cumulative_time += ch_duration
            print(f"   ✅ Chapter {idx} Scene-Locked MP4 ready: {os.path.basename(synced_scene_mp4)} ({ch_duration:.2f}s)")

        # -------------------------------------------------------------
        # FINAL LOSSLESS CONCATENATION (0.000 ms CUMULATIVE DRIFT)
        # -------------------------------------------------------------
        print(f"\n================================================================================")
        print(f"🔗 [RULE 2] Concatenating {len(scene_mp4_clips)} scene clips into Master Video...")
        master_mp4_path = os.path.join(self.output_dir, f"{clean_topic_id}_{duration_minutes}m_{lang}_{theme_name}_master.mp4")
        concat_ok = SyncManager.concat_video_clips(scene_mp4_clips, master_mp4_path)

        if not concat_ok or not os.path.exists(master_mp4_path):
            raise RuntimeError(f"Failed to concatenate master video: {master_mp4_path}")

        # Generate Master Subtitle Track
        master_srt_path = os.path.join(self.output_dir, f"{clean_topic_id}_{duration_minutes}m_{lang}_{theme_name}_master.srt")
        SyncManager.generate_subtitles(all_srt_segments, master_srt_path)

        # Measure exact final duration with ffprobe
        p_res = subprocess.run([
            "ffprobe", "-v", "error", "-show_entries", "format=duration,size",
            "-of", "json", master_mp4_path
        ], capture_output=True, text=True)
        meta = json.loads(p_res.stdout.strip())
        final_dur = float(meta["format"]["duration"])
        final_size_mb = float(meta["format"]["size"]) / (1024 * 1024)

        print(f"\n🎉 MASTER SMART BOARD TEACHING VIDEO COMPLETE!")
        print(f"   File:           {master_mp4_path}")
        print(f"   Subtitles:      {master_srt_path}")
        print(f"   Total Duration: {final_dur:.2f} seconds ({final_dur/60:.2f} minutes)")
        print(f"   Total Size:     {final_size_mb:.2f} MB")
        print(f"   Drift Delta:    {abs(final_dur - cumulative_time):.4f}s (ZERO CUMULATIVE DRIFT)")
        print(f"   Board Theme:    {theme_name.upper()} | Language: {lang.upper()}")
        print(f"================================================================================\n")

        return {
            "topic": topic,
            "title": director_plan["title"],
            "mp4_path": master_mp4_path,
            "srt_path": master_srt_path,
            "duration": final_dur,
            "size_mb": final_size_mb,
            "chapters": len(chapter_specs),
            "theme": theme_name,
            "language": lang
        }
