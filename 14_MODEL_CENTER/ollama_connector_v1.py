import json
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError


class OllamaConnector:

    BASE_URL = "http://127.0.0.1:11434"
    TIMEOUT = 30

    def health_check(self):
        try:
            with urlopen(
                self.BASE_URL + "/api/tags",
                timeout=self.TIMEOUT
            ) as response:
                data = json.loads(response.read().decode("utf-8"))

            return {
                "status": "ONLINE",
                "models": data.get("models", [])
            }

        except (URLError, HTTPError, TimeoutError, OSError):
            return {
                "status": "OFFLINE",
                "reason": "Ollama server unavailable"
            }

        except (ValueError, json.JSONDecodeError):
            return {
                "status": "ERROR",
                "reason": "Invalid server response"
            }

    def generate(self, model, prompt):

        if not isinstance(model, str) or not model.strip():
            return {"status": "INVALID_MODEL"}

        if not isinstance(prompt, str) or not prompt.strip():
            return {"status": "INVALID_PROMPT"}

        if len(prompt) > 8000:
            return {"status": "PROMPT_TOO_LONG"}

        payload = {
            "model": model.strip(),
            "prompt": prompt,
            "stream": False
        }

        request = Request(
            self.BASE_URL + "/api/generate",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        try:
            with urlopen(request, timeout=self.TIMEOUT) as response:
                result = json.loads(
                    response.read().decode("utf-8")
                )

            return {
                "status": "SUCCESS",
                "response": result.get("response", "")
            }

        except HTTPError as error:
            return {"status": "HTTP_ERROR", "code": error.code}

        except (URLError, TimeoutError, OSError):
            return {"status": "CONNECTION_ERROR"}

        except (ValueError, json.JSONDecodeError):
            return {"status": "INVALID_RESPONSE"}
