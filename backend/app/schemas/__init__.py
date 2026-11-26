"""
Pydantic Schemas for API Serialization and Request Validation
"""
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field
import datetime

# --- Auth Schemas ---
class UserCreate(BaseModel):
    email: str
    username: str
    password: str
    full_name: Optional[str] = None
    role: Optional[str] = "learner"

class UserLogin(BaseModel):
    username: str
    password: str

class UserOut(BaseModel):
    id: str
    email: str
    username: str
    full_name: Optional[str]
    role: str
    created_at: datetime.datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut

# --- Repository Schemas ---
class RepoScanRequest(BaseModel):
    url_or_path: str
    name: Optional[str] = None
    branch: Optional[str] = "main"

class OpportunityOut(BaseModel):
    file_path: str
    target_symbol: str
    opportunity_type: str # bug_fix, input_validation, refactor, test_coverage, security
    description: str
    suggested_task_title: str
    difficulty: str
    estimated_minutes: int

class RepoAnalysisSummary(BaseModel):
    total_files: int
    languages: Dict[str, int]
    code_smells: List[str]
    test_coverage_estimate: str
    opportunities: List[OpportunityOut]

class RepoOut(BaseModel):
    id: str
    name: str
    branch: str
    detected_language: str
    analysis_summary: Dict[str, Any]
    created_at: datetime.datetime

    class Config:
        from_attributes = True

# --- Task & Verification Schemas ---
class TaskGenerateRequest(BaseModel):
    source_type: str = "goal" # goal, repo, syllabus, job_desc, bug
    prompt_or_goal: str
    repo_id: Optional[str] = None
    target_difficulty: Optional[str] = "junior"
    language: Optional[str] = "python"
    learning_objectives: Optional[List[str]] = None

class ReferenceSolutionOut(BaseModel):
    id: str
    variant_name: str
    approach_explanation: Optional[str]
    time_complexity: str
    space_complexity: str
    is_primary: bool
    code: Optional[str] = None # Excluded from public learner view if needed

    class Config:
        from_attributes = True

class TestCaseOut(BaseModel):
    id: str
    test_name: str
    test_code: str
    category: str
    is_hidden: bool
    weight: float

    class Config:
        from_attributes = True

class BugTrapOut(BaseModel):
    id: str
    name: str
    bug_type: str
    expected_failure_reason: str
    detected: bool
    detection_details: Dict[str, Any]

    class Config:
        from_attributes = True

class QualityMetricsOut(BaseModel):
    ref_solution_consistency_score: float = Field(..., description="Max 20")
    hidden_test_fault_detection_score: float = Field(..., description="Max 25")
    edge_case_coverage_score: float = Field(..., description="Max 15")
    requirement_clarity_score: float = Field(..., description="Max 10")
    code_quality_score: float = Field(..., description="Max 10")
    difficulty_calibration_score: float = Field(..., description="Max 10")
    security_safety_score: float = Field(..., description="Max 10")
    total_quality_score: float = Field(..., description="Max 100")
    passed_validation: bool
    audit_reasons: List[str]

class TaskOut(BaseModel):
    id: str
    title: str
    slug: str
    difficulty: str
    language: str
    description: str
    learning_objectives: List[str]
    tags: List[str]
    quality_score: float
    validation_status: str
    is_published: bool
    created_at: datetime.datetime

    class Config:
        from_attributes = True

class TaskDetailOut(TaskOut):
    starter_code: str
    hints: List[str]
    evaluation_rubric: Dict[str, Any]
    visible_tests: List[TestCaseOut]
    reference_solutions: List[ReferenceSolutionOut]
    bug_traps: List[BugTrapOut]

# --- Sandbox Execution Schemas ---
class SandboxRunRequest(BaseModel):
    code: str
    test_code: str
    language: str = "python"
    timeout_seconds: Optional[int] = 5

class TestResultDetail(BaseModel):
    test_name: str
    passed: bool
    error: Optional[str] = None
    duration_ms: float

class SandboxRunResponse(BaseModel):
    all_passed: bool
    total_tests: int
    passed_tests: int
    failed_tests: int
    execution_time_ms: float
    stdout: str
    stderr: str
    results: List[TestResultDetail]
    security_flagged: bool = False
    security_reasons: List[str] = []

# --- Submission & Grading Schemas ---
class SubmissionCreate(BaseModel):
    task_id: str
    code: str

class FeedbackReportOut(BaseModel):
    overall_score: float
    correctness_summary: str
    time_complexity_analysis: Optional[str]
    edge_cases_failed: List[str]
    code_smells_detected: List[str]
    security_concerns: List[str]
    conceptual_gaps: List[str]
    improvement_recommendation: Optional[str]

    class Config:
        from_attributes = True

class SubmissionOut(BaseModel):
    id: str
    task_id: str
    user_id: str
    status: str
    execution_time_ms: float
    results: List[Dict[str, Any]]
    feedback: Optional[FeedbackReportOut]
    created_at: datetime.datetime

    class Config:
        from_attributes = True

# --- Learner & Adaptive Schemas ---
class SkillProfileOut(BaseModel):
    user_id: str
    skill_matrix: Dict[str, float]
    total_attempted: int
    total_passed: int
    recurring_error_patterns: List[str]
    recommended_difficulty: str
    updated_at: datetime.datetime

    class Config:
        from_attributes = True

class RecommendationOut(BaseModel):
    learner_id: str
    recommended_task: TaskOut
    personalization_reason: str
    targeted_weaknesses: List[str]
    estimated_difficulty: str

# --- Assessment Schemas ---
class AssessmentCreate(BaseModel):
    title: str
    target_role: str
    time_limit_minutes: int = 60
    task_ids: List[str]
    proctoring_rules: Optional[Dict[str, Any]] = None

class AssessmentOut(BaseModel):
    id: str
    title: str
    target_role: str
    time_limit_minutes: int
    task_ids: List[str]
    created_at: datetime.datetime

    class Config:
        from_attributes = True
