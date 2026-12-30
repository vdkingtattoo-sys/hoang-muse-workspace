import json
from .llm import llm_json


def build_script(brief, research: dict) -> dict:
    fallback = {
        "concepts": [
            {
                "name": "Problem - Proof - Solution",
                "angle": "Vấn đề quen thuộc, bằng chứng trực quan, giải pháp đơn giản",
                "hook": f"Bạn còn đang mất thời gian với {brief.category.lower()}?",
                "beats": [
                    {"time": "0-3s", "visual": "Cảnh pain point", "vo": f"Bạn còn đang mất thời gian với {brief.category.lower()}?"},
                    {"time": "3-8s", "visual": "Cận cảnh sản phẩm", "vo": brief.usp[0] if brief.usp else brief.name},
                    {"time": "8-12s", "visual": "Demo kết quả", "vo": brief.proof_points[0] if brief.proof_points else "Kết quả dễ nhận thấy"},
                    {"time": "12-15s", "visual": "Product hero + CTA", "vo": f"Khám phá {brief.name} ngay hôm nay."},
                ],
            }
        ],
        "selected_concept": 0,
    }

    prompt = f"""
Generate a concise product advertising plan in Vietnamese.
Brief: {brief.model_dump_json()}
Research: {json.dumps(research, ensure_ascii=False)[:12000]}
Rules:
- Exactly 3 concepts.
- Each beat is suitable for a {brief.duration_seconds}-second vertical ad.
- Do not invent medical or scientific claims.
- Never use these disallowed claims: {brief.disallowed_claims}.
- Include hook, visual, voiceover, caption, and on-screen text.
- Return JSON with keys: concepts and selected_concept.
- selected_concept is an integer from 0 to 2.
"""
    result = llm_json(prompt, fallback)
    concepts = result.get("concepts")
    if (
        not isinstance(concepts, list)
        or len(concepts) != 3
        or not all(isinstance(concept, dict) for concept in concepts)
    ):
        result = fallback
    else:
        selected = result.get("selected_concept")
        if not isinstance(selected, int) or isinstance(selected, bool):
            result["selected_concept"] = 0
    return result


def build_storyboard(brief, script: dict) -> dict:
    concepts = script.get("concepts")
    if not isinstance(concepts, list) or not concepts:
        concepts = [{
            "name": "Concept",
            "beats": [{"visual": brief.name, "vo": brief.name}],
        }]
    selected = script.get("selected_concept", 0)
    if not isinstance(selected, int) or isinstance(selected, bool):
        selected = 0
    concept = concepts[selected % len(concepts)]
    if not isinstance(concept, dict):
        concept = {"name": "Concept", "beats": []}
    beats = concept.get("beats")
    if not isinstance(beats, list) or not beats:
        beats = [{"visual": brief.name, "vo": brief.name}]
    storyboard = {
        "concept": concept.get("name", "Concept"),
        "format": "9:16",
        "duration_seconds": brief.duration_seconds,
        "frames": [],
    }
    duration = max(brief.duration_seconds, len(beats))
    for index, beat in enumerate(beats):
        start = round(index * duration / len(beats), 1)
        end = round((index + 1) * duration / len(beats), 1)
        storyboard["frames"].append({
            "frame": index + 1,
            "start": start,
            "end": end,
            "visual": beat.get("visual", ""),
            "voiceover": beat.get("vo", beat.get("voiceover", "")),
            "onscreen_text": beat.get("onscreen_text", ""),
        })
    return storyboard
