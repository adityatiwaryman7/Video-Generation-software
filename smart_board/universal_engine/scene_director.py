"""
PART 2: SEMANTIC CONCEPT EXTRACTION & TIME ALLOCATION
Storyboarder that breaks topics into chapters, extracts visual keywords,
and performs audio-first millisecond timestamp budgeting.
"""

import os
import sys
import re
from typing import Dict, Any, List

# Ensure UTF-8 on Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

from smart_board.narration.speech_engine import SpeechEngine

class SceneDirector:
    def __init__(self, cache_dir: str = "smart_board/output/audio_cache"):
        self.speech_engine = SpeechEngine(cache_dir=cache_dir)

    def storyboard_topic(self, topic: str, duration_minutes: int = 5, lang: str = "en") -> List[Dict[str, Any]]:
        """
        Extracts semantic concepts, visual keywords, and sets up 30-60 second chapters.
        """
        is_hindi = (lang.lower() in ["hi", "hindi"])
        num_chapters = max(1, duration_minutes)

        from smart_board.planner.two_pass_director import TwoPassDirector
        plan = TwoPassDirector.run_pass_1_director(topic, duration_minutes, lang=lang)
        scene_specs = TwoPassDirector.run_pass_2_scene_writer(plan)

        timed_chapters = []
        for idx, sc in enumerate(scene_specs, start=1):
            ch_title = sc.get("chapter_title", f"Chapter {idx}")
            steps = sc.get("teaching_steps", [])
            narration = steps[0].get("narration", "") if steps else ""
            actions = steps[0].get("board_actions", []) if steps else []

            # Extract Primary Visual Keyword
            keyword = self._extract_visual_keyword(narration, ch_title, actions, is_hindi)

            clean_topic = re.sub(r'[^a-zA-Z0-9_]', '', topic.lower().replace(" ", "_"))[:15]
            seg_id = f"univ_{clean_topic}_{idx:02d}_{lang}"
            audio_info = self.speech_engine.synthesize(narration, lang=lang, segment_id=seg_id)
            duration = audio_info["duration"]

            # Headings to write on board
            headings = []
            for act in actions:
                if act.get("type") == "WRITE_TEXT":
                    headings.append(act.get("text", ""))

            timed_chapters.append({
                "chapter_index": idx,
                "title": ch_title,
                "narration": narration,
                "audio_path": audio_info["audio_path"],
                "duration": duration,
                "visual_keyword": keyword,
                "headings": headings,
                "actions": actions,
                "language": lang
            })

        return timed_chapters

    def _extract_visual_keyword(self, text: str, title: str, actions: List[Dict[str, Any]], is_hindi: bool) -> str:
        # Check explicit doodle in actions first
        for a in actions:
            if a.get("type") == "DRAW_DOODLE":
                return a.get("doodle", "sun")

        # Semantic keywords mapping
        keywords_en = [
            "sun", "water", "cloud", "rain", "ocean", "tree", "plant", "leaf",
            "car", "rocket", "airplane", "apple", "fish", "star", "atom",
            "magnet", "heart", "brain", "lightning", "book", "cell", "stomach"
        ]
        text_lower = (title + " " + text).lower()
        for kw in keywords_en:
            if kw in text_lower:
                return kw

        # Default child-friendly fallback
        return "sun" if not is_hindi else "सूरज"
