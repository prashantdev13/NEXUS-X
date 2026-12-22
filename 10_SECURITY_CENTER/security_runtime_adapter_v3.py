from threading import Lock
from security_runtime_adapter_v2 import SecurityRuntimeAdapterV2


class SecurityRuntimeAdapterV3(SecurityRuntimeAdapterV2):

    VERSION = "3.0.0"

    def __init__(self):
        super().__init__()
        self._seen_request_keys = set()
        self._request_lock = Lock()

    def request_sensitive_action(self, task_id, action, resource=None):

        if not isinstance(task_id, str) or not isinstance(action, str):
            return super().request_sensitive_action(
                task_id, action, resource
            )

        request_key = (task_id, action)

        with self._request_lock:

            if request_key in self._seen_request_keys:
                return {
                    "status": "REJECTED",
                    "reason": "DUPLICATE_APPROVAL_REQUEST",
                    "execution_allowed": False
                }

            result = super().request_sensitive_action(
                task_id,
                action,
                resource
            )

            if result.get("status") == "APPROVAL_PENDING":
                self._seen_request_keys.add(request_key)

            return result
