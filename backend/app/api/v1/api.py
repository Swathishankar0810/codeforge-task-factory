"""
API v1 Router Aggregator
"""
from fastapi import APIRouter
from app.api.v1.auth import router as auth_router
from app.api.v1.repositories import router as repos_router
from app.api.v1.tasks import router as tasks_router
from app.api.v1.submissions import router as submissions_router
from app.api.v1.learners import router as learners_router
from app.api.v1.assessments import router as assessments_router
from app.api.v1.admin import router as admin_router
from app.api.v1.factory import router as factory_router

api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(repos_router)
api_router.include_router(tasks_router)
api_router.include_router(submissions_router)
api_router.include_router(learners_router)
api_router.include_router(assessments_router)
api_router.include_router(admin_router)
api_router.include_router(factory_router)
