from pathlib import Path

MEDIA_TYPES = {
    "image": {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"},
    "audio": {".wav", ".mp3", ".m4a", ".ogg", ".flac"},
    "video": {".mp4", ".mov", ".avi", ".mkv", ".webm"},
}

def classify_media(file_path):
    path = Path(file_path)
    suffix = path.suffix.lower()
    for media_type, extensions in MEDIA_TYPES.items():
        if suffix in extensions:
            return {"status": "SUPPORTED_FORMAT", "type": media_type, "extension": suffix}
    return {"status": "UNSUPPORTED_FORMAT", "type": "unknown", "extension": suffix}
