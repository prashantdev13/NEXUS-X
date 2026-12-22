from pathlib import Path, PureWindowsPath


class SafeProjectWriter:

    VERSION = "1.0.0"
    MAX_FILE_SIZE = 1_000_000

    def __init__(self):
        self.project_root = Path(__file__).resolve().parents[1]

    def write_new_file(self, relative_path, content):

        if not isinstance(relative_path, str) or not relative_path.strip():
            return {"status": "REJECTED", "reason": "INVALID_PATH"}

        if not isinstance(content, str):
            return {"status": "REJECTED", "reason": "INVALID_CONTENT"}

        if len(content.encode("utf-8")) > self.MAX_FILE_SIZE:
            return {"status": "REJECTED", "reason": "FILE_TOO_LARGE"}

        windows_path = PureWindowsPath(relative_path)
        requested = Path(relative_path)

        if (
            requested.is_absolute()
            or windows_path.is_absolute()
            or windows_path.drive
            or ".." in requested.parts
            or not requested.parts
            or ":" in relative_path
        ):
            return {
                "status": "BLOCKED",
                "reason": "UNSAFE_PATH"
            }

        try:
            root = self.project_root.resolve(strict=True)

            parent = root.joinpath(
                *requested.parts[:-1]
            ).resolve(strict=True)

            if not parent.is_relative_to(root):
                return {
                    "status": "BLOCKED",
                    "reason": "OUTSIDE_PROJECT_SCOPE"
                }

            if not parent.is_dir():
                return {
                    "status": "REJECTED",
                    "reason": "INVALID_PARENT_DIRECTORY"
                }

            target = parent / requested.name

            if not target.resolve().is_relative_to(root):
                return {
                    "status": "BLOCKED",
                    "reason": "OUTSIDE_PROJECT_SCOPE"
                }

            with target.open(
                "x",
                encoding="utf-8",
                newline=""
            ) as file:
                file.write(content)

            return {
                "status": "CREATED",
                "file": str(target.relative_to(root)),
                "overwritten": False
            }

        except FileExistsError:
            return {
                "status": "BLOCKED",
                "reason": "FILE_ALREADY_EXISTS"
            }

        except FileNotFoundError:
            return {
                "status": "REJECTED",
                "reason": "PARENT_DIRECTORY_NOT_FOUND"
            }

        except (OSError, ValueError, RuntimeError):
            return {
                "status": "REJECTED",
                "reason": "SAFE_WRITE_FAILED"
            }
