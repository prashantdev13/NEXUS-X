class ResearchAgentV4:
    VERSION = "4.0.0"

    def health(self):
        return {
            "status": "NOT_CONNECTED",
            "capability": "RESEARCH_PROVIDER_INTERFACE",
            "live_research": False,
            "network_access": False
        }

    def prepare(self, query):
        if not isinstance(query, str) or not query.strip():
            return {"status": "INVALID_QUERY"}

        if len(query) > 2000:
            return {"status": "QUERY_TOO_LARGE"}

        return {
            "status": "REQUEST_PREPARED",
            "query": query.strip(),
            "research_performed": False,
            "provider_connected": False
        }
