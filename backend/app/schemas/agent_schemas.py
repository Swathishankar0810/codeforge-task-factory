"""
Structured Pydantic Output Schemas for the 8 Specialized AI Agents
Ensures type-safe, validated JSON responses from each agent in the Task Factory.
"""
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field

# 1. Requirement Analyst Agent Output Schema
class ExtractedRequirement(BaseModel):
    id: str
    description: str
    is_functional: bool
    acceptance_criterion: str

class RequirementBlueprintSchema(BaseModel):
    task_title: str
    target_difficulty: str = Field(..., pattern="^(junior|mid-level|senior)$")
    core_learning_objectives: List[str]
    functional_requirements: List[ExtractedRequirement]
    non_functional_requirements: List[str]
    boundary_constraints: List[str]
    input_types: Dict[str, str]
    output_type: str
    expected_error_types: List[str]

# 2. Task Designer Agent Output Schema
class TaskDesignerSchema(BaseModel):
    title: str
    slug: str
    difficulty: str
    problem_statement_markdown: str
    starter_code: str
    learning_objectives: List[str]
    pedagogical_hints: List[str]
    evaluation_rubric: Dict[str, int] # e.g. {"correctness": 40, "edge_cases": 30, ...}
    tags: List[str]

# 3. Solution Architect Agent Output Schema (Dual Reference Solutions)
class ReferenceSolutionItem(BaseModel):
    variant_name: str # e.g. "Solution A (Idiomatic)" or "Solution B (Optimized)"
    approach_explanation: str
    code: str
    time_complexity: str # e.g. "O(n)"
    space_complexity: str # e.g. "O(1)"
    is_primary: bool

class SolutionArchitectSchema(BaseModel):
    task_slug: str
    reference_solutions: List[ReferenceSolutionItem] = Field(..., min_length=2)

# 4. Test Engineer Agent Output Schema (Visible + Hidden Edge Cases)
class TestCaseItem(BaseModel):
    test_name: str
    test_code: str
    category: str = Field(..., pattern="^(unit|boundary|edge_case|security|performance)$")
    is_hidden: bool
    weight: float = 1.0
    rationale: str

class TestEngineerSchema(BaseModel):
    task_slug: str
    visible_tests: List[TestCaseItem]
    hidden_tests: List[TestCaseItem]
    fixtures_and_helpers: Optional[str] = None

# 5. Bug-Injection Agent Output Schema (Mutation Testing / Bug Traps)
class BugTrapItem(BaseModel):
    name: str
    bug_type: str = Field(..., pattern="^(off_by_one|precision_error|missing_guard|inverted_logic|unhandled_exception|type_coercion)$")
    buggy_code: str
    expected_failure_reason: str
    intended_failing_test: str

class BugInjectionSchema(BaseModel):
    task_slug: str
    bug_traps: List[BugTrapItem] = Field(..., min_length=2)

# 6. Code Reviewer Agent Output Schema
class CodeReviewerSchema(BaseModel):
    clarity_score: float = Field(..., ge=0, le=10)
    maintainability_score: float = Field(..., ge=0, le=10)
    difficulty_calibrated: bool
    is_ambiguous: bool
    ambiguity_details: Optional[str] = None
    suggested_improvements: List[str]

# 7. Repair Agent Output Schema (Closed-Loop Correction)
class RepairAgentSchema(BaseModel):
    failure_cause_analysis: str
    target_component: str = Field(..., pattern="^(solution|test_suite|problem_spec)$")
    repaired_code_or_spec: str
    repair_explanation: str

# 8. Personalization Agent Output Schema
class PersonalizationSchema(BaseModel):
    learner_id: str
    diagnosed_weaknesses: List[str]
    recommended_task_slug: str
    pedagogical_justification: str
    recommended_difficulty: str
    estimated_time_minutes: int
