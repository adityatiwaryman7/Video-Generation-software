"""
Natural English and Hindi Narration Engine
Supports Edge Neural TTS with academic pronunciation normalization and exact FFprobe audio duration measurement.
"""

import os
import re
import subprocess
import json
from typing import Dict, Any, List

VOICE_CONFIG = {
    "en": {
        "primary": "en-US-ChristopherNeural",
        "secondary": "en-US-JennyNeural"
    },
    "hi": {
        "primary": "hi-IN-MadhurNeural",
        "secondary": "hi-IN-SwaraNeural"
    }
}

class SpeechEngine:
    def __init__(self, cache_dir: str = "smart_board/output/audio_cache"):
        self.cache_dir = os.path.abspath(cache_dir)
        os.makedirs(self.cache_dir, exist_ok=True)
        self.node_tts_script = os.path.abspath("smart_board/narration/synthesize_voice.js")
        self._ensure_node_script()

    def _ensure_node_script(self):
        code = """process.env.NODE_TLS_REJECT_UNAUTHORIZED = '0';
const fs = require('fs');
const path = require('path');
const { generateVoice } = require('../../lib/edge-tts');

async function main() {
  const jobPath = process.argv.slice(2).join(' ').trim();
  if (!jobPath || !fs.existsSync(jobPath)) {
    console.error('Job file not found:', jobPath);
    process.exit(1);
  }
  let job;
  try {
    job = JSON.parse(fs.readFileSync(jobPath, 'utf-8'));
  } catch (e) {
    console.error('Failed to parse job JSON:', e.message);
    process.exit(1);
  }

  const text = job.text;
  const voice = job.voice || 'en-US-ChristopherNeural';
  const outPath = job.outputPath;

  if (!text || !outPath) {
    console.error('Missing text or outputPath in job JSON');
    process.exit(1);
  }

  try {
    await generateVoice({ text, voice, outputPath: outPath });
    console.log('OK');
    process.exit(0);
  } catch (err) {
    console.error('TTS Error:', err.message);
    process.exit(1);
  }
}
main();
"""
        with open(self.node_tts_script, "w", encoding="utf-8") as f:
            f.write(code)


    def normalize_academic_text(self, text: str, lang: str = "en") -> str:
        """
        Pronunciation normalization for mathematical symbols, units, and scientific terms.
        Also sanitizes XML/SSML sensitive entities (like '&', '<', '>') that crash Edge-TTS stream.
        """
        if lang == "en":
            # Sanitize SSML characters
            text = text.replace("&", " and ")
            text = text.replace("<", " less than ")
            text = text.replace(">", " greater than ")
            # Powers
            text = re.sub(r'(\b[a-zA-Z0-9]+)\^2\b', r'\1 squared', text)
            text = re.sub(r'(\b[a-zA-Z0-9]+)\^3\b', r'\1 cubed', text)
            # Units
            text = re.sub(r'\b(\d+)\s*Ω\b', r'\1 ohms', text)
            text = re.sub(r'\b(\d+)\s*V\b', r'\1 volts', text)
            text = re.sub(r'\b(\d+)\s*A\b', r'\1 amperes', text)
            text = text.replace(" = ", " equals ")
            text = text.replace(" + ", " plus ")
            text = text.replace(" - ", " minus ")
            text = text.replace(" * ", " times ")
        elif lang == "hi":
            # Sanitize SSML characters
            text = text.replace("&", " और ")
            text = text.replace("<", " से कम ")
            text = text.replace(">", " से अधिक ")
            # Devanagari unit normalization
            text = re.sub(r'\b(\d+)\s*Ω\b', r'\1 ओम', text)
            text = re.sub(r'\b(\d+)\s*V\b', r'\1 वोल्ट', text)
            text = re.sub(r'\b(\d+)\s*A\b', r'\1 एम्पीयर', text)
            text = text.replace(" = ", " बराबर ")
            text = text.replace(" + ", " धन ")
            text = text.replace(" - ", " ऋण ")
            text = text.replace(" * ", " गुणा ")
        return text

    def get_audio_duration(self, audio_path: str) -> float:
        """
        Measures exact audio duration in seconds using ffprobe.
        """
        res = subprocess.run([
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=nw=1:nk=1",
            audio_path
        ], capture_output=True, text=True)
        try:
            return float(res.stdout.strip())
        except Exception:
            return 3.0

    def synthesize(self, text: str, lang: str = "en", segment_id: str = "seg_001") -> Dict[str, Any]:
        """
        Synthesizes natural speech and measures exact duration.
        """
        norm_text = self.normalize_academic_text(text, lang)
        voice = VOICE_CONFIG.get(lang, VOICE_CONFIG["en"])["primary"]
        out_filename = f"{segment_id}_{lang}.mp3"
        out_path = os.path.abspath(os.path.join(self.cache_dir, out_filename))

        if not os.path.exists(out_path):
            job_file = os.path.abspath(out_path + ".job.json")
            job_data = {
                "text": norm_text,
                "voice": voice,
                "outputPath": out_path
            }
            with open(job_file, "w", encoding="utf-8") as jf:
                json.dump(job_data, jf)

            rel_script = os.path.relpath(self.node_tts_script)
            rel_job = os.path.relpath(job_file)

            max_attempts = 2
            success = False
            for attempt in range(1, max_attempts + 1):
                try:
                    res = subprocess.run([
                        "node", rel_script, rel_job
                    ], capture_output=True, text=True, timeout=90)
                    if res.returncode == 0 and os.path.exists(out_path) and os.path.getsize(out_path) > 1000:
                        success = True
                        break
                    else:
                        print(f"[SpeechEngine] Attempt {attempt} failed: {res.stderr.strip()[:100]}")
                except subprocess.TimeoutExpired:
                    print(f"[SpeechEngine] Attempt {attempt} timed out after 90s for {segment_id}")

            if not success and not os.path.exists(out_path):
                print(f"[SpeechEngine] Generating tone fallback for {segment_id}")
                subprocess.run([
                    "ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
                    "-t", "4", "-q:a", "9", "-acodec", "libmp3lame", out_path
                ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if os.path.exists(job_file):
                try:
                    os.remove(job_file)
                except Exception:
                    pass

        duration = self.get_audio_duration(out_path)
        return {
            "segment_id": segment_id,
            "text": text,
            "normalized_text": norm_text,
            "lang": lang,
            "voice": voice,
            "audio_path": out_path,
            "duration": duration
        }
