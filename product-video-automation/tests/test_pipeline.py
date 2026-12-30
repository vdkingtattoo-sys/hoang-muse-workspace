import json
import os

from product_video_pipeline.models import Brief
from product_video_pipeline.pipeline import approve_project, render_project, run_pipeline


def test_pipeline_generates_artifacts(tmp_path):
    os.environ["PROJECT_OUTPUT_DIR"] = str(tmp_path)
    brief = Brief(
        name="Test Product",
        audience="Khách hàng bận rộn",
        usp=["Nhanh", "Dễ dùng"],
        proof_points=["Kết quả rõ ràng"],
    )
    result = run_pipeline(brief)
    project_id = result["project_id"]
    directory = tmp_path / project_id

    assert (directory / "brief.json").exists()
    assert (directory / "research.json").exists()
    assert (directory / "script.json").exists()
    assert (directory / "storyboard.json").exists()
    assert (directory / "captions.srt").exists()
    assert (directory / "manifest.json").exists()
    assert result["manifest"]["status"] == "pending_review"


def test_render_requires_approval(tmp_path):
    os.environ["PROJECT_OUTPUT_DIR"] = str(tmp_path)
    brief = Brief(name="Approval Test", audience="Người mua")
    result = run_pipeline(brief)
    try:
        render_project(result["project_id"])
        assert False, "render should require approval"
    except PermissionError:
        pass


def test_approval_can_enable_render(tmp_path):
    os.environ["PROJECT_OUTPUT_DIR"] = str(tmp_path)
    brief = Brief(name="Approved Test", audience="Người mua")
    result = run_pipeline(brief)
    manifest = approve_project(result["project_id"])
    assert manifest["status"] == "approved"
    assert manifest["review"]["status"] == "approved"
    assert manifest["review"]["approved"] is True


def test_project_id_cannot_escape_output_directory(tmp_path):
    os.environ["PROJECT_OUTPUT_DIR"] = str(tmp_path)
    try:
        approve_project("../outside")
        assert False, "path traversal should be rejected"
    except FileNotFoundError:
        pass


def test_malformed_script_falls_back_to_safe_storyboard(tmp_path):
    from product_video_pipeline.scriptwriter import build_storyboard

    brief = Brief(name="Safe Test", audience="Người mua", duration_seconds=6)
    storyboard = build_storyboard(brief, {"concepts": "invalid", "selected_concept": "invalid"})

    assert storyboard["duration_seconds"] == 6
    assert len(storyboard["frames"]) == 1
    assert storyboard["frames"][0]["end"] == 6
