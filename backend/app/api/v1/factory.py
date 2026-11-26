"""
Task Factory API Router
Track 01: Coding Task Factory (Innodata Hack2skill)

Endpoints for:
- Repository environment inspection
- Autonomous task package synthesis
- 4-Proof Validation Evidence execution
- One-click full pipeline execution
- Task package (.zip) and evidence export
"""
import os
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel

from app.services.task_factory_engine import TaskFactoryEngine, RepoEnvironmentDetector
from app.services.evidence_collector import EvidenceCollector
from app.core.config import resolve_repo_path

router = APIRouter(prefix="/factory", tags=["Task Factory"])

class InspectRepoRequest(BaseModel):
    repo_path: str = "sample_repo"

class GenerateTasksRequest(BaseModel):
    repo_path: str = "sample_repo"
    task_count: int = 2

class ValidateTaskRequest(BaseModel):
    repo_path: str = "sample_repo"
    task: Dict[str, Any]

class PipelineRunRequest(BaseModel):
    repo_path: str = "sample_repo"
    task_count: int = 2


@router.get("/repos")
def list_available_repositories():
    """Returns detected sample repositories ready for factory evaluation."""
    candidates = [
        {"name": "sample_repo", "label": "Python E-Commerce & Payment Gateway", "path": "sample_repo", "lang": "python"},
        {"name": "sample_repo_node", "label": "Node.js Inventory & Order API", "path": "sample_repo_node", "lang": "javascript"}
    ]
    results = []
    for c in candidates:
        resolved = resolve_repo_path(c["path"])
        if os.path.exists(resolved):
            env = RepoEnvironmentDetector.inspect(resolved)
            results.append({
                **c,
                "resolved_path": resolved,
                "base_commit": env.base_commit,
                "test_command": env.test_command,
                "source_files": env.source_files,
                "baseline_test_passed": env.baseline_test_passed
            })
    return {"repositories": results}


@router.post("/inspect")
def inspect_repository(req: InspectRepoRequest):
    """Inspects any supplied repository path to detect language, VCS commit, and test runner."""
    resolved = resolve_repo_path(req.repo_path)
    if not os.path.exists(resolved):
        raise HTTPException(status_code=404, detail=f"Repository not found at '{req.repo_path}'")
    env = RepoEnvironmentDetector.inspect(resolved)
    return {"environment": env.to_dict()}


@router.post("/generate-tasks")
def generate_tasks(req: GenerateTasksRequest):
    """Synthesizes verifiable task packages for any supplied repository."""
    resolved = resolve_repo_path(req.repo_path)
    if not os.path.exists(resolved):
        raise HTTPException(status_code=404, detail=f"Repository not found at '{req.repo_path}'")
    result = TaskFactoryEngine.generate_task_packages(resolved, task_count=req.task_count)
    return result


@router.post("/validate-task")
def validate_task(req: ValidateTaskRequest):
    """Executes the 4-proof validation evidence collector in an isolated reversible sandbox."""
    resolved = resolve_repo_path(req.repo_path)
    if not os.path.exists(resolved):
        raise HTTPException(status_code=404, detail=f"Repository not found at '{req.repo_path}'")
    evidence = EvidenceCollector.execute_and_collect_evidence(req.task, resolved)
    return {"evidence": evidence}


@router.post("/run-pipeline")
def run_full_factory_pipeline(req: PipelineRunRequest):
    resolved = resolve_repo_path(req.repo_path)
    if not os.path.exists(resolved):
        raise HTTPException(status_code=404, detail=f"Repository not found at '{req.repo_path}'")

    env = RepoEnvironmentDetector.inspect(resolved)
    gen_result = TaskFactoryEngine.generate_task_packages(resolved, task_count=req.task_count)

    verified_tasks = []
    for task in gen_result["tasks"]:
        evidence = EvidenceCollector.execute_and_collect_evidence(task, resolved)
        verified_tasks.append({
            "task_spec": task,
            "evidence": evidence
        })

    return {
        "status": "success",
        "repository": env.to_dict(),
        "total_tasks_processed": len(verified_tasks),
        "results": verified_tasks
    }


@router.get("/download-package/{task_id}")
def download_task_package(task_id: str, repo_path: str = Query("sample_repo")):
    """Serves the generated task package zip containing task_spec, diffs, tests, and evidence."""
    resolved = resolve_repo_path(repo_path)
    zip_path = os.path.join(resolved, "task_packages", f"{task_id}_package.zip")
    if not os.path.exists(zip_path):
        raise HTTPException(status_code=404, detail=f"Task package for '{task_id}' not found. Please run validation first.")
    return FileResponse(
        zip_path,
        media_type="application/zip",
        filename=f"{task_id}_task_package.zip"
    )
