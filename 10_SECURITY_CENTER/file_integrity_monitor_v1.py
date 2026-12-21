import hashlib
from pathlib import Path

class FileIntegrityMonitor:

    def calculate_hash(self, file_path):
        path = Path(file_path)

        if not path.is_file():
            return {
                "status": "NOT_FOUND",
                "file": str(path)
            }

        digest = hashlib.sha256()

        with path.open("rb") as file:
            for chunk in iter(lambda: file.read(65536), b""):
                digest.update(chunk)

        return {
            "status": "HASH_CREATED",
            "file": str(path),
            "sha256": digest.hexdigest()
        }
