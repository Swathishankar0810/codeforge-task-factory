"""
Bug-Trap Mutation Testing Service
Executes injected buggy implementations against the test suite to evaluate test suite strength.
A test suite is considered strong only if it detects at least 80% of injected bug traps.
"""
from typing import List, Dict, Any, Tuple
from app.services.sandbox import SandboxRunner

class BugTrapEvaluator:
    @classmethod
    def evaluate_bug_traps(
        cls,
        bug_traps: List[Dict[str, Any]],
        test_code: str,
        language: str = "python"
    ) -> Tuple[float, List[Dict[str, Any]]]:
        """
        Runs each bug trap against the test code.
        A bug trap is DETECTED if the test suite FAILS on it.
        Returns:
            detection_rate: float (0.0 to 1.0)
            detailed_results: List of dicts detailing each trap's status
        """
        if not bug_traps:
            return 1.0, []

        caught_count = 0
        detailed_results = []

        for trap in bug_traps:
            name = trap.get("name", "unnamed_trap")
            buggy_code = trap.get("buggy_code", "")
            expected_reason = trap.get("expected_failure_reason", "")

            # Run buggy code against tests in target language sandbox
            res = SandboxRunner.run_code(buggy_code, test_code, language=language, timeout_seconds=3)

            # In mutation testing: The mutant is "killed" (caught) if tests fail!
            is_caught = not res.all_passed

            if is_caught:
                caught_count += 1

            failed_test_names = [r.test_name for r in res.results if not r.passed]

            detailed_results.append({
                "trap_name": name,
                "bug_type": trap.get("bug_type", "unknown"),
                "detected": is_caught,
                "expected_failure_reason": expected_reason,
                "failed_tests_triggered": failed_test_names,
                "execution_stdout": res.stdout[:200] if res.stdout else "",
                "execution_stderr": res.stderr[:200] if res.stderr else ""
            })

        detection_rate = round(caught_count / len(bug_traps), 2)
        return detection_rate, detailed_results
