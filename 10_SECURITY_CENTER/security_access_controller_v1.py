class SecurityAccessController:

    def __init__(self):
        self.default_access = False

    def check_access(self, resource, approved=False):
        if not isinstance(resource, str) or not resource.strip():
            return {
                "granted": False,
                "reason": "Invalid resource"
            }

        if approved is not True:
            return {
                "granted": False,
                "reason": "Explicit approval required"
            }

        return {
            "granted": True,
            "resource": resource.strip(),
            "reason": "Approval check passed"
        }
