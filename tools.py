from duckduckgo_search import DDGS

def search_web(query: str) -> str:
    try:
        results = DDGS().text(query, max_results=3)
        if not results:
            return "No live search results found."
        return "\n".join([f"- {r.get('title', '')}: {r.get('body', '')}" for r in results])
    except Exception as e:
        return f"Search unavailable ({e}). Rely on internal knowledge."
