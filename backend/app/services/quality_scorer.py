"""
Task Quality Scorer Service (0-100 Score Breakdown)
Implements transparent scoring across all 7 non-negotiable dimensions.
"""
from typing import Dict, List, Any
from app.core.config import settings
from app.schemas import QualityMetricsOut

class TaskQualityScorer:
    """
    Computes transparent quality scores across 7 non-negotiable dimensions:
    1. Reference-solution consistency: 20 pts
    2. Hidden-test fault-detection rate: 25 pts (requires >= 80%)
    3. Edge-case coverage: 15 pts
    4. Requirement clarity: 10 pts
    5. Code-quality & maintainability: 10 pts
    6. Difficulty calibration: 10 pts
    7. Security & sandbox safety: 10 pts
    """

    @classmethod
    def calculate_score(
        cls,
        ref_solution_consistency_pass: bool,
        bug_trap_detection_rate: float,
        edge_case_pass_rate: float,
        has_clear_requirements: bool = True,
        code_quality_good: bool = True,
        difficulty_calibrated: bool = True,
        security_safe: bool = True
    ) -> QualityMetricsOut:
        audit_reasons = []

        # 1. Reference-solution consistency (20 pts)
        if ref_solution_consistency_pass:
            ref_score = 20.0
            audit_reasons.append("✓ Reference solutions (Sol A and Sol B) agree on 100% of test outcomes.")
        else:
            ref_score = 0.0
            audit_reasons.append("✗ Reference solutions disagreed or failed test suite.")

        # 2. Hidden-test fault-detection rate (25 pts)
        # Target: >= 80% detection
        fault_score = round(bug_trap_detection_rate * 25.0, 1)
        if bug_trap_detection_rate >= settings.MIN_BUG_TRAP_DETECTION_RATE:
            audit_reasons.append(f"✓ Bug-trap mutation detection rate is {int(bug_trap_detection_rate*100)}% (>= 80% threshold).")
        else:
            audit_reasons.append(f"✗ Bug-trap detection rate {int(bug_trap_detection_rate*100)}% below required 80%.")

        # 3. Edge-case coverage (15 pts)
        edge_score = round(edge_case_pass_rate * 15.0, 1)
        if edge_case_pass_rate >= 0.8:
            audit_reasons.append("✓ Edge-case coverage encompasses boundary values, nulls/zeros, and types.")
        else:
            audit_reasons.append("! Edge-case coverage has potential blind spots.")

        # 4. Requirement clarity (10 pts)
        clarity_score = 10.0 if has_clear_requirements else 5.0
        if has_clear_requirements:
            audit_reasons.append("✓ Problem statement contains explicit inputs, outputs, error conditions, and examples.")

        # 5. Code quality & maintainability (10 pts)
        quality_score = 10.0 if code_quality_good else 6.0
        if code_quality_good:
            audit_reasons.append("✓ Starter code adheres to clean code practices with PEP-8 formatting and type hints.")

        # 6. Difficulty calibration (10 pts)
        diff_score = 10.0 if difficulty_calibrated else 6.0
        if difficulty_calibrated:
            audit_reasons.append("✓ Task difficulty and estimated completion time are properly calibrated.")

        # 7. Security and sandbox safety (10 pts)
        sec_score = 10.0 if security_safe else 0.0
        if security_safe:
            audit_reasons.append("✓ AST security analysis passed: zero forbidden imports or dangerous builtins.")
        else:
            audit_reasons.append("✗ Security risk detected in solution or tests.")

        total = round(ref_score + fault_score + edge_score + clarity_score + quality_score + diff_score + sec_score, 1)

        # Non-negotiable pass criteria:
        # 1. Total score >= 80.0
        # 2. Ref solution consistency MUST pass 100%
        # 3. Bug trap detection MUST be >= 80%
        # 4. Security MUST pass
        passed_validation = (
            total >= settings.MIN_QUALITY_SCORE_TO_PUBLISH and
            ref_solution_consistency_pass and
            bug_trap_detection_rate >= settings.MIN_BUG_TRAP_DETECTION_RATE and
            security_safe
        )

        return QualityMetricsOut(
            ref_solution_consistency_score=ref_score,
            hidden_test_fault_detection_score=fault_score,
            edge_case_coverage_score=edge_score,
            requirement_clarity_score=clarity_score,
            code_quality_score=quality_score,
            difficulty_calibration_score=diff_score,
            security_safety_score=sec_score,
            total_quality_score=total,
            passed_validation=passed_validation,
            audit_reasons=audit_reasons
        )
