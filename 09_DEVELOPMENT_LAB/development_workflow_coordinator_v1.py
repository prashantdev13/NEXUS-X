class DevelopmentWorkflowCoordinator:

    def __init__(self, planner, draft_generator, reviewer, approval_gate):

        self.planner = planner
        self.draft_generator = draft_generator
        self.reviewer = reviewer
        self.approval_gate = approval_gate

    def prepare_workflow(self, title, description, filename, code):

        plan = self.planner.create_plan(title, description)

        if plan.get("status") != "DRAFT":
            return {"status": "PLAN_FAILED", "details": plan}

        draft = self.draft_generator.create_draft(filename, code)

        if draft.get("status") != "DRAFT_READY":
            return {"status": "DRAFT_FAILED", "details": draft}

        review = self.reviewer.review_draft(draft)

        if review.get("status") != "REVIEW_COMPLETE":
            return {"status": "REVIEW_FAILED", "details": review}

        return {
            "status": "WORKFLOW_PREPARED",
            "plan": plan,
            "draft": draft,
            "review": review,
            "approval_requested": False,
            "execution_allowed": False
        }

    def request_human_approval(self, draft):

        return self.approval_gate.request_approval(draft)
