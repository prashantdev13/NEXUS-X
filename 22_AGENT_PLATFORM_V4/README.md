# NEXUS X Agent Platform V4

Local development platform.

## Start
    py -3.12 22_AGENT_PLATFORM_V4/server_v4.py

Open:
    http://127.0.0.1:8767

## Tests
    py -3.12 -m unittest discover -s 22_AGENT_PLATFORM_V4/tests -v

## Current capabilities
- Project-local persistent JSON memory.
- Optional Ollama connector using localhost only.
- Agent workflow preparation.
- Basic Python syntax and risk-indicator review.
- Research request interface.
- Localhost API and dashboard.

## Limitations
- Live web research is not connected.
- Ollama requires an independently running local service and model.
- Agent workflow prepares stages; it does not execute them.
- Security checks are basic indicators, not a full security audit.
- No public deployment is enabled.
- Code execution is disabled.
- Memory data is stored only inside this package's data folder.
