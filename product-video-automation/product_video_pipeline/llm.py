import json
import os
from urllib.request import Request, urlopen


def llm_json(prompt: str, fallback: dict) -> dict:
    api_url = os.getenv("LLM_API_URL")
    api_key = os.getenv("LLM_API_KEY")
    if not api_url or not api_key:
        return fallback

    payload = {
        "model": os.getenv("LLM_MODEL", "gpt-4o-mini"),
        "messages": [
            {"role": "system", "content": "You are a Vietnamese advertising strategist. Return only valid JSON."},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.6,
        "response_format": {"type": "json_object"},
    }
    request = Request(
        api_url,
        data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=90) as response:
            result = json.loads(response.read().decode())
        content = result["choices"][0]["message"]["content"]
        return json.loads(content)
    except Exception as exc:
        fallback["_llm_error"] = str(exc)
        return fallback
