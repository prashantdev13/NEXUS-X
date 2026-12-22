from threading import Lock

from security_runtime_adapter_v2 import SecurityRuntimeAdapterV2
from approval_execution_bridge_v2 import ApprovalExecutionBridgeV2


class SecurityRuntimeAdapterV4(SecurityRuntimeAdapterV2):

    VERSION = "4.0.0"

    def __init__(self):
        super().__init__()

        # Replace the unused V1 bridge with the protected V2 bridge.
        self.approval_bridge = ApprovalExecutionBridgeV2()

        self._seen_request_keys = set()
        self._request_lock = Lock()
        self._approval_lock = Lock()

        self.execution_allowed = False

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
                task_id, action, resource
            )

            if result.get("status") == "APPROVAL_PENDING":
                self._seen_request_keys.add(request_key)

            self.execution_allowed = False
            return result

    def resolve_approval(self, approval_id, approved):

        with self._approval_lock:

            result = super().resolve_approval(
                approval_id, approved
            )

            self.execution_allowed = False
            return result
