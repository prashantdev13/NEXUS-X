from threading import Lock

from security_runtime_adapter_v4 import SecurityRuntimeAdapterV4


class SecurityRuntimeAdapterV5(SecurityRuntimeAdapterV4):

    VERSION = "5.0.0"

    def __init__(self):
        super().__init__()

        # One shared lock for request and resolution operations.
        self._state_lock = Lock()

        self.execution_allowed = False

    def request_sensitive_action(self, task_id, action, resource=None):

        with self._state_lock:

            result = super().request_sensitive_action(
                task_id, action, resource
            )

            self.execution_allowed = False
            return result

    def resolve_approval(self, approval_id, approved):

        with self._state_lock:

            result = super().resolve_approval(
                approval_id, approved
            )

            self.execution_allowed = False
            return result
