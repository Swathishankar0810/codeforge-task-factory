"""
Recruiter & Instructor Assessment Builder Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models import Assessment, Task
from app.schemas import AssessmentCreate, AssessmentOut

router = APIRouter(prefix="/assessments", tags=["Assessments"])

@router.get("", response_model=list[AssessmentOut])
def list_assessments(db: Session = Depends(get_db)):
    return db.query(Assessment).order_by(Assessment.created_at.desc()).all()

@router.post("", response_model=AssessmentOut)
def create_assessment(req: AssessmentCreate, db: Session = Depends(get_db)):
    assessment = Assessment(
        title=req.title,
        target_role=req.target_role,
        time_limit_minutes=req.time_limit_minutes,
        task_ids=req.task_ids,
        proctoring_rules=req.proctoring_rules or {"record_keystrokes": True},
        anti_ai_measures={"private_hidden_tests": True, "watermarking": True}
    )
    db.add(assessment)
    db.commit()
    db.refresh(assessment)
    return assessment

@router.get("/{id}")
def get_assessment(id: str, db: Session = Depends(get_db)):
    assessment = db.query(Assessment).filter_by(id=id).first()
    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found")
    
    tasks = db.query(Task).filter(Task.id.in_(assessment.task_ids or [])).all()
    return {
        "id": assessment.id,
        "title": assessment.title,
        "target_role": assessment.target_role,
        "time_limit_minutes": assessment.time_limit_minutes,
        "proctoring_rules": assessment.proctoring_rules,
        "anti_ai_measures": assessment.anti_ai_measures,
        "tasks": [
            {
                "id": t.id,
                "title": t.title,
                "slug": t.slug,
                "difficulty": t.difficulty,
                "quality_score": t.quality_score
            }
            for t in tasks
        ],
        "created_at": assessment.created_at
    }
