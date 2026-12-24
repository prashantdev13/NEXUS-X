import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from nexus_v5_ai_connector import NexusOllamaConnectorV5


class ConnectorTests(unittest.TestCase):

    def setUp(self):
        self.connector = NexusOllamaConnectorV5()

    def test_version(self):
        self.assertEqual(self.connector.VERSION, "5.0.0")

    def test_offline_status(self):
        with patch.object(
            self.connector,
            "_request",
            side_effect=OSError("offline")
        ):
            result = self.connector.check_status()

        self.assertEqual(result["status"], "OFFLINE")

    def test_empty_task_rejected(self):
        with self.assertRaises(ValueError):
            self.connector.generate_code("model", "")

    def test_model_not_found(self):
        with patch.object(
            self.connector,
            "_request",
            return_value={"models": [{"name": "model-a"}]}
        ):
            result = self.connector.generate_code(
                "model-b", "Create a calculator"
            )

        self.assertEqual(result["status"], "MODEL_NOT_FOUND")

    def test_code_generation(self):
        with patch.object(
            self.connector,
            "_request",
            side_effect=[
                {"models": [{"name": "model-a"}]},
                {"response": "print('Hello NEXUS')"}
            ]
        ):
            result = self.connector.generate_code(
                "model-a", "Create hello world code"
            )

        self.assertEqual(result["status"], "DRAFT_GENERATED")
        self.assertIn("Hello NEXUS", result["code"])
        self.assertFalse(result["execution_performed"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
