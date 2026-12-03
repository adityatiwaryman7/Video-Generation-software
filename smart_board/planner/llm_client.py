"""
Multi-Provider LLM Client for Aagron Smart Board AI Teacher
Supports:
  - Google Gemini API (GEMINI_API_KEY)
  - OpenAI API & OpenAI-compatible endpoints like Groq, OpenRouter, Ollama (OPENAI_API_KEY, OPENAI_BASE_URL)
Uses Python's standard library (urllib.request) so zero extra HTTP packages are required.
"""

import os
import json
import re
import urllib.request
import urllib.error
from typing import Dict, Any, Optional, List


# Curated set of reliable Lucide icon names that exist in lib/node_modules/lucide-static/icons/
SUGGESTED_LUCIDE_ICONS = [
    "cpu", "code", "terminal", "database", "server", "cloud", "globe", "compass",
    "rocket", "atom", "flask-conical", "microscope", "dna", "brain", "heart",
    "book-open", "graduation-cap", "lightbulb", "sparkles", "layers", "workflow",
    "git-branch", "lock", "shield", "key", "wifi", "smartphone", "laptop",
    "bar-chart-3", "trending-up", "pie-chart", "coins", "wallet", "landmark",
    "scale", "briefcase", "target", "award", "trophy", "crown", "star",
    "castle", "scroll-text", "stamp", "sailboat", "shovel", "flame", "swords",
    "bath", "waves", "droplets", "sun", "moon", "leaf", "trees", "mountain",
    "wrench", "settings", "zap", "battery", "magnet", "clock", "calendar",
    "palette", "music", "camera", "video", "users", "message-circle", "check-circle"
]


def load_dotenv_file(env_path: str = ".env") -> None:
    """Lightweight .env loader without external dependencies."""
    if not os.path.exists(env_path):
        return
    try:
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k = k.strip()
                v = v.strip().strip('"').strip("'")
                if k and k not in os.environ:
                    os.environ[k] = v
    except Exception:
        pass


class LLMClient:
    """Unified client for Gemini and OpenAI-compatible APIs."""

    def __init__(
        self,
        provider: Optional[str] = None,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        base_url: Optional[str] = None,
    ):
        load_dotenv_file()
        self.provider = (provider or os.environ.get("LLM_PROVIDER") or "auto").lower().strip()
        self.api_key = (api_key or "").strip()
        self.model = (model or os.environ.get("LLM_MODEL") or "").strip()
        self.base_url = (base_url or os.environ.get("OPENAI_BASE_URL") or "").strip()

        # Auto-detect provider if not explicitly specified
        if self.provider == "auto":
            if self.api_key:
                if self.api_key.startswith("AIza"):
                    self.provider = "gemini"
                else:
                    self.provider = "openai"
            elif os.environ.get("GEMINI_API_KEY"):
                self.provider = "gemini"
                self.api_key = os.environ.get("GEMINI_API_KEY", "").strip()
            elif os.environ.get("OPENAI_API_KEY"):
                self.provider = "openai"
                self.api_key = os.environ.get("OPENAI_API_KEY", "").strip()
            else:
                self.provider = "none"
        else:
            if not self.api_key:
                if self.provider == "gemini":
                    self.api_key = os.environ.get("GEMINI_API_KEY", "").strip()
                elif self.provider in ("openai", "custom"):
                    self.api_key = os.environ.get("OPENAI_API_KEY", "").strip()

        if not self.model:
            if self.provider == "gemini":
                self.model = "gemini-2.5-flash"
            elif self.provider in ("openai", "custom"):
                self.model = "gpt-4o-mini"

    def is_configured(self) -> bool:
        if self.provider == "none":
            return False
        if self.provider == "custom" and self.base_url:
            return True  # Local endpoints like Ollama may not require an API key
        return bool(self.api_key)

    def _http_post_json(self, url: str, headers: Dict[str, str], payload: Dict[str, Any], timeout: int = 60) -> Dict[str, Any]:
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                body = resp.read().decode("utf-8")
                return json.loads(body)
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"LLM HTTP {e.code} error: {err_body[:400]}")
        except urllib.error.URLError as e:
            raise RuntimeError(f"LLM network error: {e.reason}")

    def _extract_json(self, text: str) -> Dict[str, Any]:
        text = text.strip()
        # Strip markdown fences if present
        fence_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
        if fence_match:
            text = fence_match.group(1)
        else:
            start = text.find("{")
            end = text.rfind("}")
            if start != -1 and end != -1 and end > start:
                text = text[start:end + 1]
        return json.loads(text)

    def _call_gemini(self, prompt: str) -> str:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.4,
                "responseMimeType": "application/json"
            }
        }
        headers = {"Content-Type": "application/json"}
        res = self._http_post_json(url, headers, payload)
        candidates = res.get("candidates", [])
        if not candidates:
            raise RuntimeError(f"Gemini returned no candidates: {res}")
        parts = candidates[0].get("content", {}).get("parts", [])
        return "".join(p.get("text", "") for p in parts)

    def _call_openai_compat(self, prompt: str) -> str:
        base = self.base_url.rstrip("/") if self.base_url else "https://api.openai.com/v1"
        url = f"{base}/chat/completions"
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        payload = {
            "model": self.model,
            "temperature": 0.4,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": "You are an expert educational curriculum designer. Always respond with valid JSON only."},
                {"role": "user", "content": prompt}
            ]
        }
        res = self._http_post_json(url, headers, payload)
        choices = res.get("choices", [])
        if not choices:
            raise RuntimeError(f"OpenAI API returned no choices: {res}")
        return choices[0]["message"]["content"]

    def generate_curriculum_plan(self, topic: str, duration_minutes: int, lang: str = "en") -> Dict[str, Any]:
        """
        Calls the configured LLM API to generate a rich, structured multi-chapter tutorial plan
        compatible with TwoPassDirector.TOPIC_KNOWLEDGE_BASE format.
        """
        if not self.is_configured():
            raise RuntimeError("LLMClient is not configured with an API key.")

        num_chapters = max(1, int(duration_minutes))
        is_hindi = (lang.lower() in ["hi", "hindi"])
        lang_instruction = (
            "Write all titles, points, and myth/fact pairs in clear, natural Hindi (Devanagari script) for the '_hi' fields AND English for the '_en' fields."
            if is_hindi else
            "Write all titles, points, and myth/fact pairs in clear, engaging English for the '_en' fields (you may copy them to '_hi' as well)."
        )

        icons_csv = ", ".join(SUGGESTED_LUCIDE_ICONS)
        prompt = f"""Design a complete, engaging {num_chapters}-chapter video tutorial curriculum on the topic: "{topic}".
{lang_instruction}

Return ONLY a valid JSON object matching this exact schema:
{{
  "title_en": "Catchy, clear tutorial title in English",
  "title_hi": "Catchy, clear tutorial title in Hindi (or English if en)",
  "subject": "Subject category (e.g., Programming, Physics, Finance, History, Biology)",
  "class": "Target level (e.g., Beginner, Class 8-10, All Levels)",
  "scientific_doodle": "one icon name from the allowed list",
  "hook_q_en": "An intriguing opening question about the topic",
  "hook_q_hi": "An intriguing opening question in Hindi",
  "chapters": [
    {{
      "title_en": "Short chapter title (3-6 words)",
      "title_hi": "Short chapter title in Hindi",
      "points_en": ["Concise factual bullet 1 (max 9 words)", "Concise factual bullet 2 (max 9 words)", "Concise factual bullet 3 (max 9 words)"],
      "points_hi": ["Bullet 1 in Hindi", "Bullet 2 in Hindi", "Bullet 3 in Hindi"],
      "myth_en": ["A common misconception about this chapter", "The accurate factual truth"],
      "myth_hi": ["Common misconception in Hindi", "Accurate factual truth in Hindi"],
      "doodle_primary": "icon name from allowed list",
      "doodle_secondary": "different icon name from allowed list"
    }}
  ]
}}

Rules:
1. Generate EXACTLY {num_chapters} distinct, progressive chapters (from fundamentals to mastery/summary).
2. Keep every bullet point under 55 characters so it fits cleanly on a whiteboard without wrapping.
3. Do NOT use '&', '<', or '>' inside text strings; write 'and', 'less than', 'greater than' instead.
4. For `doodle_primary`, `doodle_secondary`, and `scientific_doodle`, pick ONLY from these Lucide icon names:
   {icons_csv}
"""

        if self.provider == "gemini":
            raw_text = self._call_gemini(prompt)
        else:
            raw_text = self._call_openai_compat(prompt)

        data = self._extract_json(raw_text)

        # Normalize & validate structure
        chapters = data.get("chapters", [])
        if not isinstance(chapters, list) or len(chapters) == 0:
            raise RuntimeError("LLM returned empty chapters list.")

        for ch in chapters:
            # Ensure myth_en / myth_hi are 2-tuples
            for mk in ("myth_en", "myth_hi"):
                val = ch.get(mk)
                if isinstance(val, list) and len(val) >= 2:
                    ch[mk] = (str(val[0]), str(val[1]))
                elif not isinstance(val, tuple):
                    ch[mk] = (f"Common myth about {topic}", f"Clear factual explanation of {topic}")
            # Ensure points lists have at least 3 items
            for pk in ("points_en", "points_hi"):
                pts = ch.get(pk) or []
                if not isinstance(pts, list):
                    pts = [str(pts)]
                while len(pts) < 3:
                    pts.append(f"Key concept of {topic}")
                ch[pk] = [str(p)[:70] for p in pts[:4]]

        return data
