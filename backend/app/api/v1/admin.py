"""
Admin Quality Control & Audit Dashboard Endpoints
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models import Task, TaskValidationRun, BugTrap, QualityAuditLog

router = APIRouter(prefix="/admin", tags=["Admin Quality Control"])

@router.get("/quality-dashboard")
def get_quality_dashboard(db: Session = Depends(get_db)):
    tasks = db.query(Task).all()
    validation_runs = db.query(TaskValidationRun).all()
    bug_traps = db.query(BugTrap).all()
    audit_logs = db.query(QualityAuditLog).order_by(QualityAuditLog.timestamp.desc()).limit(20).all()

    total_tasks = len(tasks)
    passed_tasks = sum(1 for t in tasks if t.is_published)
    avg_quality = round(sum(t.quality_score for t in tasks) / max(total_tasks, 1), 1)

    total_traps = len(bug_traps)
    caught_traps = sum(1 for b in bug_traps if b.detected)
    bug_trap_catch_rate = round((caught_traps / max(total_traps, 1)) * 100.0, 1)

    return {
        "summary": {
            "total_tasks_generated": total_tasks,
            "tasks_published": passed_tasks,
            "tasks_rejected_or_repaired": total_tasks - passed_tasks,
            "average_quality_score": avg_quality,
            "total_bug_traps_injected": total_traps,
            "bug_traps_caught": caught_traps,
            "bug_trap_detection_rate_percent": bug_trap_catch_rate,
            "verification_pass_rate_percent": round((passed_tasks / max(total_tasks, 1)) * 100.0, 1)
        },
        "tasks": [
            {
                "id": t.id,
                "title": t.title,
                "slug": t.slug,
                "difficulty": t.difficulty,
                "quality_score": t.quality_score,
                "validation_status": t.validation_status,
                "is_published": t.is_published,
                "created_at": t.created_at
            }
            for t in tasks
        ],
        "audit_logs": [
            {
                "id": a.id,
                "task_id": a.task_id,
                "stage": a.stage,
                "action": a.action,
                "details": a.details,
                "timestamp": a.timestamp
            }
            for a in audit_logs
        ]
    }
