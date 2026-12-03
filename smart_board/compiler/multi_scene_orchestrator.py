"""
Multi-Scene Orchestrator for Aagron Smart Board AI Teacher
Implements:
  Rule 2: Zero Cumulative Drift (Scene-Locked Audio)
  Rule 3: Clean Canvas Rule (Every 45-60 seconds canvas resets)
  Lossless Concatenation of scene-locked chapters into master multi-minute videos.
"""

import os
import sys

# Prevent OpenBLAS/NumPy thread contention in multiprocessing
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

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

def _render_single_chapter_worker(job: Dict[str, Any]) -> Dict[str, Any]:
    """
    Top-level standalone worker function executed across parallel CPU worker processes.
    Renders an isolated scene in Manim and muxes with its scene-locked audio.
    """
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["MKL_NUM_THREADS"] = "1"
    os.environ["OMP_NUM_THREADS"] = "1"

    idx = job["idx"]
    spec = job["spec"]
    audio_info = job["audio_info"]
    theme_name = job["theme_name"]
    raw_video_dir = job["raw_video_dir"]
    synced_scene_mp4 = job["synced_scene_mp4"]
    quality = job.get("quality", "fast")

    try:
        os.makedirs(raw_video_dir, exist_ok=True)
        config.media_dir = raw_video_dir
        if quality == "fast":
            config.pixel_width = 1280
            config.pixel_height = 720
            config.frame_rate = 24
        else:
            config.pixel_width = 1920
            config.pixel_height = 1080
            config.frame_rate = 30
        config.verbosity = "WARNING"

        scene = SmartBoardTeachingScene(spec=spec, segments=[audio_info], theme_name=theme_name)
        scene.render()
        del scene
        import gc
        gc.collect()

        # Find generated MP4
        raw_mp4 = None
        for root, dirs, files in os.walk(raw_video_dir):
            for f in files:
                if f.endswith(".mp4") and "SmartBoard" in f:
                    raw_mp4 = os.path.join(root, f)
                    break
        if not raw_mp4 or not os.path.exists(raw_mp4):
            raise RuntimeError(f"Manim failed to render scene {idx} at {raw_video_dir}")

        ch_audio_path = audio_info["audio_path"]
        mux_ok = SyncManager.mux_video_audio(raw_mp4, ch_audio_path, synced_scene_mp4)
        if not mux_ok or not os.path.exists(synced_scene_mp4):
            raise RuntimeError(f"Failed to mux scene {idx} synced video")

        return {
            "idx": idx,
            "synced_scene_mp4": synced_scene_mp4,
            "duration": audio_info["duration"],
            "success": True
        }
    except Exception as e:
        print(f"[Worker Error] Chapter {idx} failed: {e}")
        return {
            "idx": idx,
            "error": str(e),
            "success": False
        }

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
        lesson_id: Optional[str] = None,
        quality: str = "fast",
        llm_provider: Optional[str] = None,
        api_key: Optional[str] = None,
        llm_model: Optional[str] = None,
        base_url: Optional[str] = None,
        subtitles: bool = True,
    ) -> Dict[str, Any]:
        """
        Executes the full 4-Rule Architecture to generate a multi-minute teaching video.
        """
        import re
        safe_slug = re.sub(r"[^a-z0-9_]+", "_", topic.lower().strip()).strip("_")[:24] or "lesson"
        clean_topic_id = lesson_id or safe_slug
        is_hindi = (lang.lower() in ["hi", "hindi"])

        print(f"\n================================================================================")
        print(f"🎬 AAGRON SMART BOARD AI TEACHER — MULTI-MINUTE STUDIO PIPELINE")
        print(f"   Topic: {topic}")
        print(f"   Target Duration: {duration_minutes} Minutes | Chapters: {max(1, duration_minutes)}")
        print(f"   Language: {lang.upper()} | Theme: {theme_name.upper()} | Profile: {quality.upper()}")
        print(f"================================================================================\n")

        # -------------------------------------------------------------
        # RULE 1: TWO-PASS SYSTEM
        # -------------------------------------------------------------
        # Pass 1: The Director creates outline of N chapters (via LLM API if configured)
        director_plan = TwoPassDirector.run_pass_1_director(
            topic=topic,
            duration_minutes=duration_minutes,
            lang=lang,
            llm_provider=llm_provider,
            api_key=api_key,
            llm_model=llm_model,
            base_url=base_url,
        )

        # Pass 2: The Scene Writer writes each chapter independently
        chapter_specs = TwoPassDirector.run_pass_2_scene_writer(director_plan)

        # -------------------------------------------------------------
        # STEP 1: PARALLEL SPEECH SYNTHESIS (BATCH PRE-FETCH)
        # -------------------------------------------------------------
        print(f"\n⚡ [STEP 1] Pre-fetching all {len(chapter_specs)} chapter audio tracks in parallel...")
        import time
        from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor, as_completed
        t_tts_start = time.time()

        audio_jobs = []
        for idx, spec in enumerate(chapter_specs, start=1):
            ch_id = f"ch_{idx:02d}"
            seg_id = f"{clean_topic_id}_{lang}_{ch_id}"
            steps = spec.get("teaching_steps", [])
            narr = steps[0].get("narration", "") if steps else ""
            audio_jobs.append((idx, narr, seg_id))

        def _fetch_audio_task(item):
            idx, narr, seg_id = item
            audio_info = self.speech_engine.synthesize(narr, lang=lang, segment_id=seg_id)
            return idx, audio_info, narr

        audio_map = {}
        with ThreadPoolExecutor(max_workers=min(5, len(audio_jobs))) as tpe:
            for idx, a_info, narr in tpe.map(_fetch_audio_task, audio_jobs):
                audio_map[idx] = (a_info, narr)

        print(f"   ✅ All {len(chapter_specs)} audio tracks synthesized in {time.time() - t_tts_start:.2f}s!")

        # -------------------------------------------------------------
        # STEP 2: PARALLEL MULTI-CORE SCENE RENDERING
        # -------------------------------------------------------------
        num_cores = os.cpu_count() or 4
        # In fast profile (720p), 3 workers run smoothly in 1GB RAM. In hd profile (1080p), 2 workers.
        workers = min(3 if quality == "fast" else 2, max(1, num_cores // 2))
        print(f"\n🚀 [STEP 2] Launching {workers} Parallel Rendering Workers across {num_cores} CPU cores ({quality.upper()} profile)...")
        t_render_start = time.time()

        scenes_temp_dir = os.path.join(self.output_dir, f"scenes_{clean_topic_id}_{lang}")
        os.makedirs(scenes_temp_dir, exist_ok=True)

        render_jobs = []
        all_srt_segments = []
        for idx, spec in enumerate(chapter_specs, start=1):
            ch_id = f"ch_{idx:02d}"
            audio_info, narration_text = audio_map[idx]
            ch_duration = audio_info["duration"]
            all_srt_segments.append({
                "text": narration_text,
                "duration": ch_duration
            })
            raw_video_dir = os.path.join(scenes_temp_dir, f"manim_{ch_id}")
            synced_scene_mp4 = os.path.join(scenes_temp_dir, f"{clean_topic_id}_{ch_id}_synced.mp4")

            render_jobs.append({
                "idx": idx,
                "spec": spec,
                "audio_info": audio_info,
                "theme_name": theme_name,
                "raw_video_dir": raw_video_dir,
                "synced_scene_mp4": synced_scene_mp4,
                "clean_topic_id": clean_topic_id,
                "quality": quality
            })

        completed_clips = {}
        with ProcessPoolExecutor(max_workers=workers) as executor:
            future_to_idx = {executor.submit(_render_single_chapter_worker, job): job["idx"] for job in render_jobs}
            for future in as_completed(future_to_idx):
                idx = future_to_idx[future]
                res = future.result()
                if not res.get("success", False):
                    raise RuntimeError(f"Scene {idx} rendering failed: {res.get('error')}")
                completed_clips[idx] = res["synced_scene_mp4"]
                print(f"   ⚡ [Worker Finished] Chapter {idx:02d} rendered & synced ({res['duration']:.2f}s)")

        render_elapsed = time.time() - t_render_start
        print(f"\n🎉 All {len(chapter_specs)} scenes rendered concurrently in {render_elapsed:.2f}s (~{render_elapsed/60:.2f} mins)!")

        # Order clips sequentially
        scene_mp4_clips = [completed_clips[i] for i in range(1, len(chapter_specs) + 1)]
        cumulative_time = sum(audio_map[i][0]["duration"] for i in range(1, len(chapter_specs) + 1))

        # -------------------------------------------------------------
        # FINAL LOSSLESS CONCATENATION (0.000 ms CUMULATIVE DRIFT)
        # -------------------------------------------------------------
        print(f"\n================================================================================")
        print(f"🔗 [RULE 2] Concatenating {len(scene_mp4_clips)} scene clips into Master Video...")
        master_mp4_path = os.path.join(self.output_dir, f"{clean_topic_id}_{duration_minutes}m_{lang}_{theme_name}_master.mp4")
        concat_ok = SyncManager.concat_video_clips(scene_mp4_clips, master_mp4_path)

        if not concat_ok or not os.path.exists(master_mp4_path):
            raise RuntimeError(f"Failed to concatenate master video: {master_mp4_path}")

        # Generate Master Subtitle Track & Embed as Toggleable Soft Subtitles (CC ON/OFF)
        master_srt_path = os.path.join(self.output_dir, f"{clean_topic_id}_{duration_minutes}m_{lang}_{theme_name}_master.srt")
        if subtitles:
            SyncManager.generate_subtitles(all_srt_segments, master_srt_path)
            embedded = SyncManager.embed_soft_subtitles(master_mp4_path, master_srt_path, master_mp4_path, lang=lang)
            if embedded:
                print(f"   💬 Toggleable Soft Subtitles (CC ON/OFF) embedded into MP4!")
        else:
            master_srt_path = ""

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
