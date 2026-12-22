class AIResponseValidator:

    VERSION = "1.0.0"
    MAX_RESPONSE_LENGTH = 100_000

    def validate_response(self, response):

        if not isinstance(response, str):
            return {
                "valid": False,
                "status": "REJECTED",
                "reason": "INVALID_RESPONSE_TYPE"
            }

        if not response.strip():
            return {
                "valid": False,
                "status": "REJECTED",
                "reason": "EMPTY_RESPONSE"
            }

        if len(response) > self.MAX_RESPONSE_LENGTH:
            return {
                "valid": False,
                "status": "REJECTED",
                "reason": "RESPONSE_TOO_LARGE"
            }

        if "\x00" in response:
            return {
                "valid": False,
                "status": "REJECTED",
                "reason": "NULL_CHARACTER_DETECTED"
            }

        if any(
            ord(char) < 32 and char not in "\n\r\t"
            for char in response
        ):
            return {
                "valid": False,
                "status": "REJECTED",
                "reason": "INVALID_CONTROL_CHARACTER"
            }

        return {
            "valid": True,
            "status": "VALID",
            "character_count": len(response)
        }
