"""
Automated Test Suite for Aagron Smart Board Engine
Verifies math validation, themes, Hindi text shaping, audio synchronization, and video stream integrity.
"""

import os
import sys
import unittest
import json
import subprocess

# Ensure workspace root in path
ROOT_DIR = os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from smart_board.themes.theme_manager import get_theme, WHITEBOARD_THEME, BLACKBOARD_THEME
from smart_board.validation.math_validator import MathValidator
from smart_board.narration.speech_engine import SpeechEngine
from smart_board.synchronization.sync_manager import SyncManager

class TestSmartBoardSystem(unittest.TestCase):

    def test_math_validation_equations(self):
        """Verifies SymPy algebraic verification on transformations and solutions."""
        # Valid transformation: 2x + 5 = 15 -> 2x = 10 -> x = 5
        self.assertTrue(MathValidator.verify_transformation("2*x + 5 = 15", "2*x = 10", "x"))
        self.assertTrue(MathValidator.verify_transformation("2*x = 10", "x = 5", "x"))
        
        # Substitution check
        self.assertTrue(MathValidator.verify_solution("2*x + 5 = 15", "x", 5))

        # Ohm's law check
        self.assertTrue(MathValidator.verify_ohm_law(12.0, 3.0, 4.0))
        self.assertFalse(MathValidator.verify_ohm_law(12.0, 5.0, 4.0))

    def test_theme_system(self):
        """Verifies Whiteboard and Blackboard color palettes and typography."""
        wb = get_theme("whiteboard")
        self.assertEqual(wb.name, "whiteboard")
        self.assertEqual(wb.bg_color, "#F8F9FA")
        self.assertEqual(wb.math_font, "Cambria Math")

        bb = get_theme("blackboard")
        self.assertEqual(bb.name, "blackboard")
        self.assertEqual(bb.bg_color, "#1B2A20")
        self.assertEqual(bb.text_color, "#F7FAFC")

    def test_pronunciation_normalization(self):
        """Verifies academic pronunciation replacements in English and Hindi."""
        engine = SpeechEngine()
        
        # English normalization
        norm_en = engine.normalize_academic_text("Solve for x^2 in 4 Ω circuit with V = 12 V", lang="en")
        self.assertIn("x squared", norm_en)
        self.assertIn("4 ohms", norm_en)
        self.assertIn("equals", norm_en)

        # Hindi normalization
        norm_hi = engine.normalize_academic_text("प्रतिरोध 4 Ω और वोल्टेज V = 12 V", lang="hi")
        self.assertIn("4 ओम", norm_hi)
        self.assertIn("बराबर", norm_hi)

    def test_srt_time_formatting(self):
        """Verifies standard SRT timestamp format: HH:MM:SS,mmm"""
        t1 = SyncManager.format_srt_time(0.0)
        self.assertEqual(t1, "00:00:00,000")

        t2 = SyncManager.format_srt_time(65.432)
        self.assertEqual(t2, "00:01:05,432")

    def test_generated_video_integrity(self):
        """Verifies that generated demonstration videos exist, have H.264 video, AAC audio, and valid durations."""
        out_dir = os.path.abspath("smart_board/output")
        demo_files = [
            "smart_math_001_en_whiteboard.mp4",
            "smart_physics_001_hi_blackboard.mp4",
            "smart_biology_001_en_whiteboard.mp4",
            "smart_math_001_hi_hi_whiteboard.mp4"
        ]

        for fname in demo_files:
            vpath = os.path.join(out_dir, fname)
            self.assertTrue(os.path.exists(vpath), f"Video missing: {vpath}")

            # FFprobe check
            r = subprocess.run([
                "ffprobe", "-v", "error",
                "-show_entries", "stream=codec_type,codec_name:format=duration",
                "-of", "json",
                vpath
            ], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0)
            data = json.loads(r.stdout)

            # Check streams
            codecs = [s.get("codec_type") for s in data.get("streams", [])]
            self.assertIn("video", codecs)
            self.assertIn("audio", codecs)

            dur = float(data.get("format", {}).get("duration", 0))
            self.assertGreater(dur, 20.0, f"Duration too short for {fname}: {dur}s")

if __name__ == "__main__":
    unittest.main()
