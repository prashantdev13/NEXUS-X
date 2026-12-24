from pathlib import Path


class NexusV6DualApprovalBridgeV2:
    """Dual approval using the project root shared with Security Center V5.

    This bridge records approvals only. It does not apply drafts or execute code.
    """

    EXECUTION_ALLOWED = False

    def __init__(self, engine, security_coordinator):
        if engine is None or security_coordinator is None:
            raise ValueError("Engine and security coordinator are required")

        self.engine = engine
        self.security_coordinator = security_coordinator
        self.approval_map = {}

        self.project_root = Path(
            security_coordinator.project_root
        ).resolve()

    def request_dual_approval(self, engine_approval_id):
        if not isinstance(engine_approval_id, str) or not engine_approval_id.strip():
            return {"status": "REJECTED", "reason": "INVALID_ENGINE_APPROVAL_ID"}

        if engine_approval_id in self.approval_map:
            return {"status": "REJECTED", "reason": "DUPLICATE_REQUEST"}

        engine_record = self.engine.approvals.get(engine_approval_id)

        if not engine_record or engine_record.get("status") != "PENDING":
            return {"status": "REJECTED", "reason": "ENGINE_APPROVAL_NOT_PENDING"}

        draft = self.engine.drafts.get(engine_record.get("draft_id"))

        if not draft:
            return {"status": "REJECTED", "reason": "DRAFT_NOT_FOUND"}

        target = draft.get("path")
        task_id = draft.get("task_id")

        if not isinstance(target, str) or not target:
            return {"status": "REJECTED", "reason": "INVALID_DRAFT_PATH"}

        if not isinstance(task_id, str) or not task_id:
            return {"status": "REJECTED", "reason": "INVALID_TASK_ID"}

        try:
            target_path = Path(target).resolve()
            relative_target = target_path.relative_to(
                self.project_root
            ).as_posix()
        except (ValueError, OSError, TypeError):
            return {
                "status": "REJECTED",
                "reason": "DRAFT_PATH_OUTSIDE_PROJECT",
            }

        # Unique task key avoids V4 duplicate-request collisions.
        security_task_id = (
            f"{task_id}:v6:{engine_approval_id}"
        )

        try:
            security_request = self.security_coordinator.request_file_change(
                task_id=security_task_id,
                target_path=relative_target,
            )
        except Exception as exc:
            return {
                "status": "REJECTED",
                "reason": "SECURITY_REQUEST_ERROR",
                "error_type": type(exc).__name__,
            }

        security_result = security_request.get("security_result", {})
        security_approval_id = security_result.get("approval_id")

        if (
            security_result.get("status") != "APPROVAL_PENDING"
            or not security_approval_id
        ):
            return {
                "status": "REJECTED",
                "reason": "SECURITY_APPROVAL_NOT_PENDING",
                "security_result": security_result,
            }

        self.approval_map[engine_approval_id] = {
            "security_approval_id": security_approval_id,
            "status": "PENDING",
            "target": relative_target,
        }

        return {
            "status": "DUAL_APPROVAL_PENDING",
            "engine_approval_id": engine_approval_id,
            "security_approval_id": security_approval_id,
            "security_target": relative_target,
            "execution_allowed": False,
            "file_modified": False,
        }

    def approve_dual(self, engine_approval_id, approved):
        if not isinstance(engine_approval_id, str) or not engine_approval_id:
            return {"status": "REJECTED", "reason": "INVALID_ENGINE_APPROVAL_ID"}

        if not isinstance(approved, bool):
            return {"status": "REJECTED", "reason": "INVALID_DECISION"}

        mapping = self.approval_map.get(engine_approval_id)

        if not mapping or mapping.get("status") != "PENDING":
            return {"status": "REJECTED", "reason": "DUAL_APPROVAL_NOT_PENDING"}

        engine_record = self.engine.approvals.get(engine_approval_id)

        if not engine_record or engine_record.get("status") != "PENDING":
            return {"status": "REJECTED", "reason": "ENGINE_APPROVAL_NOT_PENDING"}

        try:
            security_decision = self.security_coordinator.resolve_file_change(
                approval_id=mapping["security_approval_id"],
                approved=approved,
            )
        except Exception as exc:
            return {
                "status": "REJECTED",
                "reason": "SECURITY_RESOLUTION_ERROR",
                "error_type": type(exc).__name__,
                "execution_allowed": False,
            }

        security_result = security_decision.get("security_result", {})

        if not approved:
            mapping["status"] = "REJECTED"
            return {
                "status": "DUAL_APPROVAL_REJECTED",
                "security_result": security_result,
                "execution_allowed": False,
                "file_modified": False,
            }

        if security_result.get("status") != "APPROVED_RECORDED":
            mapping["status"] = "SECURITY_REJECTED"
            return {
                "status": "REJECTED",
                "reason": "SECURITY_APPROVAL_FAILED",
                "security_result": security_result,
                "execution_allowed": False,
                "file_modified": False,
            }

        try:
            engine_result = self.engine.approve(engine_approval_id)
        except Exception as exc:
            mapping["status"] = "ENGINE_APPROVAL_FAILED"
            return {
                "status": "REJECTED",
                "reason": "ENGINE_APPROVAL_FAILED",
                "error_type": type(exc).__name__,
                "execution_allowed": False,
                "file_modified": False,
            }

        if not isinstance(engine_result, dict) or engine_result.get("status") != "APPROVED":
            mapping["status"] = "ENGINE_APPROVAL_FAILED"
            return {
                "status": "REJECTED",
                "reason": "ENGINE_APPROVAL_NOT_CONFIRMED",
                "execution_allowed": False,
                "file_modified": False,
            }

        mapping["status"] = "APPROVED"

        return {
            "status": "DUAL_APPROVED",
            "engine_result": engine_result,
            "security_result": security_result,
            "execution_allowed": False,
            "file_modified": False,
        }

    def health(self):
        return {
            "component": "NexusV6DualApprovalBridgeV2",
            "status": "READY",
            "project_root": str(self.project_root),
            "execution_allowed": False,
            "file_writes_enabled": False,
        }
