import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse

from .models import Brief
from .pipeline import approve_project, render_project, run_pipeline


app = FastAPI(
    title="Product Video Automation",
    version="0.1.0",
)


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/v1/projects")
def create_project(brief: Brief):
    try:
        result = run_pipeline(brief)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    return JSONResponse(status_code=201, content=result)


@app.post("/v1/projects/{project_id}/approve")
def approve(project_id: str):
    try:
        return {"project_id": project_id, "manifest": approve_project(project_id)}
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Project not found")


@app.post("/v1/projects/{project_id}/render")
def render(project_id: str):
    try:
        return render_project(project_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Project not found")
    except PermissionError as exc:
        raise HTTPException(status_code=409, detail=str(exc))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=os.getenv("API_HOST", "0.0.0.0"), port=int(os.getenv("API_PORT", "8000")))
