class OllamaModelManager:

    def __init__(self, connector):
        self.connector = connector

    def list_models(self):
        result = self.connector.health_check()

        if result.get("status") != "ONLINE":
            return {
                "status": "ENGINE_OFFLINE",
                "models": []
            }

        models = result.get("models", [])

        return {
            "status": "SUCCESS",
            "count": len(models),
            "models": [
                model.get("name", "UNKNOWN")
                for model in models
            ]
        }

    def is_model_available(self, model_name):

        if not isinstance(model_name, str) or not model_name.strip():
            return False

        result = self.list_models()

        if result.get("status") != "SUCCESS":
            return False

        return model_name.strip() in result["models"]
