from pathlib import Path
from multimodal_input_manager_v1 import classify_media

def read_media_metadata(file_path):
    path = Path(file_path)
    if not path.is_file():
        return {"status": "NOT_FOUND"}
    try:
        media = classify_media(path)
        stat = path.stat()
        return {
            "status": media["status"],
            "type": media["type"],
            "name": path.name,
            "extension": path.suffix.lower(),
            "size_bytes": stat.st_size
        }
    except OSError as error:
        return {"status": "ERROR", "reason": str(error)}
