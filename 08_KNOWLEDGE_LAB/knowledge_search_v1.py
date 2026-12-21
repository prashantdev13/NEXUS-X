def search_index(index, query, limit=10):
    if not isinstance(query, str) or not query.strip():
        return {"status": "INVALID_QUERY", "results": []}
    if not isinstance(index, dict) or not isinstance(index.get("records"), list):
        return {"status": "INVALID_INDEX", "results": []}

    term = query.casefold()
    results = []
    for record in index["records"]:
        content = record.get("content", "")
        if term in content.casefold() or term in record.get("name", "").casefold():
            results.append({
                "path": record.get("path"),
                "name": record.get("name"),
                "match": "FOUND"
            })
            if len(results) >= max(1, min(limit, 50)):
                break
    return {"status": "OK", "count": len(results), "results": results}
