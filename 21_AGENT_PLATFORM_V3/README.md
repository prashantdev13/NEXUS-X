# NEXUS X Complete Agent Platform V3

Local development package.

## Start

From the project root:

    py -3.12 21_AGENT_PLATFORM_V3/server_v3.py

Open:

    http://127.0.0.1:8766

## Tests

    py -3.12 -m unittest discover -s 21_AGENT_PLATFORM_V3/tests -v

## Current limitations

- Research agent is an interface foundation, not a live web researcher.
- Local AI requires an independently available Ollama service and model.
- Cloud AI is not connected.
- Memory is currently in-memory and is not persistent.
- Approval records do not apply or execute code.
- No arbitrary command execution is provided.
- Server is localhost-only and is not approved for public deployment.
- Security review is a basic indicator scan, not a complete security audit.

Execution is disabled.
