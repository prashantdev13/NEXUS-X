class NexusV69Dashboard:
    def __init__(self, controller, audit):
        self.controller = controller
        self.audit = audit

    def snapshot(self):
        health = self.controller.health()
        audit = self.audit.run()
        return {
            "version": health["version"],
            "status": health["status"],
            "adapters": self.controller.list_adapters(),
            "adapter_count": health["adapter_count"],
            "components_found": audit["found"],
            "components_total": audit["total"],
            "pending_approvals": health["pending_approvals"],
            "live_adapter_execution": health["live_adapter_execution"],
            "code_execution": health["code_execution_allowed"],
            "file_application": health["file_application_allowed"],
            "automatic_memory_write": health["automatic_memory_write"],
        }

    def render_text(self):
        data = self.snapshot()
        return "\n".join([
            "========== NEXUS X V6.9 DASHBOARD ==========",
            f"Version: {data['version']}",
            f"Status: {data['status']}",
            f"Registered adapters: {data['adapter_count']}",
            f"Existing components found: {data['components_found']}/{data['components_total']}",
            f"Pending approvals: {data['pending_approvals']}",
            f"Live adapter execution: {data['live_adapter_execution']}",
            f"Code execution: {data['code_execution']}",
            f"File application: {data['file_application']}",
            f"Automatic memory write: {data['automatic_memory_write']}",
            "============================================",
        ])
