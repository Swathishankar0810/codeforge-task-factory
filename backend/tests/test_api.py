"""
End-to-End API Integration Tests for CodeForge
"""
import unittest
from fastapi.testclient import TestClient
from app.main import app
from app.seed_data import init_db

class TestCodeForgeAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_db()
        cls.client = TestClient(app)

    def test_01_root_and_health(self):
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        self.assertTrue("CodeForge" in res.text)

        res_health = self.client.get("/health")
        self.assertEqual(res_health.status_code, 200)
        self.assertEqual(res_health.json()["status"], "healthy")

    def test_02_login_and_auth(self):
        res = self.client.post("/api/v1/auth/login", json={
            "username": "learner_alex",
            "password": "Learner123!"
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn("access_token", data)
        self.assertEqual(data["user"]["username"], "learner_alex")

    def test_03_repository_scan_and_opportunities(self):
        res = self.client.post("/api/v1/repositories/scan", json={
            "url_or_path": "sample_repo",
            "name": "sample_ecommerce_test"
        })
        self.assertEqual(res.status_code, 200)
        repo_data = res.json()
        self.assertIn("analysis_summary", repo_data)
        opps = repo_data["analysis_summary"].get("opportunities", [])
        self.assertGreaterEqual(len(opps), 3)

    def test_04_list_tasks_and_verification(self):
        res = self.client.get("/api/v1/tasks")
        self.assertEqual(res.status_code, 200)
        tasks = res.json()
        self.assertGreaterEqual(len(tasks), 3)

        first_task = tasks[0]
        self.assertTrue(first_task["is_published"])
        self.assertGreaterEqual(first_task["quality_score"], 80.0)

        # Check verification report
        res_v = self.client.get(f"/api/v1/tasks/{first_task['id']}/verification")
        self.assertEqual(res_v.status_code, 200)
        v_data = res_v.json()
        self.assertEqual(v_data["validation_status"], "passed")
        self.assertGreaterEqual(v_data["bug_trap_detection_rate"], 0.80)

    def test_05_learner_submission_and_feedback(self):
        # 1. Fetch Currency conversion task
        res_task = self.client.get("/api/v1/tasks/fix-currency-conversion-precision")
        self.assertEqual(res_task.status_code, 200)
        task = res_task.json()

        # 2. Submit deliberately incorrect solution (fails rounding and zero amount)
        wrong_solution = """
def convert_currency(amount: float, from_curr: str, to_curr: str) -> float:
    # Intentionally buggy: no rounding, no zero check
    return amount * 0.85
"""
        res_sub = self.client.post("/api/v1/submissions", json={
            "task_id": task["id"],
            "code": wrong_solution
        })
        self.assertEqual(res_sub.status_code, 200)
        sub_data = res_sub.json()
        self.assertFalse(sub_data["all_passed"])
        self.assertLess(sub_data["overall_score"], 100.0)
        self.assertIn("feedback", sub_data)
        self.assertIn("conceptual_gaps", sub_data["feedback"])
        self.assertIn("next_recommendation", sub_data)

        # 3. Submit correct solution
        correct_solution = task["solutions"][0]["code"]
        res_correct = self.client.post("/api/v1/submissions", json={
            "task_id": task["id"],
            "code": correct_solution
        })
        self.assertEqual(res_correct.status_code, 200)
        correct_data = res_correct.json()
        self.assertTrue(correct_data["all_passed"])
        self.assertEqual(correct_data["overall_score"], 100.0)

    def test_06_admin_quality_dashboard(self):
        res = self.client.get("/api/v1/admin/quality-dashboard")
        self.assertEqual(res.status_code, 200)
        dash = res.json()
        self.assertIn("summary", dash)
        self.assertGreaterEqual(dash["summary"]["tasks_published"], 3)
        self.assertGreaterEqual(dash["summary"]["bug_trap_detection_rate_percent"], 80.0)
        self.assertGreaterEqual(len(dash["tasks"]), 3)

    def test_07_factory_endpoints(self):
        # 1. List factory repos
        res_repos = self.client.get("/api/v1/factory/repos")
        self.assertEqual(res_repos.status_code, 200)
        repos = res_repos.json()["repositories"]
        self.assertGreaterEqual(len(repos), 2)

        # 2. Inspect repo
        res_insp = self.client.post("/api/v1/factory/inspect", json={"repo_path": "sample_repo"})
        self.assertEqual(res_insp.status_code, 200)
        env = res_insp.json()["environment"]
        self.assertEqual(env["language"], "python")
        self.assertTrue(env["baseline_test_passed"])

        # 3. Generate tasks
        res_gen = self.client.post("/api/v1/factory/generate-tasks", json={"repo_path": "sample_repo", "task_count": 1})
        self.assertEqual(res_gen.status_code, 200)
        tasks = res_gen.json()["tasks"]
        self.assertEqual(len(tasks), 1)

        # 4. Validate task (4-proof evidence collection)
        res_val = self.client.post("/api/v1/factory/validate-task", json={
            "repo_path": "sample_repo",
            "task": tasks[0]
        })
        self.assertEqual(res_val.status_code, 200)
        ev = res_val.json()["evidence"]
        self.assertEqual(ev["overall_verdict"], "VERIFIED_SOLVABLE_AND_REGRESSION_SAFE")
        self.assertTrue(ev["reversibility_confirmed"])
        self.assertTrue(ev["proofs"]["proof_1_negative_check"]["passed"])
        self.assertTrue(ev["proofs"]["proof_2_positive_check"]["passed"])
        self.assertTrue(ev["proofs"]["proof_3_regression_protection"]["passed"])
        self.assertTrue(ev["proofs"]["proof_4_bug_trap_sensitivity"]["passed"])

        # 5. Download package zip
        res_dl = self.client.get(f"/api/v1/factory/download-package/{tasks[0]['task_id']}?repo_path=sample_repo")
        self.assertEqual(res_dl.status_code, 200)
        self.assertEqual(res_dl.headers["content-type"], "application/zip")

if __name__ == "__main__":
    unittest.main()
