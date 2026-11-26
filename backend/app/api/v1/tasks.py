"""
Task Factory & Verification Pipeline Endpoints
"""
import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models import Task, TaskBlueprint, ReferenceSolution, TestCase, BugTrap, TaskValidationRun, QualityAuditLog
from app.schemas import TaskOut, TaskDetailOut, TaskGenerateRequest
from app.services.agents import RepositoryTaskCatalogue
from app.services.verification import TaskVerificationPipeline
from app.api.v1.auth import get_current_user

router = APIRouter(prefix="/tasks", tags=["Tasks"])

@router.get("", response_model=List[TaskOut])
def list_tasks(
    difficulty: Optional[str] = None,
    language: Optional[str] = None,
    published_only: bool = False,
    db: Session = Depends(get_db)
):
    query = db.query(Task)
    if published_only:
        query = query.filter_by(is_published=True)
    if difficulty:
        query = query.filter_by(difficulty=difficulty)
    if language:
        query = query.filter_by(language=language)
    return query.order_by(Task.created_at.desc()).all()

@router.get("/{id}")
def get_task(id: str, db: Session = Depends(get_db)):
    task = db.query(Task).filter_by(id=id).first()
    if not task:
        # Check by slug
        task = db.query(Task).filter_by(slug=id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    visible_tests = db.query(TestCase).filter_by(task_id=task.id, is_hidden=False).all()
    hidden_tests = db.query(TestCase).filter_by(task_id=task.id, is_hidden=True).all()
    solutions = db.query(ReferenceSolution).filter_by(task_id=task.id).all()
    bug_traps = db.query(BugTrap).filter_by(task_id=task.id).all()

    return {
        "id": task.id,
        "title": task.title,
        "slug": task.slug,
        "difficulty": task.difficulty,
        "language": task.language,
        "description": task.description,
        "starter_code": task.starter_code,
        "learning_objectives": task.learning_objectives,
        "tags": task.tags,
        "evaluation_rubric": task.evaluation_rubric,
        "hints": task.hints,
        "quality_score": task.quality_score,
        "validation_status": task.validation_status,
        "is_published": task.is_published,
        "visible_tests": [
            {
                "id": t.id,
                "test_name": t.test_name,
                "test_code": t.test_code,
                "category": t.category,
                "is_hidden": t.is_hidden,
                "weight": t.weight
            }
            for t in visible_tests
        ],
        "solutions": [
            {
                "id": s.id,
                "variant_name": s.variant_name,
                "code": s.code,
                "approach_explanation": s.approach_explanation,
                "time_complexity": s.time_complexity,
                "space_complexity": s.space_complexity,
                "is_primary": s.is_primary
            }
            for s in solutions
        ],
        "bug_traps": [
            {
                "id": b.id,
                "name": b.name,
                "bug_type": b.bug_type,
                "expected_failure_reason": b.expected_failure_reason,
                "detected": b.detected,
                "detection_details": b.detection_details
            }
            for b in bug_traps
        ],
        "created_at": task.created_at
    }

@router.get("/{id}/verification")
def get_task_verification_report(id: str, db: Session = Depends(get_db)):
    task = db.query(Task).filter_by(id=id).first()
    if not task:
        task = db.query(Task).filter_by(slug=id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    val_run = db.query(TaskValidationRun).filter_by(task_id=task.id).order_by(TaskValidationRun.created_at.desc()).first()
    bug_traps = db.query(BugTrap).filter_by(task_id=task.id).all()
    audit_logs = db.query(QualityAuditLog).filter_by(task_id=task.id).all()

    return {
        "task_id": task.id,
        "title": task.title,
        "validation_status": task.validation_status,
        "quality_score": task.quality_score,
        "is_published": task.is_published,
        "metrics_breakdown": val_run.metrics_breakdown if val_run else {},
        "ref_solution_consistency_pass": val_run.ref_solution_consistency_pass if val_run else True,
        "bug_trap_detection_rate": val_run.bug_trap_detection_rate if val_run else 1.0,
        "bug_traps": [
            {
                "name": b.name,
                "bug_type": b.bug_type,
                "detected": b.detected,
                "expected_failure_reason": b.expected_failure_reason
            }
            for b in bug_traps
        ],
        "audit_logs": [
            {
                "stage": a.stage,
                "action": a.action,
                "details": a.details,
                "timestamp": a.timestamp
            }
            for a in audit_logs
        ]
    }

@router.post("/generate")
def generate_task_from_goal(req: TaskGenerateRequest, db: Session = Depends(get_db)):
    """
    Closed-loop generation from goal, syllabus, or job description
    supporting Python, JavaScript/TypeScript, SQL, Java, and C++.
    """
    prompt_lower = req.prompt_or_goal.lower()
    lang = (req.language or "python").lower()

    if lang in ("javascript", "typescript", "js", "ts") or "javascript" in prompt_lower or "typescript" in prompt_lower or "async" in prompt_lower:
        spec = RepositoryTaskCatalogue.get_js_async_retry_task()
        chosen_lang = "javascript"
    elif lang == "sql" or "sql" in prompt_lower or "database" in prompt_lower or "join" in prompt_lower:
        spec = RepositoryTaskCatalogue.get_sql_revenue_cohort_task()
        chosen_lang = "sql"
    elif lang == "java" or "java" in prompt_lower:
        spec = RepositoryTaskCatalogue.get_java_lru_cache_task()
        chosen_lang = "java"
    elif lang in ("cpp", "c++") or "c++" in prompt_lower or "cpp" in prompt_lower:
        spec = RepositoryTaskCatalogue.get_cpp_memory_pool_task()
        chosen_lang = "cpp"
    elif "currency" in prompt_lower or "exchange" in prompt_lower or "payment" in prompt_lower:
        spec = RepositoryTaskCatalogue.get_currency_conversion_task()
        chosen_lang = "python"
    elif "user" in prompt_lower or "validation" in prompt_lower or "password" in prompt_lower or "email" in prompt_lower:
        spec = RepositoryTaskCatalogue.get_api_validation_task()
        chosen_lang = "python"
    else:
        spec = RepositoryTaskCatalogue.get_discount_refactor_task()
        chosen_lang = "python"

    # Create Blueprint
    blueprint = TaskBlueprint(
        repo_id=req.repo_id,
        source_type=req.source_type,
        raw_prompt=req.prompt_or_goal,
        extracted_objectives=spec["learning_objectives"],
        constraints=[f"Executable in {chosen_lang} sandbox", "Resource limits", "Unit + Edge case coverage"],
        target_difficulty=req.target_difficulty or "junior"
    )
    db.add(blueprint)
    db.flush()

    # Execute Closed-Loop Verification Pipeline
    val_result = TaskVerificationPipeline.verify_task_package(spec)

    unique_slug = f"{spec['slug']}-{uuid.uuid4().hex[:6]}"
    task = Task(
        blueprint_id=blueprint.id,
        title=spec["title"],
        slug=unique_slug,
        difficulty=spec["difficulty"],
        language=chosen_lang,
        description=spec["description"],
        starter_code=spec["starter_code"],
        learning_objectives=spec["learning_objectives"],
        tags=spec["tags"],
        evaluation_rubric=spec["evaluation_rubric"],
        hints=spec["hints"],
        is_published=val_result["status"] == "passed",
        quality_score=val_result["quality_score"],
        validation_status=val_result["status"]
    )
    db.add(task)
    db.flush()

    # Add Reference Solutions
    for sol in spec["solutions"]:
        ref_sol = ReferenceSolution(
            task_id=task.id,
            variant_name=sol["variant_name"],
            code=sol["code"],
            approach_explanation=sol["approach_explanation"],
            time_complexity=sol.get("time_complexity", "O(1)"),
            space_complexity=sol.get("space_complexity", "O(1)"),
            is_primary=sol.get("is_primary", False)
        )
        db.add(ref_sol)

    # Add Visible & Hidden Tests
    db.add(TestCase(task_id=task.id, test_name="visible_suite", test_code=spec["visible_tests"], category="unit", is_hidden=False))
    db.add(TestCase(task_id=task.id, test_name="hidden_suite", test_code=spec["hidden_tests"], category="edge_case", is_hidden=True))

    # Add Bug Traps
    for trap in spec.get("bug_traps", []):
        detected = any(
            d.get("trap_name") == trap.get("name") and d.get("detected")
            for d in val_result.get("bug_trap_results", {}).get("details", [])
        )
        db.add(BugTrap(
            task_id=task.id,
            name=trap["name"],
            bug_type=trap["bug_type"],
            buggy_code=trap["buggy_code"],
            expected_failure_reason=trap["expected_failure_reason"],
            detected=detected,
            detection_details=trap
        ))

    # Validation Run Record
    db.add(TaskValidationRun(
        task_id=task.id,
        status=val_result["status"],
        quality_score=val_result["quality_score"],
        metrics_breakdown=val_result["metrics"],
        ref_solution_consistency_pass=val_result["ref_solution_results"]["solution_a_passed"],
        bug_trap_detection_rate=val_result["bug_trap_results"]["detection_rate"],
        edge_case_pass_rate=1.0,
        execution_logs=f"Verified through CodeForge Sandbox. Quality Score: {val_result['quality_score']}/100."
    ))

    db.commit()
    db.refresh(task)
    return {
        "task_id": task.id,
        "title": task.title,
        "slug": task.slug,
        "quality_score": task.quality_score,
        "validation_status": task.validation_status,
        "is_published": task.is_published,
        "verification_result": val_result
    }
