def review_claims(brief, script: dict, research: dict | None = None) -> dict:
    text = str(script).lower()
    violations = []
    for claim in brief.disallowed_claims:
        if claim.lower() in text:
            violations.append({"claim": claim, "reason": "explicit_disallowed_claim"})

    source_traceability = bool(research and research.get("source_count", 0))
    return {
        "status": "rejected" if violations else "pending_review",
        "requires_human_approval": True,
        "violations": violations,
        "checks": [
            {"name": "disallowed_claims", "passed": not violations},
            {"name": "duration_declared", "passed": 6 <= brief.duration_seconds <= 60},
            {"name": "source_traceability", "passed": source_traceability},
        ],
    }
