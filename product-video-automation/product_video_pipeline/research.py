from .ingest import fetch_text


def analyze_sources(brief) -> dict:
    sources = []
    if brief.product_url:
        sources.append(fetch_text(str(brief.product_url)))
    for url in brief.competitor_urls:
        sources.append(fetch_text(str(url)))

    corpus = "\n".join(
        f"{s.get('title', '')}\n{s.get('text', '')}"
        for s in sources
        if s.get("text")
    )
    words = corpus.lower().split()
    return {
        "sources": sources,
        "source_count": sum(1 for source in sources if source.get("text") or source.get("title")),
        "usp": brief.usp,
        "proof_points": brief.proof_points,
        "audience": brief.audience,
        "category": brief.category,
        "market_signals": list(dict.fromkeys(word for word in words if len(word) >= 8))[:30],
    }
