"""
Learner Profile and Adaptive Progression Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models import User, LearnerSkillProfile, Task
from app.services.personalization import PersonalizationEngine
from app.api.v1.auth import get_current_user

router = APIRouter(prefix="/learners", tags=["Learners"])

@router.get("/profile")
def get_learner_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    profile = db.query(LearnerSkillProfile).filter_by(user_id=current_user.id).first()
    if not profile:
        profile = LearnerSkillProfile(user_id=current_user.id)
        db.add(profile)
        db.commit()
        db.refresh(profile)

    return {
        "user_id": current_user.id,
        "username": current_user.username,
        "full_name": current_user.full_name,
        "skill_matrix": profile.skill_matrix,
        "total_attempted": profile.total_attempted,
        "total_passed": profile.total_passed,
        "recurring_error_patterns": profile.recurring_error_patterns,
        "recommended_difficulty": profile.recommended_difficulty,
        "updated_at": profile.updated_at
    }

@router.get("/recommendation")
def get_adaptive_recommendation(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    profile = db.query(LearnerSkillProfile).filter_by(user_id=current_user.id).first()
    all_tasks = db.query(Task).filter_by(is_published=True).all()
    task_dicts = [
        {
            "id": t.id,
            "title": t.title,
            "slug": t.slug,
            "difficulty": t.difficulty,
            "description": t.description[:200]
        }
        for t in all_tasks
    ]

    return PersonalizationEngine.recommend_next_task(
        learner_id=current_user.id,
        profile_data={
            "recurring_error_patterns": profile.recurring_error_patterns if profile else [],
            "recommended_difficulty": profile.recommended_difficulty if profile else "junior"
        },
        available_tasks=task_dicts
    )
