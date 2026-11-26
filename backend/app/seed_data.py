"""
Database Seeder for CodeForge Demo Environment
Creates default organization, users, repository metadata, verified tasks,
reference solutions, test cases, bug traps, learner skill profiles, and assessments.
"""
import os
import json
from sqlalchemy.orm import Session
from app.core.database import SessionLocal, Base, engine
from app.core.security import hash_password
from app.models import (
    Organization, User, Repository, RepositoryFile, TaskBlueprint,
    Task, ReferenceSolution, TestCase, BugTrap, TaskValidationRun,
    LearnerSkillProfile, Assessment, QualityAuditLog
)
from app.services.agents import RepositoryTaskCatalogue
from app.services.verification import TaskVerificationPipeline

def init_db(db: Session = None):
    # Ensure tables are created
    Base.metadata.create_all(bind=engine)
    
    close_after = False
    if db is None:
        db = SessionLocal()
        close_after = True

    try:
        # Check if already seeded
        if db.query(User).filter_by(username="learner_alex").first():
            return

        # 1. Organization
        org = Organization(
            name="CodeForge Engineering Academy",
            slug="codeforge-academy"
        )
        db.add(org)
        db.flush()

        # 2. Users
        learner = User(
            org_id=org.id,
            email="learner@codeforge.io",
            username="learner_alex",
            hashed_password=hash_password("Learner123!"),
            role="learner",
            full_name="Alex Chen"
        )
        instructor = User(
            org_id=org.id,
            email="instructor@codeforge.io",
            username="prof_carter",
            hashed_password=hash_password("Instructor123!"),
            role="instructor",
            full_name="Prof. David Carter"
        )
        admin = User(
            org_id=org.id,
            email="admin@codeforge.io",
            username="admin_sarah",
            hashed_password=hash_password("Admin123!"),
            role="admin",
            full_name="Sarah Jenkins"
        )
        db.add_all([learner, instructor, admin])
        db.flush()

        # 3. Learner Skill Profile
        profile = LearnerSkillProfile(
            user_id=learner.id,
            skill_matrix={
                "python_proficiency": 55,
                "debugging": 45,
                "testing": 40,
                "sql_databases": 35,
                "api_design": 50,
                "security": 40,
                "performance": 45,
                "edge_case_handling": 35
            },
            total_attempted=2,
            total_passed=1,
            recurring_error_patterns=["floating_point_rounding"],
            recommended_difficulty="junior"
        )
        db.add(profile)

        # 4. Repository (Sample E-Commerce Repo)
        sample_repo_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "sample_repo"))
        repo = Repository(
            owner_id=learner.id,
            name="ecommerce-backend-core",
            url="https://github.com/codeforge-demo/ecommerce-backend-core",
            branch="main",
            detected_language="python",
            analysis_summary={
                "total_files": 4,
                "languages": {"python": 4},
                "test_coverage_estimate": "Low (< 30%) - Critical Need for Test Suites",
                "code_smells": [
                    "payment_gateway.py: [BUG] Float precision rounding issue",
                    "user_service.py: [SMELL] Missing email regex validation",
                    "discount_engine.py: [SMELL] Duplicated discount thresholds across tiers"
                ]
            }
        )
        db.add(repo)
        db.flush()

        # 5. Populate Multi-Language Tasks from Catalogue
        task_specs = [
            RepositoryTaskCatalogue.get_currency_conversion_task(),
            RepositoryTaskCatalogue.get_api_validation_task(),
            RepositoryTaskCatalogue.get_discount_refactor_task(),
            RepositoryTaskCatalogue.get_js_async_retry_task(),
            RepositoryTaskCatalogue.get_sql_revenue_cohort_task(),
            RepositoryTaskCatalogue.get_java_lru_cache_task(),
            RepositoryTaskCatalogue.get_cpp_memory_pool_task()
        ]

        created_task_ids = []

        for spec in task_specs:
            spec_lang = spec.get("language", "python")
            # Create Blueprint
            blueprint = TaskBlueprint(
                repo_id=repo.id,
                source_type="repo",
                raw_prompt=f"Create a personalized task for junior backend developer based on {spec['title']}",
                extracted_objectives=spec["learning_objectives"],
                constraints=[f"Executable in {spec_lang} sandbox", "Resource limits", "Unit + Edge case coverage"],
                target_difficulty=spec["difficulty"]
            )
            db.add(blueprint)
            db.flush()

            # Run Closed-Loop Verification Pipeline
            verification_result = TaskVerificationPipeline.verify_task_package(spec)

            task = Task(
                blueprint_id=blueprint.id,
                title=spec["title"],
                slug=spec["slug"],
                difficulty=spec["difficulty"],
                language=spec_lang,
                description=spec["description"],
                starter_code=spec["starter_code"],
                learning_objectives=spec["learning_objectives"],
                tags=spec["tags"],
                evaluation_rubric=spec["evaluation_rubric"],
                hints=spec["hints"],
                is_published=verification_result["status"] == "passed",
                quality_score=verification_result["quality_score"],
                validation_status=verification_result["status"]
            )
            db.add(task)
            db.flush()
            created_task_ids.append(task.id)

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

            # Add Visible Tests
            visible_tc = TestCase(
                task_id=task.id,
                test_name="visible_test_suite",
                test_code=spec["visible_tests"],
                category="unit",
                is_hidden=False,
                weight=1.0
            )
            # Add Hidden Tests
            hidden_tc = TestCase(
                task_id=task.id,
                test_name="hidden_validation_suite",
                test_code=spec["hidden_tests"],
                category="edge_case",
                is_hidden=True,
                weight=2.0
            )
            db.add_all([visible_tc, hidden_tc])

            # Add Bug Traps
            for trap in spec.get("bug_traps", []):
                # Check if caught
                detected = any(
                    d.get("trap_name") == trap.get("name") and d.get("detected")
                    for d in verification_result.get("bug_trap_results", {}).get("details", [])
                )
                bt = BugTrap(
                    task_id=task.id,
                    name=trap["name"],
                    bug_type=trap["bug_type"],
                    buggy_code=trap["buggy_code"],
                    expected_failure_reason=trap["expected_failure_reason"],
                    detected=detected,
                    detection_details=trap
                )
                db.add(bt)

            # Add Validation Run Record
            val_run = TaskValidationRun(
                task_id=task.id,
                status=verification_result["status"],
                quality_score=verification_result["quality_score"],
                metrics_breakdown=verification_result["metrics"],
                ref_solution_consistency_pass=verification_result["ref_solution_results"]["solution_a_passed"] and verification_result["ref_solution_results"]["solution_b_passed"],
                bug_trap_detection_rate=verification_result["bug_trap_results"]["detection_rate"],
                edge_case_pass_rate=1.0,
                execution_logs=f"Verified through CodeForge Sandbox. Quality Score: {verification_result['quality_score']}/100."
            )
            db.add(val_run)

            # Audit log
            audit = QualityAuditLog(
                task_id=task.id,
                stage="task_verification",
                action="published",
                details={
                    "quality_score": verification_result["quality_score"],
                    "bug_trap_rate": verification_result["bug_trap_results"]["detection_rate"],
                    "repair_iterations": verification_result.get("repair_iterations", 0)
                }
            )
            db.add(audit)

        # 6. Recruiter Assessment
        assessment = Assessment(
            org_id=org.id,
            title="Junior Backend Developer Assessment",
            target_role="Junior Backend Engineer",
            time_limit_minutes=45,
            task_ids=created_task_ids,
            proctoring_rules={
                "record_keystrokes": True,
                "tab_switch_warning": True
            },
            anti_ai_measures={
                "randomize_variable_names": True,
                "private_hidden_tests": True
            }
        )
        db.add(assessment)

        db.commit()
        print("CodeForge database successfully seeded with verified demo tasks, users, and repository!")
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise e
    finally:
        if close_after:
            db.close()

if __name__ == "__main__":
    init_db()
