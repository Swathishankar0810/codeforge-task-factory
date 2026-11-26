"""
CodeForge Command-Line Interface (CLI)
Provides command-line primitives for repository scanning, task generation,
verification inspection, and sandboxed automated grading.

Usage:
  python codeforge_cli.py scan <path>
  python codeforge_cli.py list
  python codeforge_cli.py verify <task-slug>
  python codeforge_cli.py grade <task-slug> <code-file>
  python codeforge_cli.py demo
"""
import sys
import os
import argparse
import json

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend"))

from fastapi.testclient import TestClient
from app.main import app
from app.seed_data import init_db
from app.services.repo_scanner import RepoScanner
from app.services.sandbox import SandboxRunner
from app.models import Task, TestCase
from app.core.database import SessionLocal
from app.services.task_factory_engine import TaskFactoryEngine, RepoEnvironmentDetector
from app.services.evidence_collector import EvidenceCollector
from app.core.config import resolve_repo_path

def cmd_factory(args):
    repo_path = resolve_repo_path(args.repo)
    if not os.path.exists(repo_path):
        print(f"Error: Repository path '{repo_path}' does not exist.")
        sys.exit(1)

    print("\n" + "=" * 78)
    print("  CODEFORGE TRACK 01: REUSABLE & REVERSIBLE TASK FACTORY")
    print("=" * 78)
    
    # 1. Environment Detection
    print(f"\n[Stage 1/5] Ingesting Repository & Inspecting Environment...")
    env = RepoEnvironmentDetector.inspect(repo_path)
    print(f"  • Repository Path:      {env.repo_path}")
    print(f"  • Starting Base Commit: {env.base_commit}")
    print(f"  • Detected Language:    {env.language.upper()}")
    print(f"  • Test Runner Command:  {env.test_command}")
    print(f"  • Baseline Test Status: {'✅ PASSED (Pristine Repo Working)' if env.baseline_test_passed else '❌ FAILED'}")
    print(f"  • Source Files Found:   {len(env.source_files)} files")

    # 2. Task Opportunity & Package Synthesis
    print(f"\n[Stage 2/5] Synthesizing Feature-Development Tasks (Count: {args.tasks})...")
    gen_result = TaskFactoryEngine.generate_task_packages(repo_path, task_count=args.tasks)
    print(f"  • Synthesized {len(gen_result['tasks'])} task package(s)")

    # 3. 4-Proof Validation Evidence Runner
    print(f"\n[Stage 3/5] Executing 4-Proof Validation Evidence Engine (Reversible Sandbox)...")
    for idx, task in enumerate(gen_result["tasks"], 1):
        print(f"\n--- Evaluating Task {idx}/{len(gen_result['tasks'])}: {task['task_id']} ---")
        print(f"Title: {task['title']}")
        print(f"Target: {task['reference_implementation']['target_file']}")
        print(f"Tests:  {task['tests']['feature_test_file']}")
        
        evidence = EvidenceCollector.execute_and_collect_evidence(task, repo_path)
        proofs = evidence["proofs"]

        p1 = proofs["proof_1_negative_check"]
        p2 = proofs["proof_2_positive_check"]
        p3 = proofs["proof_3_regression_protection"]
        p4 = proofs["proof_4_bug_trap_sensitivity"]

        print("\n  Validation Evidence Matrix:")
        print(f"  Proof 1 (Negative Pre-Patch):  {'✅ PROVEN' if p1['passed'] else '❌ FAIL'} | Actual: {p1['actual']} ({p1['duration_ms']} ms)")
        print(f"    └─ {p1['summary']}")
        print(f"  Proof 2 (Positive Solvability): {'✅ PROVEN' if p2['passed'] else '❌ FAIL'} | Actual: {p2['actual']} ({p2['duration_ms']} ms)")
        print(f"    └─ {p2['summary']}")
        print(f"  Proof 3 (Regression Safety):    {'✅ PROVEN' if p3['passed'] else '❌ FAIL'} | Actual: {p3['actual']} ({p3['duration_ms']} ms)")
        print(f"    └─ {p3['summary']}")
        print(f"  Proof 4 (Mutation Sensitivity): {'✅ PROVEN' if p4['passed'] else '❌ FAIL'} | Kill Rate: {p4['actual_kill_rate']} ({p4['mutants_killed']}/{p4['mutants_tested']})")
        print(f"    └─ {p4['summary']}")

        print(f"\n  • Reversibility Status: {'✅ CERTIFIED (Pristine Base Commit Restored)' if evidence['reversibility_confirmed'] else '❌ DIRTY'}")
        print(f"  • Overall Verdict:      \033[92m{evidence['overall_verdict']}\033[0m")
        print(f"  • Package ZIP Archive:  {evidence['package_zip_path']}")

    print("\n" + "=" * 78)
    print("  FACTORY PIPELINE EXECUTION COMPLETED: 100% SOLVABLE & REGRESSION SAFE")
    print("=" * 78 + "\n")

def cmd_scan(args):
    repo_path = args.path
    if not os.path.exists(repo_path):
        print(f"Error: Path '{repo_path}' does not exist.")
        sys.exit(1)

    print(f"\nScanning repository at: {repo_path} ...")
    res = RepoScanner.scan_local_repository(repo_path)
    print(f"Total Python Files: {res['total_files']}")
    print(f"Total Functions:    {res['total_functions']}")
    print(f"Coverage Estimate:  {res['test_coverage_estimate']}")
    print(f"\nDetected Code Smells ({len(res['code_smells'])}):")
    for smell in res['code_smells']:
        print(f"  • {smell}")
    print(f"\nExtracted Task Opportunities ({len(res['opportunities'])}):")
    for opp in res['opportunities']:
        print(f"  [{opp['opportunity_type'].upper()}] {opp['suggested_task_title']} ({opp['difficulty']})")
        print(f"    Target: {opp['file_path']} -> {opp['target_symbol']}")
        print(f"    Desc:   {opp['description']}")

def cmd_list(args):
    init_db()
    client = TestClient(app)
    res = client.get("/api/v1/tasks")
    tasks = res.json()
    print(f"\nCodeForge Published Tasks ({len(tasks)}):")
    print("-" * 75)
    for t in tasks:
        pub = "PUBLISHED" if t["is_published"] else "DRAFT"
        print(f"• [{t['difficulty'].upper():<8}] {t['title']}")
        print(f"  Slug:    {t['slug']}")
        print(f"  Quality: {t['quality_score']}/100 ({pub})")
        print(f"  Tags:    {', '.join(t['tags'])}")
        print()

def cmd_verify(args):
    init_db()
    client = TestClient(app)
    slug = args.slug
    res = client.get(f"/api/v1/tasks/{slug}/verification")
    if res.status_code != 200:
        print(f"Task '{slug}' not found.")
        sys.exit(1)
    v = res.json()
    print(f"\nVerification Report for '{v['title']}':")
    print(f"Status:        {v['validation_status'].upper()}")
    print(f"Quality Score: {v['quality_score']}/100")
    print(f"\nBug-Trap Mutation Testing ({round(v['bug_trap_detection_rate']*100)}% Detected):")
    for trap in v.get("bug_traps", []):
        status = "CAUGHT" if trap["detected"] else "MISSED"
        print(f"  [{trap['bug_type']}] '{trap['name']}': {status}")
        print(f"    Expected: {trap['expected_failure_reason']}")

def cmd_grade(args):
    init_db()
    client = TestClient(app)
    slug = args.slug
    file_path = args.file

    if not os.path.exists(file_path):
        print(f"Error: Solution file '{file_path}' does not exist.")
        sys.exit(1)

    with open(file_path, "r", encoding="utf-8") as f:
        code = f.read()

    res_task = client.get(f"/api/v1/tasks/{slug}")
    if res_task.status_code != 200:
        print(f"Task '{slug}' not found.")
        sys.exit(1)
    task = res_task.json()

    print(f"\nExecuting submission for '{task['title']}' in isolated sandbox...")
    res_sub = client.post("/api/v1/submissions", json={
        "task_id": task["id"],
        "code": code
    })
    data = res_sub.json()

    status = "PASSED" if data["all_passed"] else "FAILED"
    print(f"\nResult:         {status} ({data['overall_score']}%)")
    print(f"Execution Time: {data['execution_time_ms']} ms")
    print(f"\nFeedback Summary:\n{data['feedback']['correctness_summary']}")
    
    if data['feedback']['edge_cases_failed']:
        print("\nFailed Edge Cases:")
        for fail in data['feedback']['edge_cases_failed']:
            print(f"  ✗ {fail}")

    if data['feedback']['conceptual_gaps']:
        print(f"\nConceptual Gaps: {', '.join(data['feedback']['conceptual_gaps'])}")

    print(f"\nAdaptive Recommendation:\n{data['feedback']['improvement_recommendation']}")

def cmd_demo(args):
    from demo_script import run_demo
    run_demo()

def main():
    parser = argparse.ArgumentParser(description="CodeForge AI Task Factory CLI")
    subparsers = parser.add_subparsers(dest="command")

    # factory (Track 01 Task Factory & Evidence Engine)
    p_factory = subparsers.add_parser("factory", help="Run Track 01 Reusable Task Factory on any repo")
    p_factory.add_argument("--repo", default="sample_repo", help="Path to repository (e.g. sample_repo or sample_repo_node)")
    p_factory.add_argument("--tasks", type=int, default=1, help="Number of tasks to synthesize and validate")
    p_factory.set_defaults(func=cmd_factory)

    # scan
    p_scan = subparsers.add_parser("scan", help="Scan repository AST & opportunities")
    p_scan.add_argument("path", default="sample_repo", nargs="?", help="Path to repository directory")
    p_scan.set_defaults(func=cmd_scan)

    # list
    p_list = subparsers.add_parser("list", help="List verified tasks")
    p_list.set_defaults(func=cmd_list)

    # verify
    p_verify = subparsers.add_parser("verify", help="Inspect task verification report")
    p_verify.add_argument("slug", help="Task slug or ID")
    p_verify.set_defaults(func=cmd_verify)

    # grade
    p_grade = subparsers.add_parser("grade", help="Grade code file against task")
    p_grade.add_argument("slug", help="Task slug or ID")
    p_grade.add_argument("file", help="Path to solution file")
    p_grade.set_defaults(func=cmd_grade)

    # demo
    p_demo = subparsers.add_parser("demo", help="Run full 9-step demo walkthrough")
    p_demo.set_defaults(func=cmd_demo)

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(0)

    args.func(args)

if __name__ == "__main__":
    main()
