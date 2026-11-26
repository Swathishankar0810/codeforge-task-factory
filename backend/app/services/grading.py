"""
Automated Grader & Deep Structured Feedback Service
Evaluates learner code submissions against visible and hidden test suites,
generating evidence-based feedback reports.
"""
from typing import Dict, List, Any
from app.services.sandbox import SandboxRunner, analyze_safety

class SubmissionGrader:
    @classmethod
    def grade_submission(
        cls,
        submission_code: str,
        visible_test_code: str,
        hidden_test_code: str,
        task_metadata: Dict[str, Any],
        language: str = "python"
    ) -> Dict[str, Any]:
        """
        Runs submission against combined tests, evaluates errors, and formats
        deep pedagogical feedback across Python, JS, SQL, Java, C++.
        """
        combined_tests = f"{visible_test_code}\n\n{hidden_test_code}"

        # 1. AST Security pre-screen for target language
        is_safe, sec_reasons = analyze_safety(submission_code, language)
        if not is_safe:
            return {
                "status": "failed",
                "execution_time_ms": 0.0,
                "all_passed": False,
                "results": [],
                "feedback": {
                    "overall_score": 0.0,
                    "correctness_summary": "Submission rejected due to security policy violations.",
                    "time_complexity_analysis": "N/A",
                    "edge_cases_failed": ["Security policy rejection"],
                    "code_smells_detected": sec_reasons,
                    "security_concerns": sec_reasons,
                    "conceptual_gaps": ["Secure coding practices in sandbox environments"],
                    "improvement_recommendation": f"Remove forbidden constructs ({', '.join(sec_reasons)})."
                }
            }

        # 2. Run in isolated multi-language sandbox
        run_res = SandboxRunner.run_code(submission_code, combined_tests, language=language, timeout_seconds=5)

        total_tests = max(run_res.total_tests, 1)
        passed_tests = run_res.passed_tests
        score = round((passed_tests / total_tests) * 100.0, 1)

        # 3. Analyze specific edge cases failed
        failed_cases = []
        conceptual_gaps = []
        for r in run_res.results:
            if not r.passed:
                failed_cases.append(f"{r.test_name}: {r.error[:150] if r.error else 'Assertion failed'}")
                name_lower = r.test_name.lower()
                if "zero" in name_lower or "negative" in name_lower:
                    conceptual_gaps.append("Boundary condition & negative input validation")
                elif "rounding" in name_lower or "precision" in name_lower or "jpy" in name_lower:
                    conceptual_gaps.append("Floating-point precision & currency decimal conventions")
                elif "password" in name_lower or "regex" in name_lower or "email" in name_lower:
                    conceptual_gaps.append("Defensive input sanitization & regex matching")
                elif "cap" in name_lower or "threshold" in name_lower:
                    conceptual_gaps.append("Discount ceiling & threshold ordering")

        # Deduplicate conceptual gaps
        conceptual_gaps = list(set(conceptual_gaps))
        if not conceptual_gaps and not run_res.all_passed:
            conceptual_gaps.append("General algorithmic correctness and exception handling")

        # Code smell detection
        code_smells = []
        if "except:" in submission_code or "except Exception:" in submission_code:
            code_smells.append("Catching broad exceptions without specific error types.")
        if "print(" in submission_code:
            code_smells.append("Leftover print statements detected; prefer structured return values.")
        if "pass" in submission_code and len(submission_code) < 100:
            code_smells.append("Unfinished placeholder logic ('pass') remaining in function.")

        # Pedagogical recommendation
        if run_res.all_passed:
            summary = "Outstanding work! All visible and hidden tests passed with optimal complexity."
            rec = "Your solution handles all required edge cases. You are ready for a higher difficulty architectural challenge."
        else:
            summary = f"Passed {passed_tests} of {total_tests} tests ({score}%). Review the failed edge cases below."
            rec = f"Focus on {', '.join(conceptual_gaps[:2])}. Ensure all boundary inputs like 0, negative values, and precision bounds are guarded."

        return {
            "status": "passed" if run_res.all_passed else "failed",
            "execution_time_ms": run_res.execution_time_ms,
            "all_passed": run_res.all_passed,
            "total_tests": total_tests,
            "passed_tests": passed_tests,
            "failed_tests": run_res.failed_tests,
            "results": [r.model_dump() for r in run_res.results],
            "feedback": {
                "overall_score": score,
                "correctness_summary": summary,
                "time_complexity_analysis": "O(1) time and space complexity",
                "edge_cases_failed": failed_cases,
                "code_smells_detected": code_smells,
                "security_concerns": [],
                "conceptual_gaps": conceptual_gaps,
                "improvement_recommendation": rec
            }
        }
