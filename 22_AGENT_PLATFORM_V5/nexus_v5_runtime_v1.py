from pathlib import Path

from nexus_v5_engine import NexusV5Engine
from nexus_v5_ai_connector import NexusOllamaConnectorV5
from nexus_v5_developer_v2 import NexusV5DeveloperV2
from nexus_v5_workflow_coordinator_v1 import (
    NexusV5WorkflowCoordinatorV1
)
from nexus_v5_project_memory_v1 import NexusV5ProjectMemoryV1
from nexus_v5_workflow_coordinator_v2 import (
    NexusV5WorkflowCoordinatorV2
)


class NexusV5RuntimeV1:

    VERSION = "5.5.0"
    EXECUTION_ALLOWED = False

    def __init__(self, project_root=None, connector=None):

        self.project_root = (
            Path(project_root).resolve()
            if project_root is not None
            else Path(__file__).resolve().parent
        )

        self.engine = NexusV5Engine(
            project_root=self.project_root
        )

        self.connector = (
            connector
            if connector is not None
            else NexusOllamaConnectorV5()
        )

        self.developer = NexusV5DeveloperV2(
            self.engine,
            self.connector
        )

        self.coordinator = NexusV5WorkflowCoordinatorV1(
            self.engine,
            self.developer
        )

        self.memory = NexusV5ProjectMemoryV1(
            self.project_root
        )

        self.workflow = NexusV5WorkflowCoordinatorV2(
            self.coordinator,
            self.memory
        )

    def run_task(self, description, model, relative_path):

        return self.workflow.run(
            description=description,
            model=model,
            relative_path=relative_path
        )

    def history(self, limit=50):
        return self.workflow.history(limit=limit)

    def health(self, check_ai=False):

        ai_status = {"status": "NOT_CHECKED"}

        if check_ai:
            ai_status = self.connector.check_status()

        return {
            "status": "ONLINE",
            "version": self.VERSION,
            "engine": self.engine.health(),
            "workflow": self.workflow.health(),
            "ai": ai_status,
            "execution_allowed": False
        }
