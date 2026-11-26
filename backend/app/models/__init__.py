"""
CodeForge Core Database Models (18 Required Entities)
"""
import uuid
import datetime
from sqlalchemy import (
    Column, String, Integer, Float, Boolean, Text, DateTime, ForeignKey, JSON
)
from sqlalchemy.orm import relationship
from app.core.database import Base

def gen_uuid():
    return str(uuid.uuid4())

# 1. Organizations
class Organization(Base):
    __tablename__ = "organizations"
    id = Column(String, primary_key=True, default=gen_uuid)
    name = Column(String, nullable=False)
    slug = Column(String, unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    users = relationship("User", back_populates="organization")
    assessments = relationship("Assessment", back_populates="organization")

# 2. Users
class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True, default=gen_uuid)
    org_id = Column(String, ForeignKey("organizations.id"), nullable=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="learner") # learner, instructor, admin, recruiter
    full_name = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    organization = relationship("Organization", back_populates="users")
    skill_profile = relationship("LearnerSkillProfile", back_populates="user", uselist=False)
    submissions = relationship("Submission", back_populates="user")
    repositories = relationship("Repository", back_populates="owner")

# 3. Repositories
class Repository(Base):
    __tablename__ = "repositories"
    id = Column(String, primary_key=True, default=gen_uuid)
    owner_id = Column(String, ForeignKey("users.id"), nullable=False)
    name = Column(String, nullable=False)
    url = Column(String, nullable=True)
    branch = Column(String, default="main")
    detected_language = Column(String, default="python")
    analysis_summary = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    owner = relationship("User", back_populates="repositories")
    files = relationship("RepositoryFile", back_populates="repository", cascade="all, delete-orphan")
    blueprints = relationship("TaskBlueprint", back_populates="repository")

# 4. Repository Files
class RepositoryFile(Base):
    __tablename__ = "repository_files"
    id = Column(String, primary_key=True, default=gen_uuid)
    repo_id = Column(String, ForeignKey("repositories.id"), nullable=False)
    file_path = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    ast_metrics = Column(JSON, default=dict) # cyclomatic_complexity, functions, classes
    code_smells = Column(JSON, default=list) # todos, missing_validation, duplicated_logic
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    repository = relationship("Repository", back_populates="files")

# 5. Task Blueprints
class TaskBlueprint(Base):
    __tablename__ = "task_blueprints"
    id = Column(String, primary_key=True, default=gen_uuid)
    repo_id = Column(String, ForeignKey("repositories.id"), nullable=True)
    source_type = Column(String, nullable=False) # repo, goal, syllabus, job_desc, bug
    raw_prompt = Column(Text, nullable=False)
    extracted_objectives = Column(JSON, default=list)
    constraints = Column(JSON, default=list)
    target_difficulty = Column(String, default="medium") # easy, medium, hard
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    repository = relationship("Repository", back_populates="blueprints")
    tasks = relationship("Task", back_populates="blueprint")

# 6. Tasks
class Task(Base):
    __tablename__ = "tasks"
    id = Column(String, primary_key=True, default=gen_uuid)
    blueprint_id = Column(String, ForeignKey("task_blueprints.id"), nullable=True)
    title = Column(String, nullable=False)
    slug = Column(String, unique=True, index=True, nullable=False)
    difficulty = Column(String, default="medium")
    language = Column(String, default="python")
    description = Column(Text, nullable=False)
    starter_code = Column(Text, nullable=False)
    learning_objectives = Column(JSON, default=list)
    tags = Column(JSON, default=list)
    evaluation_rubric = Column(JSON, default=dict)
    hints = Column(JSON, default=list)
    is_published = Column(Boolean, default=False)
    quality_score = Column(Float, default=0.0)
    validation_status = Column(String, default="pending") # pending, validating, passed, rejected, repaired
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    blueprint = relationship("TaskBlueprint", back_populates="tasks")
    reference_solutions = relationship("ReferenceSolution", back_populates="task", cascade="all, delete-orphan")
    test_cases = relationship("TestCase", back_populates="task", cascade="all, delete-orphan")
    bug_traps = relationship("BugTrap", back_populates="task", cascade="all, delete-orphan")
    validation_runs = relationship("TaskValidationRun", back_populates="task", cascade="all, delete-orphan")
    submissions = relationship("Submission", back_populates="task")
    audit_logs = relationship("QualityAuditLog", back_populates="task", cascade="all, delete-orphan")

# 7. Reference Solutions (Requirement: At least 2 independent solutions)
class ReferenceSolution(Base):
    __tablename__ = "reference_solutions"
    id = Column(String, primary_key=True, default=gen_uuid)
    task_id = Column(String, ForeignKey("tasks.id"), nullable=False)
    variant_name = Column(String, nullable=False) # e.g. Solution A (Idiomatic), Solution B (Optimized)
    code = Column(Text, nullable=False)
    approach_explanation = Column(Text, nullable=True)
    time_complexity = Column(String, default="O(n)")
    space_complexity = Column(String, default="O(1)")
    is_primary = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    task = relationship("Task", back_populates="reference_solutions")

# 8. Test Cases (Visible + Hidden Edge Cases)
class TestCase(Base):
    __tablename__ = "test_cases"
    id = Column(String, primary_key=True, default=gen_uuid)
    task_id = Column(String, ForeignKey("tasks.id"), nullable=False)
    test_name = Column(String, nullable=False)
    test_code = Column(Text, nullable=False)
    category = Column(String, default="unit") # unit, boundary, edge_case, security, performance
    is_hidden = Column(Boolean, default=False)
    weight = Column(Float, default=1.0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    task = relationship("Task", back_populates="test_cases")

# 9. Bug Traps (Deliberately Buggy Implementations for Mutation Testing)
class BugTrap(Base):
    __tablename__ = "bug_traps"
    id = Column(String, primary_key=True, default=gen_uuid)
    task_id = Column(String, ForeignKey("tasks.id"), nullable=False)
    name = Column(String, nullable=False)
    bug_type = Column(String, nullable=False) # off_by_one, null_crash, inverted_logic, precision_error, missing_guard
    buggy_code = Column(Text, nullable=False)
    expected_failure_reason = Column(Text, nullable=False)
    detected = Column(Boolean, default=False)
    detection_details = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    task = relationship("Task", back_populates="bug_traps")

# 10. Task Validation Runs (Full Verification Pipeline Audit)
class TaskValidationRun(Base):
    __tablename__ = "task_validation_runs"
    id = Column(String, primary_key=True, default=gen_uuid)
    task_id = Column(String, ForeignKey("tasks.id"), nullable=False)
    status = Column(String, default="completed") # passed, failed, repaired
    quality_score = Column(Float, default=0.0)
    metrics_breakdown = Column(JSON, default=dict)
    ref_solution_consistency_pass = Column(Boolean, default=False)
    bug_trap_detection_rate = Column(Float, default=0.0)
    edge_case_pass_rate = Column(Float, default=0.0)
    execution_logs = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    task = relationship("Task", back_populates="validation_runs")

# 11. Submissions
class Submission(Base):
    __tablename__ = "submissions"
    id = Column(String, primary_key=True, default=gen_uuid)
    task_id = Column(String, ForeignKey("tasks.id"), nullable=False)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    code = Column(Text, nullable=False)
    status = Column(String, default="graded") # pending, grading, passed, failed
    execution_time_ms = Column(Float, default=0.0)
    memory_used_kb = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    task = relationship("Task", back_populates="submissions")
    user = relationship("User", back_populates="submissions")
    results = relationship("SubmissionResult", back_populates="submission", cascade="all, delete-orphan")
    feedback = relationship("FeedbackReport", back_populates="submission", uselist=False, cascade="all, delete-orphan")

# 12. Submission Results (Per Test Result)
class SubmissionResult(Base):
    __tablename__ = "submission_results"
    id = Column(String, primary_key=True, default=gen_uuid)
    submission_id = Column(String, ForeignKey("submissions.id"), nullable=False)
    test_name = Column(String, nullable=False)
    passed = Column(Boolean, default=False)
    stdout = Column(Text, nullable=True)
    stderr = Column(Text, nullable=True)
    error_message = Column(Text, nullable=True)
    duration_ms = Column(Float, default=0.0)
    is_hidden = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    submission = relationship("Submission", back_populates="results")

# 13. Feedback Reports (Deep Structured AI/Automated Diagnostic)
class FeedbackReport(Base):
    __tablename__ = "feedback_reports"
    id = Column(String, primary_key=True, default=gen_uuid)
    submission_id = Column(String, ForeignKey("submissions.id"), nullable=False)
    overall_score = Column(Float, default=0.0)
    correctness_summary = Column(Text, nullable=False)
    time_complexity_analysis = Column(String, nullable=True)
    edge_cases_failed = Column(JSON, default=list)
    code_smells_detected = Column(JSON, default=list)
    security_concerns = Column(JSON, default=list)
    conceptual_gaps = Column(JSON, default=list)
    improvement_recommendation = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    submission = relationship("Submission", back_populates="feedback")

# 14. Learner Skill Profiles
class LearnerSkillProfile(Base):
    __tablename__ = "learner_skill_profiles"
    id = Column(String, primary_key=True, default=gen_uuid)
    user_id = Column(String, ForeignKey("users.id"), unique=True, nullable=False)
    skill_matrix = Column(JSON, default=lambda: {
        "python_proficiency": 50,
        "debugging": 45,
        "testing": 40,
        "sql_databases": 30,
        "api_design": 45,
        "security": 35,
        "performance": 40,
        "edge_case_handling": 30
    })
    total_attempted = Column(Integer, default=0)
    total_passed = Column(Integer, default=0)
    recurring_error_patterns = Column(JSON, default=list) # e.g. ["floating_point_rounding", "empty_inputs"]
    recommended_difficulty = Column(String, default="junior")
    updated_at = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="skill_profile")
    skill_events = relationship("SkillEvent", back_populates="profile", cascade="all, delete-orphan")

# 15. Skill Events (Audit log of skill adjustments per submission)
class SkillEvent(Base):
    __tablename__ = "skill_events"
    id = Column(String, primary_key=True, default=gen_uuid)
    profile_id = Column(String, ForeignKey("learner_skill_profiles.id"), nullable=False)
    skill_name = Column(String, nullable=False)
    delta = Column(Float, default=0.0)
    reason = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    profile = relationship("LearnerSkillProfile", back_populates="skill_events")

# 16. Assessments (For Recruiter / Instructor Journeys)
class Assessment(Base):
    __tablename__ = "assessments"
    id = Column(String, primary_key=True, default=gen_uuid)
    org_id = Column(String, ForeignKey("organizations.id"), nullable=True)
    title = Column(String, nullable=False)
    target_role = Column(String, nullable=False) # e.g. "Junior Backend Engineer"
    time_limit_minutes = Column(Integer, default=60)
    task_ids = Column(JSON, default=list)
    proctoring_rules = Column(JSON, default=dict)
    anti_ai_measures = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    organization = relationship("Organization", back_populates="assessments")
    candidates = relationship("AssessmentCandidate", back_populates="assessment", cascade="all, delete-orphan")

# 17. Assessment Candidates
class AssessmentCandidate(Base):
    __tablename__ = "assessment_candidates"
    id = Column(String, primary_key=True, default=gen_uuid)
    assessment_id = Column(String, ForeignKey("assessments.id"), nullable=False)
    candidate_email = Column(String, nullable=False)
    status = Column(String, default="invited") # invited, in_progress, completed
    final_score = Column(Float, default=0.0)
    evidence_report = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    assessment = relationship("Assessment", back_populates="candidates")

# 18. Quality Audit Logs (Audit trail for verification, repairs, rejections)
class QualityAuditLog(Base):
    __tablename__ = "quality_audit_logs"
    id = Column(String, primary_key=True, default=gen_uuid)
    task_id = Column(String, ForeignKey("tasks.id"), nullable=False)
    stage = Column(String, nullable=False) # blueprint, ref_solution, test_suite, bug_trap, repair
    action = Column(String, nullable=False) # passed, rejected, repaired, retested
    details = Column(JSON, default=dict)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

    task = relationship("Task", back_populates="audit_logs")
