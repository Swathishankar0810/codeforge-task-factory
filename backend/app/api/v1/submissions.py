"""
Submissions, Automated Grading & Deep Feedback Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models import (
    Task, Submission, SubmissionResult, FeedbackReport,
    TestCase, LearnerSkillProfile, User
)
from app.schemas import SubmissionCreate
from app.services.grading import SubmissionGrader
from app.services.personalization import PersonalizationEngine
from app.api.v1.auth import get_current_user

router = APIRouter(prefix="/submissions", tags=["Submissions"])

@router.post("")
def submit_solution(
    req: SubmissionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Submits learner code, runs automated grading against visible and hidden tests,
    generates deep feedback, and adapts the learner's skill profile.
    """
    task = db.query(Task).filter_by(id=req.task_id).first()
    if not task:
        task = db.query(Task).filter_by(slug=req.task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    visible_tests = db.query(TestCase).filter_by(task_id=task.id, is_hidden=False).all()
    hidden_tests = db.query(TestCase).filter_by(task_id=task.id, is_hidden=True).all()

    vis_code = "\n\n".join(t.test_code for t in visible_tests)
    hid_code = "\n\n".join(t.test_code for t in hidden_tests)

    # Automated Grading across target language (Python, JS, SQL, Java, C++)
    grade_res = SubmissionGrader.grade_submission(
        submission_code=req.code,
        visible_test_code=vis_code,
        hidden_test_code=hid_code,
        task_metadata={"title": task.title, "difficulty": task.difficulty},
        language=task.language or "python"
    )

    # Record Submission in DB
    sub = Submission(
        task_id=task.id,
        user_id=current_user.id,
        code=req.code,
        status="passed" if grade_res["all_passed"] else "failed",
        execution_time_ms=grade_res["execution_time_ms"],
        memory_used_kb=128.0
    )
    db.add(sub)
    db.flush()

    # Record Individual Test Results
    for r in grade_res["results"]:
        db.add(SubmissionResult(
            submission_id=sub.id,
            test_name=r["test_name"],
            passed=r["passed"],
            error_message=r.get("error"),
            duration_ms=r.get("duration_ms", 0.0),
            is_hidden=False
        ))

    # Record Feedback Report
    fb_data = grade_res["feedback"]
    feedback = FeedbackReport(
        submission_id=sub.id,
        overall_score=fb_data["overall_score"],
        correctness_summary=fb_data["correctness_summary"],
        time_complexity_analysis=fb_data["time_complexity_analysis"],
        edge_cases_failed=fb_data["edge_cases_failed"],
        code_smells_detected=fb_data["code_smells_detected"],
        security_concerns=fb_data["security_concerns"],
        conceptual_gaps=fb_data["conceptual_gaps"],
        improvement_recommendation=fb_data["improvement_recommendation"]
    )
    db.add(feedback)

    # Update Learner Skill Profile
    profile = db.query(LearnerSkillProfile).filter_by(user_id=current_user.id).first()
    if profile:
        profile.total_attempted = (profile.total_attempted or 0) + 1
        if grade_res["all_passed"]:
            profile.total_passed = (profile.total_passed or 0) + 1

        updated_profile = PersonalizationEngine.update_profile_from_submission(
            current_matrix=profile.skill_matrix or {},
            recurring_patterns=profile.recurring_error_patterns or [],
            grading_feedback=fb_data
        )
        profile.skill_matrix = updated_profile["skill_matrix"]
        profile.recurring_error_patterns = updated_profile["recurring_error_patterns"]
        profile.recommended_difficulty = updated_profile["recommended_difficulty"]

    db.commit()

    # Recommend next task
    all_tasks = db.query(Task).filter_by(is_published=True).all()
    task_dicts = [{"id": t.id, "title": t.title, "slug": t.slug, "difficulty": t.difficulty} for t in all_tasks]
    recommendation = PersonalizationEngine.recommend_next_task(
        learner_id=current_user.id,
        profile_data={
            "recurring_error_patterns": profile.recurring_error_patterns if profile else [],
            "recommended_difficulty": profile.recommended_difficulty if profile else "junior"
        },
        available_tasks=task_dicts
    )

    return {
        "submission_id": sub.id,
        "task_id": task.id,
        "status": sub.status,
        "all_passed": grade_res["all_passed"],
        "overall_score": fb_data["overall_score"],
        "execution_time_ms": sub.execution_time_ms,
        "results": grade_res["results"],
        "feedback": fb_data,
        "next_recommendation": recommendation
    }

@router.get("/{id}")
def get_submission(id: str, db: Session = Depends(get_db)):
    sub = db.query(Submission).filter_by(id=id).first()
    if not sub:
        raise HTTPException(status_code=404, detail="Submission not found")
    
    results = db.query(SubmissionResult).filter_by(submission_id=sub.id).all()
    feedback = db.query(FeedbackReport).filter_by(submission_id=sub.id).first()

    return {
        "id": sub.id,
        "task_id": sub.task_id,
        "user_id": sub.user_id,
        "status": sub.status,
        "execution_time_ms": sub.execution_time_ms,
        "code": sub.code,
        "results": [
            {
                "test_name": r.test_name,
                "passed": r.passed,
                "error_message": r.error_message,
                "duration_ms": r.duration_ms
            }
            for r in results
        ],
        "feedback": {
            "overall_score": feedback.overall_score if feedback else 0,
            "correctness_summary": feedback.correctness_summary if feedback else "",
            "edge_cases_failed": feedback.edge_cases_failed if feedback else [],
            "code_smells_detected": feedback.code_smells_detected if feedback else [],
            "conceptual_gaps": feedback.conceptual_gaps if feedback else [],
            "improvement_recommendation": feedback.improvement_recommendation if feedback else ""
        } if feedback else None,
        "created_at": sub.created_at
    }
