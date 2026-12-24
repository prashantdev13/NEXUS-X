import json
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError


class NexusOllamaConnectorV5:
    VERSION = "5.0.0"
    BASE_URL = "http://127.0.0.1:11434"

    def _request(self, endpoint, method="GET", payload=None):
        url = self.BASE_URL + endpoint
        data = None

        headers = {"Accept": "application/json"}

        if payload is not None:
            data = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"

        request = Request(
            url,
            data=data,
            headers=headers,
            method=method
        )

        with urlopen(request, timeout=10) as response:
            return json.loads(response.read().decode("utf-8"))

    def check_status(self):
        try:
            data = self._request("/api/tags")
            models = data.get("models", [])

            return {
                "status": "ONLINE",
                "model_count": len(models),
                "models": [
                    item.get("name")
                    for item in models
                    if item.get("name")
                ],
                "execution_allowed": False
            }

        except (URLError, HTTPError, TimeoutError, OSError,
                ValueError, json.JSONDecodeError) as exc:
            return {
                "status": "OFFLINE",
                "model_count": 0,
                "models": [],
                "error": str(exc),
                "execution_allowed": False
            }

    def generate_code(self, model, task):
        if not isinstance(model, str) or not model.strip():
            raise ValueError("Model name is required")

        if not isinstance(task, str) or not task.strip():
            raise ValueError("Task description is required")

        if len(task) > 15000:
            raise ValueError("Task description too large")

        status = self.check_status()

        if status["status"] != "ONLINE":
            return {
                "status": "OFFLINE",
                "code": None,
                "execution_performed": False
            }

        if model not in status["models"]:
            return {
                "status": "MODEL_NOT_FOUND",
                "available_models": status["models"],
                "code": None,
                "execution_performed": False
            }

        prompt = (
            "You are a careful software development assistant. "
            "Generate code drafts only. Never execute code, "
            "modify files, run commands, or request destructive actions. "
            "Return the requested code clearly.\n\n"
            "USER TASK:\n" + task
        )

        try:
            result = self._request(
                "/api/generate",
                method="POST",
                payload={
                    "model": model,
                    "prompt": prompt,
                    "stream": False
                }
            )

            generated = result.get("response")

            if not isinstance(generated, str) or not generated.strip():
                return {
                    "status": "EMPTY_RESPONSE",
                    "code": None,
                    "execution_performed": False
                }

            return {
                "status": "DRAFT_GENERATED",
                "model": model,
                "code": generated,
                "execution_performed": False,
                "note": "Draft only. Review and human approval required."
            }

        except (URLError, HTTPError, TimeoutError, OSError,
                ValueError, json.JSONDecodeError) as exc:
            return {
                "status": "ERROR",
                "error": str(exc),
                "code": None,
                "execution_performed": False
            }
