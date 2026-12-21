import json
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent.parent

MEMORY_MODULE_PATH = ROOT / "03_UNIFIED_MEMORY" / "memory_engine_v2.py"
INTEGRATION_STORE = ROOT / "03_UNIFIED_MEMORY" / "memory_integration_store_v1.jsonl"


def load_existing_module():
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "nexus_memory_v2",
        MEMORY_MODULE_PATH
    )

    if spec is None or spec.loader is None:
        raise ImportError("Memory Engine V2 could not be loaded.")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


memory_engine = load_existing_module()


def load_integration_memories():
    if not INTEGRATION_STORE.exists():
        return []

    memories = []

    with INTEGRATION_STORE.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                memories.append(json.loads(line))

    return memories


def search_memory(query):
    query = query.strip().casefold()

    if not query:
        return []

    old_memories = memory_engine.search_memories(query)
    new_memories = [
        memory for memory in load_integration_memories()
        if query in memory["content"].casefold()
    ]

    return old_memories + new_memories


def save_memory_with_approval(category, content):
    category = category.strip()
    content = content.strip()

    if not category or not content:
        print("NEXUS: Category aur content required hain.")
        return

    all_memories = (
        memory_engine.load_memories()
        + load_integration_memories()
    )

    for memory in all_memories:
        if (
            memory["category"].casefold() == category.casefold()
            and memory["content"].casefold() == content.casefold()
        ):
            print("NEXUS: Ye memory pehle se saved hai.")
            return

    print("\nNEXUS MEMORY APPROVAL")
    print("Category:", category)
    print("Memory:", content)

    approval = input("Save this memory? (yes/no): ").strip().casefold()

    if approval not in ("yes", "y"):
        print("NEXUS: Memory save nahi ki gayi.")
        return

    memory = {
        "category": category,
        "content": content,
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    with INTEGRATION_STORE.open("a", encoding="utf-8") as file:
        file.write(json.dumps(memory, ensure_ascii=False) + "\n")
        file.flush()

    print("NEXUS: Memory successfully saved.")


def main():
    print("=" * 50)
    print("     NEXUS X INTELLIGENT MEMORY V1")
    print("=" * 50)

    print("Existing Memory Engine: CONNECTED")
    print("Separate Memory Store: READY")
    print("Approval Protection: ENABLED")
    print("Duplicate Protection: ENABLED")
    print("Existing Database: READ ONLY")

    while True:
        print("\nCommands:")
        print("save")
        print("search <query>")
        print("exit")

        command = input("\nYou: ").strip()

        if command.casefold() == "exit":
            print("NEXUS: Memory session ended.")
            break

        elif command.casefold() == "save":
            category = input("Category: ")
            content = input("Memory: ")
            save_memory_with_approval(category, content)

        elif command.casefold().startswith("search "):
            query = command[7:].strip()
            results = search_memory(query)

            if results:
                print(f"\nNEXUS: {len(results)} memories found.")
                for memory in results:
                    print("-", memory["category"] + ":", memory["content"])
            else:
                print("NEXUS: No matching memories found.")

        else:
            print("NEXUS: Invalid command.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, ImportError) as error:
        print("NEXUS MEMORY ERROR:", error)
