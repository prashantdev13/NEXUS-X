import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parent.parent
MEMORY_FILE = ROOT / "03_UNIFIED_MEMORY" / "memory_store.json"


def load_memories():
    if not MEMORY_FILE.exists():
        return []

    with MEMORY_FILE.open("r", encoding="utf-8-sig") as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise ValueError("Memory database format is invalid.")

    return data


def save_memory(category, content):
    category = category.strip()
    content = content.strip()

    if not category or not content:
        raise ValueError("Category and content cannot be empty.")

    memories = load_memories()

    memory = {
        "id": str(uuid4()),
        "category": category,
        "content": content,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    memories.append(memory)

    with MEMORY_FILE.open("w", encoding="utf-8") as file:
        json.dump(memories, file, indent=4, ensure_ascii=False)

    return memory


def search_memories(query):
    query = query.strip().casefold()

    if not query:
        return []

    return [
        memory for memory in load_memories()
        if query in memory["content"].casefold()
        or query in memory["category"].casefold()
    ]


def main():
    print("========== NEXUS UNIFIED MEMORY V1 ==========")
    print("Memory database:", MEMORY_FILE.name)
    print("Existing memories:", len(load_memories()))
    print("Memory Engine: READY")


if __name__ == "__main__":
    main()
