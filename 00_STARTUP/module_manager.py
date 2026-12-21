import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "17_CONFIG" / "module_registry.json"


def main():
    print("\n========== NEXUS X MODULE MANAGER ==========\n")

    try:
        with REGISTRY.open("r", encoding="utf-8-sig") as file:
            data = json.load(file)

        modules = data["modules"]

        for module in modules:
            folder = ROOT / module["folder"]
            exists = folder.is_dir()
            status = module["status"]

            print(
                f'{module["id"]:<22} '
                f'{status:<10} '
                f'Folder: {"OK" if exists else "MISSING"}'
            )

        print("\n--------------------------------------------")
        print(f"Total modules: {len(modules)}")
        print("Registry version:", data["registry_version"])
        print("\nMODULE MANAGER: ONLINE")

    except (OSError, json.JSONDecodeError, KeyError) as error:
        print("[ERROR]", error)


if __name__ == "__main__":
    main()
