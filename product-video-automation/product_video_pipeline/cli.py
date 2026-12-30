import argparse
import json
from pathlib import Path

from .models import Brief
from .pipeline import approve_project, render_project, run_pipeline


def main():
    parser = argparse.ArgumentParser(description="Product video automation pipeline")
    sub = parser.add_subparsers(dest="command", required=True)

    run = sub.add_parser("run")
    run.add_argument("brief")

    approve = sub.add_parser("approve")
    approve.add_argument("project_id")

    render = sub.add_parser("render")
    render.add_argument("project_id")

    args = parser.parse_args()

    if args.command == "run":
        brief = Brief.model_validate_json(Path(args.brief).read_text(encoding="utf-8"))
        print(json.dumps(run_pipeline(brief), ensure_ascii=False, indent=2))
    elif args.command == "approve":
        print(json.dumps(approve_project(args.project_id), ensure_ascii=False, indent=2))
    elif args.command == "render":
        print(json.dumps(render_project(args.project_id), ensure_ascii=False, indent=2))
