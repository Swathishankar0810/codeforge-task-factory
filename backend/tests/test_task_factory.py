"""
Unit & Integration Test Suite for Task Factory Engine & Validation Evidence Collector
Tests both Python and Node.js repositories for:
1. Reusable strategy & Task Package generation
2. 4-Proof Validation Evidence (Negative, Positive, Regression, Bug Traps)
3. Reversibility verification
"""
import unittest
import os
import sys

# Ensure backend is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.services.task_factory_engine import TaskFactoryEngine, RepoEnvironmentDetector
from app.services.evidence_collector import EvidenceCollector
from app.core.config import resolve_repo_path

class TestTaskFactoryAndEvidence(unittest.TestCase):
    def test_01_repo_environment_detection_python(self):
        repo_path = resolve_repo_path("sample_repo")
        env = RepoEnvironmentDetector.inspect(repo_path)
        self.assertEqual(env.language, "python")
        self.assertTrue(len(env.base_commit) > 0)
        self.assertTrue(env.baseline_test_passed)
        self.assertIn("payment_gateway.py", [f.replace("\\", "/") for f in env.source_files])

    def test_02_repo_environment_detection_node(self):
        repo_path = resolve_repo_path("sample_repo_node")
        env = RepoEnvironmentDetector.inspect(repo_path)
        self.assertEqual(env.language, "javascript")
        self.assertTrue(len(env.base_commit) > 0)
        self.assertTrue(env.baseline_test_passed)
        self.assertIn("src/inventory_service.js", [f.replace("\\", "/") for f in env.source_files])

    def test_03_python_task_generation_and_evidence(self):
        repo_path = resolve_repo_path("sample_repo")
        result = TaskFactoryEngine.generate_task_packages(repo_path, task_count=1)
        self.assertEqual(len(result["tasks"]), 1)
        task = result["tasks"][0]
        self.assertEqual(task["task_id"], "TASK-PY-01")

        # Execute 4-proof evidence collection
        evidence = EvidenceCollector.execute_and_collect_evidence(task, repo_path)
        self.assertEqual(evidence["overall_verdict"], "VERIFIED_SOLVABLE_AND_REGRESSION_SAFE")
        self.assertTrue(evidence["reversibility_confirmed"])

        proofs = evidence["proofs"]
        # Proof 1: Negative check passed (failed on base)
        self.assertTrue(proofs["proof_1_negative_check"]["passed"])
        self.assertEqual(proofs["proof_1_negative_check"]["actual"], "FAIL")

        # Proof 2: Positive check passed (passed on reference solution)
        self.assertTrue(proofs["proof_2_positive_check"]["passed"])
        self.assertEqual(proofs["proof_2_positive_check"]["actual"], "PASS")

        # Proof 3: Regression protection passed
        self.assertTrue(proofs["proof_3_regression_protection"]["passed"])
        self.assertEqual(proofs["proof_3_regression_protection"]["actual"], "PASS")

        # Proof 4: Bug traps caught
        self.assertTrue(proofs["proof_4_bug_trap_sensitivity"]["passed"])
        self.assertGreaterEqual(proofs["proof_4_bug_trap_sensitivity"]["mutants_killed"], 1)

        # Check that zip package was created
        self.assertTrue(os.path.exists(evidence["package_zip_path"]))

    def test_04_node_task_generation_and_evidence(self):
        repo_path = resolve_repo_path("sample_repo_node")
        result = TaskFactoryEngine.generate_task_packages(repo_path, task_count=1)
        self.assertEqual(len(result["tasks"]), 1)
        task = result["tasks"][0]
        self.assertEqual(task["task_id"], "TASK-JS-01")

        # Execute 4-proof evidence collection for Node.js
        evidence = EvidenceCollector.execute_and_collect_evidence(task, repo_path)
        self.assertEqual(evidence["overall_verdict"], "VERIFIED_SOLVABLE_AND_REGRESSION_SAFE")
        self.assertTrue(evidence["reversibility_confirmed"])

        proofs = evidence["proofs"]
        self.assertTrue(proofs["proof_1_negative_check"]["passed"])
        self.assertTrue(proofs["proof_2_positive_check"]["passed"])
        self.assertTrue(proofs["proof_3_regression_protection"]["passed"])
        self.assertTrue(proofs["proof_4_bug_trap_sensitivity"]["passed"])

if __name__ == "__main__":
    unittest.main()
