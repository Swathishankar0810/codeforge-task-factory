"""
Adaptive Personalization & Skill Profiling Service
Tracks multidimensional learner mastery, identifies recurring failure patterns,
and dynamically recommends targeted follow-up tasks.
"""
from typing import Dict, List, Any, Optional

class PersonalizationEngine:
    @classmethod
    def update_profile_from_submission(
        cls,
        current_matrix: Dict[str, float],
        recurring_patterns: List[str],
        grading_feedback: Dict[str, Any]
    ) -> Tuple_Profile if "Tuple_Profile" in dir() else Dict[str, Any]:
        """
        Updates skill scores based on test results and feedback.
        """
        matrix = dict(current_matrix)
        patterns = list(recurring_patterns)
        gaps = grading_feedback.get("conceptual_gaps", [])
        overall_score = grading_feedback.get("overall_score", 0.0)

        # Delta calculation based on score
        if overall_score >= 90.0:
            matrix["python_proficiency"] = min(100.0, matrix.get("python_proficiency", 50.0) + 4.0)
            matrix["debugging"] = min(100.0, matrix.get("debugging", 45.0) + 5.0)
            matrix["testing"] = min(100.0, matrix.get("testing", 40.0) + 5.0)
            matrix["edge_case_handling"] = min(100.0, matrix.get("edge_case_handling", 30.0) + 6.0)
        else:
            # Penalize specific gaps and record recurring patterns
            for gap in gaps:
                gap_lower = gap.lower()
                if "precision" in gap_lower or "rounding" in gap_lower:
                    matrix["edge_case_handling"] = max(10.0, matrix.get("edge_case_handling", 30.0) - 3.0)
                    if "floating_point_rounding" not in patterns:
                        patterns.append("floating_point_rounding")
                elif "boundary" in gap_lower or "negative" in gap_lower:
                    matrix["debugging"] = max(10.0, matrix.get("debugging", 45.0) - 3.0)
                    if "boundary_validation_missing" not in patterns:
                        patterns.append("boundary_validation_missing")
                elif "password" in gap_lower or "regex" in gap_lower:
                    matrix["security"] = max(10.0, matrix.get("security", 35.0) - 3.0)
                    if "weak_input_validation" not in patterns:
                        patterns.append("weak_input_validation")

        # Determine recommended difficulty
        avg_score = (matrix.get("python_proficiency", 50) + matrix.get("debugging", 45) + matrix.get("edge_case_handling", 30)) / 3.0
        if avg_score > 75:
            difficulty = "senior"
        elif avg_score > 50:
            difficulty = "mid-level"
        else:
            difficulty = "junior"

        return {
            "skill_matrix": matrix,
            "recurring_error_patterns": patterns,
            "recommended_difficulty": difficulty
        }

    @classmethod
    def recommend_next_task(
        cls,
        learner_id: str,
        profile_data: Dict[str, Any],
        available_tasks: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Analyzes learner's recurring weaknesses and picks the most suitable task.
        """
        patterns = profile_data.get("recurring_error_patterns", [])
        recommended_difficulty = profile_data.get("recommended_difficulty", "junior")

        # If learner struggled with floating point or boundary errors, recommend input validation
        if "floating_point_rounding" in patterns or "boundary_validation_missing" in patterns:
            # Match user registration validation or discount refactor
            target_slug = "user-service-input-validation"
            reason = "Recommended because your previous attempt struggled with boundary conditions and decimal handling. This task reinforces defensive input validation."
            weaknesses = ["boundary_validation", "regex_matching", "defensive_guards"]
        else:
            target_slug = "refactor-duplicated-discount-engine"
            reason = "Recommended to advance your clean code refactoring and architecture design skills."
            weaknesses = ["code_duplication", "configuration_driven_design"]

        # Find matching task in available list
        selected_task = None
        for t in available_tasks:
            if t.get("slug") == target_slug:
                selected_task = t
                break

        if not selected_task and available_tasks:
            selected_task = available_tasks[0]

        return {
            "learner_id": learner_id,
            "recommended_task": selected_task,
            "personalization_reason": reason,
            "targeted_weaknesses": weaknesses,
            "estimated_difficulty": recommended_difficulty
        }
