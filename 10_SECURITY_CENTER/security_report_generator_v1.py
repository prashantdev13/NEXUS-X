import json
from datetime import datetime, timezone

class SecurityReportGenerator:

    def generate(self, results):
        if not isinstance(results, dict):
            return {
                "status": "INVALID_RESULTS"
            }

        return {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "project": "NEXUS X",
            "component_results": results,
            "report_status": "GENERATED"
        }

    def save_report(self, report, output_path):
        if not isinstance(report, dict):
            return {
                "status": "INVALID_REPORT"
            }

        with open(output_path, "w", encoding="utf-8") as file:
            json.dump(report, file, indent=4)

        return {
            "status": "SAVED",
            "file": str(output_path)
        }
