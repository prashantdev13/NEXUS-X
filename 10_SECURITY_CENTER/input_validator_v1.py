class InputValidator:

    def __init__(self, max_length=5000):
        self.max_length = max_length

    def validate(self, value):
        if not isinstance(value, str):
            return {"valid": False, "reason": "Input must be text"}

        if not value.strip():
            return {"valid": False, "reason": "Input is empty"}

        if len(value) > self.max_length:
            return {"valid": False, "reason": "Input is too long"}

        return {"valid": True, "reason": "Input accepted"}
