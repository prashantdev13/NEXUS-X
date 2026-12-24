from pathlib import Path


class NexusV68IntegrationLayer:
    """Read-only discovery of existing project components.

    This layer does not import, instantiate, or execute legacy agents.
    Actual adapters require separate compatibility and safety review.
    """

    COMPONENTS = {
        "self_development": (
            "25_SELF_DEVELOPMENT_V6_7/nexus_v6_7_1_code_draft_guard.py"
        ),
        "local_ai_connector": (
            "22_AGENT_PLATFORM_V5/nexus_v6_ollama_connector.py"
        ),
        "unified_ai_hub": (
            "23_UNIFIED_PLATFORM_V6/nexus_x_v6_5_unified_hub.py"
        ),
        "research_engine": (
            "24_REAL_RESEARCH_ENGINE_V6_6/nexus_v6_6_research_engine.py"
        ),
        "knowledge_indexer": (
            "08_KNOWLEDGE_LAB/knowledge_indexer_v1.py"
        ),
        "knowledge_search": (
            "08_KNOWLEDGE_LAB/knowledge_search_v1.py"
        ),
        "v3_agent_registry": (
            "21_AGENT_PLATFORM_V3/agent_registry_v3.py"
        ),
        "v3_testing_engine": (
            "21_AGENT_PLATFORM_V3/testing_engine_v3.py"
        ),
    }

    def __init__(self, project_root):
        self.root = Path(project_root).resolve()

    def inspect_components(self):
        results = {}
        for name, relative in self.COMPONENTS.items():
            target = (self.root / relative).resolve()
            try:
                target.relative_to(self.root)
                exists = target.is_file()
            except ValueError:
                exists = False

            results[name] = {
                "status": "AVAILABLE_NOT_CONNECTED" if exists else "NOT_FOUND",
                "path": relative,
                "connected": False,
                "executed": False,
            }
        return results

    def health(self):
        components = self.inspect_components()
        available = sum(
            1 for item in components.values()
            if item["status"] == "AVAILABLE_NOT_CONNECTED"
        )
        return {
            "status": "DISCOVERY_COMPLETE",
            "available_components": available,
            "total_components": len(components),
            "live_integration": False,
            "components": components,
        }
