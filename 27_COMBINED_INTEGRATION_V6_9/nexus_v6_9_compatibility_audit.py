from pathlib import Path


class NexusV69CompatibilityAudit:
    COMPONENTS = {
        "central_orchestrator": (
            "26_CENTRAL_ORCHESTRATION_V6_8/nexus_v6_8_central_orchestrator.py",
            ["task_planning", "task_tracking"],
        ),
        "ai_hub": (
            "23_UNIFIED_PLATFORM_V6/nexus_x_v6_5_unified_hub.py",
            ["ai"],
        ),
        "self_development": (
            "25_SELF_DEVELOPMENT_V6_7/nexus_v6_7_1_code_draft_guard.py",
            ["coding"],
        ),
        "research": (
            "24_REAL_RESEARCH_ENGINE_V6_6/nexus_v6_6_research_engine.py",
            ["research"],
        ),
        "knowledge_indexer": (
            "08_KNOWLEDGE_LAB/knowledge_indexer_v1.py",
            ["knowledge_index"],
        ),
        "knowledge_search": (
            "08_KNOWLEDGE_LAB/knowledge_search_v1.py",
            ["knowledge_search"],
        ),
        "testing_engine": (
            "21_AGENT_PLATFORM_V3/testing_engine_v3.py",
            ["testing"],
        ),
        "v3_agent_registry": (
            "21_AGENT_PLATFORM_V3/agent_registry_v3.py",
            ["agent_registry"],
        ),
    }

    def __init__(self, project_root):
        self.root = Path(project_root).resolve()

    def run(self):
        results = {}
        for name, (relative, capabilities) in self.COMPONENTS.items():
            target = (self.root / relative).resolve()
            try:
                target.relative_to(self.root)
                exists = target.is_file()
            except ValueError:
                exists = False

            results[name] = {
                "status": "FOUND_NOT_CONNECTED" if exists else "NOT_FOUND",
                "path": relative,
                "capabilities": list(capabilities),
                "import_tested": False,
                "executed": False,
            }

        found = sum(
            1 for item in results.values()
            if item["status"] == "FOUND_NOT_CONNECTED"
        )
        return {
            "status": "AUDIT_COMPLETE",
            "found": found,
            "total": len(results),
            "components": results,
            "read_only": True,
        }
