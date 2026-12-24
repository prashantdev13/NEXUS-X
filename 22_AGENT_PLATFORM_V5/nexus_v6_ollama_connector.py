import json
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError


class NexusOllamaConnectorV6:
    VERSION = "6.0.0"
    BASE_URL = "http://127.0.0.1:11434"
    EXECUTION_ALLOWED = False

    def __init__(
        self,
        request_timeout=60,
        health_timeout=5,
        base_url=None,
    ):
        if not isinstance(request_timeout, (int, float)) or not 1 <= request_timeout <= 300:
            raise ValueError("request_timeout must be between 1 and 300 seconds")

        if not isinstance(health_timeout, (int, float)) or not 1 <= health_timeout <= 30:
            raise ValueError("health_timeout must be between 1 and 30 seconds")

        selected_url = base_url or self.BASE_URL
        if not isinstance(selected_url, str) or not selected_url.startswith("http://127.0.0.1:"):
            raise ValueError("Only local Ollama HTTP endpoints are allowed")

        self.base_url = selected_url.rstrip("/")
        self.request_timeout = float(request_timeout)
        self.health_timeout = float(health_timeout)

    def _request(self, endpoint, method="GET", payload=None, timeout=None):
        allowed = {"/api/tags", "/api/generate"}
        if endpoint not in allowed:
            raise ValueError("Endpoint is not allowed")

        if method not in ("GET", "POST"):
            raise ValueError("HTTP method is not allowed")

        if endpoint == "/api/tags" and method != "GET":
            raise ValueError("Invalid method for tags endpoint")

        if endpoint == "/api/generate" and method != "POST":
            raise ValueError("Invalid method for generate endpoint")

        data = None
        headers = {"Accept": "application/json"}

        if payload is not None:
            data = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"

        request = Request(
            self.base_url + endpoint,
            data=data,
            headers=headers,
            method=method,
        )

        selected_timeout = self.request_timeout if timeout is None else float(timeout)

        with urlopen(request, timeout=selected_timeout) as response:
            raw = response.read(2_000_001)

        if len(raw) > 2_000_000:
            raise ValueError("Ollama response exceeds size limit")

        result = json.loads(raw.decode("utf-8"))

        if not isinstance(result, dict):
            raise ValueError("Ollama response must be a JSON object")

        return result

    def check_status(self):
        try:
            data = self._request(
                "/api/tags",
                method="GET",
                timeout=self.health_timeout,
            )

            raw_models = data.get("models", [])
            if not isinstance(raw_models, list):
                raise ValueError("Invalid Ollama model list")

            models = []
            for item in raw_models:
                if not isinstance(item, dict):
                    continue

                name = item.get("name")
                if not isinstance(name, str) or not name.strip():
                    continue

                models.append({
                    "name": name,
                    "model": item.get("model", name),
                    "size": item.get("size"),
                    "digest": item.get("digest"),
                    "modified_at": item.get("modified_at"),
                })

            return {
                "status": "ONLINE",
                "model_count": len(models),
                "models": models,
                "health_timeout": self.health_timeout,
                "execution_allowed": False,
            }

        except (URLError, HTTPError, TimeoutError, OSError,
                ValueError, json.JSONDecodeError) as exc:
            return {
                "status": "OFFLINE",
                "model_count": 0,
                "models": [],
                "error_type": type(exc).__name__,
                "execution_allowed": False,
            }

    def generate_text(self, model, prompt):
        if not isinstance(model, str) or not model.strip():
            return {"status": "INVALID_MODEL", "execution_allowed": False}

        if not isinstance(prompt, str) or not prompt.strip():
            return {"status": "INVALID_PROMPT", "execution_allowed": False}

        if len(prompt) > 15000:
            return {"status": "PROMPT_TOO_LARGE", "execution_allowed": False}

        status = self.check_status()
        if status.get("status") != "ONLINE":
            return {"status": "OFFLINE", "execution_allowed": False}

        available = [
            item["name"] for item in status["models"]
            if isinstance(item, dict) and isinstance(item.get("name"), str)
        ]

        if model not in available:
            return {
                "status": "MODEL_NOT_FOUND",
                "available_models": available,
                "execution_allowed": False,
            }

        try:
            result = self._request(
                "/api/generate",
                method="POST",
                payload={
                    "model": model,
                    "prompt": prompt,
                    "stream": False,
                },
            )

            response_text = result.get("response")
            if not isinstance(response_text, str) or not response_text.strip():
                return {"status": "EMPTY_RESPONSE", "execution_allowed": False}

            if len(response_text) > 50000:
                return {"status": "RESPONSE_TOO_LARGE", "execution_allowed": False}

            return {
                "status": "RESPONSE_RECEIVED",
                "model": model,
                "response": response_text,
                "execution_allowed": False,
            }

        except (URLError, HTTPError, TimeoutError, OSError,
                ValueError, json.JSONDecodeError) as exc:
            return {
                "status": "REQUEST_FAILED",
                "error_type": type(exc).__name__,
                "execution_allowed": False,
            }

    def generate_code(self, model, task):
        result = self.generate_text(model, task)

        if result.get("status") != "RESPONSE_RECEIVED":
            return {
                **result,
                "code": None,
                "execution_performed": False,
            }

        return {
            "status": "DRAFT_GENERATED",
            "model": model,
            "code": result["response"],
            "execution_performed": False,
            "note": "Draft only. Human review and approval required.",
        }
