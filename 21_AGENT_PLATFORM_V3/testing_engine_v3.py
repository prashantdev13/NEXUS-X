class TestingEngineV3:
    VERSION = "3.0.0"

    def validate_result(self, result):
        checks = {
            "result_is_dictionary": isinstance(result, dict),
            "status_present": isinstance(result, dict) and "status" in result,
            "execution_disabled": isinstance(result, dict)
                and result.get("execution_allowed", False) is False
        }

        passed = sum(1 for value in checks.values() if value)

        return {
            "status": "PASS" if passed == len(checks) else "FAIL",
            "passed": passed,
            "failed": len(checks) - passed,
            "checks": checks,
            "execution_allowed": False
        }
