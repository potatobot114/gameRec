import os
import json
from pathlib import Path
from google import genai
from google.genai import types


class GeminiManager:
    def __init__(self, json_path, settings_path="gemini_setting.json"):
        self.json_path = json_path
        self.settings_path = Path(settings_path)
        self.model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        self.settings = self._load_settings()
        if not os.getenv("GEMINI_API_KEY"):
            raise ValueError("GEMINI_API_KEY environment variable is not set.")
        self.client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

    def _load_settings(self):
        if not self.settings_path.exists():
            raise FileNotFoundError(f"Gemini settings file not found: {self.settings_path}")

        with self.settings_path.open("r", encoding="utf-8") as file:
            settings = json.load(file)

        system_instruction = settings.get("system_instruction", "").strip()
        prompt_template = settings.get("prompt_template", "").strip()

        if not system_instruction:
            raise ValueError("Missing 'system_instruction' in gemini_setting.json")
        if not prompt_template:
            raise ValueError("Missing 'prompt_template' in gemini_setting.json")

        return {
            "system_instruction": system_instruction,
            "prompt_template": prompt_template,
        }

    def _build_request_config(self):
        return types.GenerateContentConfig(
            systemInstruction=self.settings["system_instruction"],
            tools=[types.Tool(googleSearch=types.GoogleSearch())],
            temperature=1.0,
        )

    def _extract_response_text(self, response):
        raw_text = getattr(response, "text", "") or ""
        if raw_text:
            return raw_text.strip()

        candidates = getattr(response, "candidates", []) or []
        text_parts = []
        for candidate in candidates:
            content = getattr(candidate, "content", None)
            if not content:
                continue
            for part in getattr(content, "parts", []) or []:
                part_text = getattr(part, "text", "")
                if part_text:
                    text_parts.append(part_text)

        return "\n".join(text_parts).strip()

    def _clean_json_text(self, text):
        cleaned = text.strip()
        if cleaned.startswith("```"):
            lines = cleaned.splitlines()
            if lines:
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            cleaned = "\n".join(lines).strip()
        return cleaned

    def _parse_json_response(self, text):
        cleaned = self._clean_json_text(text)

        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            start = cleaned.find("{")
            end = cleaned.rfind("}")
            if start != -1 and end != -1 and start < end:
                return json.loads(cleaned[start : end + 1])
            raise
                
    def get_game_vibe_scout(self, game_name: str):
        try:
            prompt = self.settings["prompt_template"].format(game_name=game_name)
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=self._build_request_config(),
            )
        except Exception as exc:
            return {"error": f"Gemini request failed: {exc}"}

        raw_text = self._extract_response_text(response)
        if not raw_text:
            return {"error": "Gemini returned an empty response", "raw": str(response)}

        try:
            return self._parse_json_response(raw_text)
        except json.JSONDecodeError:
            return {"error": "Failed to parse JSON", "raw": raw_text}
