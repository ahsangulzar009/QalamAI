from tavily import TavilyClient
from src.agent.schema import EvidenceItem
from src.config.config import get_settings

client = TavilyClient(api_key=get_settings().tavily_api_key.get_secret_value())


def tavily_search(query: str, max_results: int = 4) -> list[EvidenceItem]:
    response = client.search(query=query, max_results=max_results)

    return [
        EvidenceItem(
            title=r.get("title") or r["url"],
            url=r["url"],
            published_at=r.get("published_date"),
            snippet=(r.get("content") or "")[:400],
            source=r["url"],
        )
        for r in response["results"]
    ]