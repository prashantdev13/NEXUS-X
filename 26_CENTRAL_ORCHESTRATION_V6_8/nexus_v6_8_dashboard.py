class NexusV68Dashboard:
    def __init__(self, orchestrator, integration_layer):
        self.orchestrator = orchestrator
        self.integration_layer = integration_layer

    def snapshot(self):
        health = self.orchestrator.health()
        integration = self.integration_layer.health()
        return {
            "version": health["version"],
            "system_status": health["status"],
            "registered_agents": self.orchestrator.registry.list_agents(),
            "tasks": self.orchestrator.list_tasks(),
            "task_count": health["task_count"],
            "available_legacy_components": integration["available_components"],
            "total_legacy_components": integration["total_components"],
            "live_integration": integration["live_integration"],
            "execution_allowed": health["code_execution_allowed"],
            "file_application_allowed": health["file_application_allowed"],
            "automatic_memory_write": health["automatic_memory_write"],
        }

    def render_text(self):
        data = self.snapshot()
        lines = [
            "========== NEXUS X DASHBOARD ==========",
            f"Version: {data['version']}",
            f"Status: {data['system_status']}",
            f"Agents: {len(data['registered_agents'])}",
            f"Tasks: {data['task_count']}",
            f"Existing components found: {data['available_legacy_components']}/{data['total_legacy_components']}",
            f"Live integration: {data['live_integration']}",
            f"Code execution: {data['execution_allowed']}",
            f"File application: {data['file_application_allowed']}",
            f"Automatic memory write: {data['automatic_memory_write']}",
            "=======================================",
        ]
        return "\n".join(lines)
