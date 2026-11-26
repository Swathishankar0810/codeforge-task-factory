"""
Core Configuration for CodeForge
"""
import os
from pydantic import BaseModel

class Settings(BaseModel):
    PROJECT_NAME: str = "CodeForge"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "codeforge-super-secret-key-production-ready-2026")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./codeforge.db")
    
    # Sandbox Limits
    SANDBOX_TIMEOUT_SECONDS: int = 5
    SANDBOX_MAX_MEMORY_MB: int = 256
    SANDBOX_DOCKER_ENABLED: bool = os.getenv("DOCKER_ENABLED", "false").lower() == "true"
    
    # Quality Control
    MIN_QUALITY_SCORE_TO_PUBLISH: float = 80.0
    MIN_BUG_TRAP_DETECTION_RATE: float = 0.80

settings = Settings()

def resolve_repo_path(repo_path: str) -> str:
    """Resolves a repository path robustly whether running from project root or backend/."""
    if not repo_path:
        return repo_path
    if os.path.isabs(repo_path) and os.path.exists(repo_path):
        return repo_path
    if os.path.exists(repo_path):
        return os.path.abspath(repo_path)
    # Check parent directory (e.g. if current working dir is backend/)
    parent_attempt = os.path.abspath(os.path.join(os.getcwd(), "..", repo_path))
    if os.path.exists(parent_attempt):
        return parent_attempt
    # Check relative to backend/app/../..
    app_root_attempt = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", repo_path))
    if os.path.exists(app_root_attempt):
        return app_root_attempt
    return os.path.abspath(repo_path)


