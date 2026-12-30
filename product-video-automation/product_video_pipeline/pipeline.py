import json
import os
import re
import unicodedata
from pathlib import Path

from .models import Brief
from .research import analyze_sources
from .scriptwriter import build_script, build_storyboard
from .review import review_claims
from .renderer import render_preview, write_srt


def slug(value: str) -> str:
    value = unicodedata.normalize("NFKD", value)
    value = value.encode("ascii", "ignore").decode("ascii").lower()
    value = re.sub(r"[^a-z0-9]+", "-", value).strip("-")
    return value or "project"


def project_dir(brief: Brief) -> Path:
    root = Path(os.getenv("PROJECT_OUTPUT_DIR", "output"))
    name = f"{slug(brief.name)}"
    target = root / name
    target.mkdir(parents=True, exist_ok=True)
    return target


def write_json(path: Path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


def project_directory(project_id: str) -> Path:
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", project_id):
        raise FileNotFoundError(project_id)
    root = Path(os.getenv("PROJECT_OUTPUT_DIR", "output")).resolve()
    directory = (root / project_id).resolve()
    if directory.parent != root:
        raise FileNotFoundError(project_id)
    return directory


def run_pipeline(brief: Brief) -> dict:
    directory = project_dir(brief)
    research = analyze_sources(brief)
    script = build_script(brief, research)
    storyboard = build_storyboard(brief, script)
    review = review_claims(brief, script, research)

    manifest = {
        "project": brief.name,
        "status": review["status"],
        "brief": brief.model_dump(mode="json"),
        "research": research,
        "script": script,
        "storyboard": storyboard,
        "review": review,
        "output": {},
    }
    write_json(directory / "brief.json", brief.model_dump(mode="json"))
    write_json(directory / "research.json", research)
    write_json(directory / "script.json", script)
    write_json(directory / "storyboard.json", storyboard)
    write_json(directory / "manifest.json", manifest)
    write_srt(directory, storyboard)
    return {"project_id": slug(brief.name), "directory": str(directory), "manifest": manifest}


def approve_project(project_id: str) -> dict:
    directory = project_directory(project_id)
    manifest_path = directory / "manifest.json"
    if not manifest_path.exists():
        raise FileNotFoundError(project_id)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest["review"]["violations"]:
        manifest["status"] = "rejected"
        manifest["review"]["status"] = "rejected"
        manifest["review"]["approved"] = False
        write_json(manifest_path, manifest)
        return manifest
    manifest["status"] = "approved"
    manifest["review"]["status"] = "approved"
    manifest["review"]["approved"] = True
    write_json(manifest_path, manifest)
    return manifest


def render_project(project_id: str) -> dict:
    directory = project_directory(project_id)
    manifest_path = directory / "manifest.json"
    if not manifest_path.exists():
        raise FileNotFoundError(project_id)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest["status"] != "approved":
        raise PermissionError("Human approval is required before rendering")
    storyboard = json.loads((directory / "storyboard.json").read_text(encoding="utf-8"))
    result = render_preview(directory, storyboard)
    manifest["output"]["preview"] = result
    manifest["status"] = "rendered" if result["rendered"] else "approved"
    write_json(manifest_path, manifest)
    return {"project_id": project_id, "render": result, "manifest": manifest}
