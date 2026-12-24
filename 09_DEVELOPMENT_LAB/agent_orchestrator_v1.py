import sys
from pathlib import Path
from copy import deepcopy

ROOT = Path(__file__).resolve().parents[1]

MODULE_PATHS = [
    ROOT / "07_AUTONOMY",
    ROOT / "09_DEVELOPMENT_LAB",
    ROOT / "10_SECURITY_CENTER",
    ROOT / "14_MODEL_CENTER"
]

for module_path in MODULE_PATHS:
    path_string = str(module_path)
    if path_string not in sys.path:
        sys.path.insert(0, path_string)

from autonomy_controller_v2 import AutonomyController
from autonomous_development_scheduler_v1 import AutonomousDevelopmentScheduler
from autonomous_task_lifecycle_v2 import AutonomousTaskLifecycle
from autonomy_safety_policy_v2 import AutonomySafetyPolicy
from autonomy_task_journal_v1 import AutonomyTaskJournal

from development_task_planner_v1 import DevelopmentTaskPlanner
from code_draft_generator_v1 import CodeDraftGenerator
from self_review_engine_v1 import SelfReviewEngine
from development_approval_gate_v2 import DevelopmentApprovalGate

from ollama_connector_v1 import OllamaConnector
from ollama_model_manager_v1 import OllamaModelManager


class NexusAgentOrchestratorV1:

    VERSION = "1.0.0"
    EXECUTION_ALLOWED = False

    AGENTS = {
        "PLANNER": "RULE_BASED",
        "RESEARCH": "NOT_CONNECTED",
        "DEVELOPER": "OLLAMA_REQUIRED",
        "REVIEWER": "LOCAL_REVIEW_ENGINE",
        "APPROVAL": "HUMAN_CONTROLLED",
        "MEMORY": "RUNTIME_MEMORY_REQUIRED"
    }

    def __init__(self):

        self.scheduler = AutonomousDevelopmentScheduler()
        self.lifecycle = AutonomousTaskLifecycle(self.scheduler)
        self.safety_policy = AutonomySafetyPolicy()
        self.journal = AutonomyTaskJournal()

        self.controller = AutonomyController(
            self.scheduler,
            self.lifecycle,
            self.journal,
            self.safety_policy
        )

        self.planner = DevelopmentTaskPlanner()
        self.draft_generator = CodeDraftGenerator()
        self.reviewer = SelfReviewEngine()
        self.approval_gate = DevelopmentApprovalGate()

        self.ollama = OllamaConnector()
        self.model_manager = OllamaModelManager(self.ollama)

        self.plans = {}
        self.initialized = True

    def health(self):

        return {
            "status": "ONLINE" if self.initialized else "OFFLINE",
            "version": self.VERSION,
            "agents": deepcopy(self.AGENTS),
            "execution_allowed": False,
            "project_scope": "PROJECT_ONLY"
        }

    def submit_task(
        self,
        title,
        description,
        task_type="PLAN",
        priority="NORMAL"
    ):

        result = self.controller.add_development_task(
            title,
            description,
            task_type,
            priority
        )

        if result.get("status") != "TASK_ADDED":
            return result

        task_id = result["task"]["task_id"]

        plan = self.planner.create_plan(
            title,
            description
        )

        self.plans[task_id] = plan

        return {
            "status": "TASK_ADDED",
            "task": result["task"],
            "plan": plan,
            "approval_required": True,
            "execution_allowed": False
        }

    def list_tasks(self):

        return {
            "status": "OK",
            "tasks": deepcopy(self.scheduler.task_queue),
            "queue": self.scheduler.get_queue_status(),
            "execution_allowed": False
        }

    def get_plan(self, task_id):

        if type(task_id) is not int:
            return {"status": "INVALID_TASK_ID"}

        plan = self.plans.get(task_id)

        if plan is None:
            return {"status": "PLAN_NOT_FOUND"}

        return {
            "status": "OK",
            "plan": deepcopy(plan),
            "execution_allowed": False
        }

    def check_local_ai(self):

        health = self.ollama.health_check()

        if health.get("status") != "ONLINE":
            return {
                "status": "OFFLINE",
                "models": [],
                "generation_available": False
            }

        models = self.model_manager.list_models()

        return {
            "status": "ONLINE",
            "models": models.get("models", []),
            "generation_available": bool(
                models.get("models")
            )
        }

    def request_code_suggestion(self, model, task):

        availability = self.check_local_ai()

        if availability.get("status") != "ONLINE":
            return {
                "status": "AI_ENGINE_OFFLINE",
                "execution_allowed": False
            }

        if not self.model_manager.is_model_available(model):
            return {
                "status": "MODEL_NOT_AVAILABLE",
                "execution_allowed": False
            }

        return self.ollama.generate(model, task)

    def prepare_code_review(self, filename, code):

        draft = self.draft_generator.create_draft(
            filename,
            code
        )

        if draft.get("status") != "DRAFT_READY":
            return {
                "status": "DRAFT_REJECTED",
                "details": draft
            }

        review = self.reviewer.review_draft(draft)

        return {
            "status": "REVIEW_COMPLETE",
            "draft": draft,
            "review": review,
            "approval_required": True,
            "execution_allowed": False
        }

    def request_human_approval(self, draft):

        result = self.approval_gate.request_approval(draft)

        return {
            **result,
            "execution_allowed": False
        }

    def resolve_human_approval(self, filename, code, approved):

        result = self.approval_gate.resolve_approval(
            filename,
            code,
            approved
        )

        return {
            **result,
            "execution_allowed": False,
            "message": "Approval recorded. No code was executed."
        }

    def run_self_test(self):

        tests = []

        def check(name, condition):
            tests.append({
                "test": name,
                "status": "PASS" if condition else "FAIL"
            })

        check(
            "orchestrator_initialized",
            self.initialized is True
        )

        check(
            "planner_connected",
            self.planner is not None
        )

        check(
            "scheduler_connected",
            self.scheduler is not None
        )

        check(
            "safety_policy_connected",
            self.safety_policy is not None
        )

        check(
            "reviewer_connected",
            self.reviewer is not None
        )

        check(
            "approval_gate_connected",
            self.approval_gate is not None
        )

        check(
            "ollama_connector_connected",
            self.ollama is not None
        )

        check(
            "execution_disabled",
            self.EXECUTION_ALLOWED is False
        )

        passed = sum(
            item["status"] == "PASS"
            for item in tests
        )

        return {
            "status": "PASS" if passed == len(tests) else "FAIL",
            "version": self.VERSION,
            "total": len(tests),
            "passed": passed,
            "failed": len(tests) - passed,
            "tests": tests,
            "execution_allowed": False
        }
