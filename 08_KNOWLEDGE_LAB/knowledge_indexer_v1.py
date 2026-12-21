from pathlib import Path

ALLOWED_EXTENSIONS = {".md", ".txt"}
SKIP_DIRECTORIES = {".git", "18_BACKUPS", "16_LOGS", "__pycache__"}

def build_index(project_root, max_files=500, max_file_bytes=262144):
    root = Path(project_root).resolve()
    records = []
    skipped = 0

    for path in root.rglob("*"):
        if not path.is_file():
            continue
        try:
            relative = path.relative_to(root)
            if any(part in SKIP_DIRECTORIES for part in relative.parts):
                continue
            if path.suffix.lower() not in ALLOWED_EXTENSIONS:
                continue
            if len(records) >= max_files:
                break
            if path.stat().st_size > max_file_bytes:
                skipped += 1
                continue
            content = path.read_text(encoding="utf-8-sig", errors="replace")
            records.append({
                "path": relative.as_posix(),
                "name": path.name,
                "content": content
            })
        except (OSError, ValueError):
            skipped += 1

    return {"status": "OK", "count": len(records), "skipped": skipped, "records": records}
