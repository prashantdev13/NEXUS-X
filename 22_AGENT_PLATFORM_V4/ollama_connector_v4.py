import json
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError


class OllamaConnectorV4:
    VERSION = "4.0.0"
    BASE_URL = "http://127.0.0.1:11434"

    def health(self):
        try:
            request = Request(self.BASE_URL + "/api/tags")
            with urlopen(request, timeout=3) as response:
                data = json.loads(response.read().decode("utf-8"))

            models = [
                item.get("name", "")
                for item in data.get("models", [])
                if isinstance(item, dict)
            ]

            return {
                "status": "ONLINE",
                "models": models,
                "model_count": len(models)
            }
        except (URLError, HTTPError, TimeoutError, ValueError, OSError):
            return {
                "status": "OFFLINE",
                "models": [],
                "model_count": 0
            }

    def generate(self, prompt, model):
        if not isinstance(prompt, str) or not prompt.strip():
            return {"status": "INVALID_PROMPT"}

        if not isinstance(model, str) or not model.strip():
            return {"status": "MODEL_REQUIRED"}

        if len(prompt) > 12000:
            return {"status": "PROMPT_TOO_LARGE"}

        safe_prompt = (
            "You are a coding assistant. Provide suggestions only. "
            "Never execute commands, modify files, or perform actions. "
            "Explain risks and keep suggestions limited to the project.\n\n"
            + prompt.strip()
        )

        payload = json.dumps({
            "model": model,
            "prompt": safe_prompt,
            "stream": False
        }).encode("utf-8")

        request = Request(
            self.BASE_URL + "/api/generate",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        try:
            with urlopen(request, timeout=90) as response:
                data = json.loads(response.read().decode("utf-8"))

            return {
                "status": "GENERATED",
                "response": data.get("response", ""),
                "model": model,
                "execution_allowed": False
            }
        except (URLError, HTTPError, TimeoutError, ValueError, OSError):
            return {
                "status": "AI_UNAVAILABLE",
                "execution_allowed": False
            }
