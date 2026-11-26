"""
Repository Ingestion & AST Analysis Endpoints
"""
import os
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models import Repository, RepositoryFile, User
from app.schemas import RepoScanRequest, RepoOut, OpportunityOut
from app.services.repo_scanner import RepoScanner
from app.api.v1.auth import get_current_user
from app.core.config import resolve_repo_path

router = APIRouter(prefix="/repositories", tags=["Repositories"])

@router.post("/scan", response_model=RepoOut)
def scan_repository(
    req: RepoScanRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Scans a local repository directory (or uploaded codebase), parses AST,
    and indexes code smells and task opportunities.
    """
    repo_path = resolve_repo_path(req.url_or_path)

    if not os.path.exists(repo_path):
        raise HTTPException(status_code=400, detail=f"Repository path '{repo_path}' not found on host.")

    summary = RepoScanner.scan_local_repository(repo_path)
    repo_name = req.name or os.path.basename(repo_path)

    # Check if existing repo
    repo = db.query(Repository).filter_by(name=repo_name, owner_id=current_user.id).first()
    if not repo:
        repo = Repository(
            owner_id=current_user.id,
            name=repo_name,
            url=req.url_or_path,
            branch=req.branch or "main",
            detected_language="python",
            analysis_summary=summary
        )
        db.add(repo)
    else:
        repo.analysis_summary = summary
    
    db.commit()
    db.refresh(repo)
    return repo

@router.get("", response_model=list[RepoOut])
def list_repositories(db: Session = Depends(get_db)):
    return db.query(Repository).order_by(Repository.created_at.desc()).all()

@router.get("/{id}", response_model=RepoOut)
def get_repository(id: str, db: Session = Depends(get_db)):
    repo = db.query(Repository).filter_by(id=id).first()
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found")
    return repo

@router.get("/{id}/opportunities")
def get_repository_opportunities(id: str, db: Session = Depends(get_db)):
    repo = db.query(Repository).filter_by(id=id).first()
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found")
    
    summary = repo.analysis_summary or {}
    return {
        "repo_id": repo.id,
        "repo_name": repo.name,
        "coverage_estimate": summary.get("test_coverage_estimate", "Low"),
        "code_smells": summary.get("code_smells", []),
        "opportunities": summary.get("opportunities", [])
    }
