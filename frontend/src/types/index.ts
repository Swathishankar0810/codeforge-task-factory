export interface Task {
  id: string;
  title: string;
  slug: string;
  difficulty: 'junior' | 'mid-level' | 'senior';
  language: string;
  description: string;
  starter_code: string;
  learning_objectives: string[];
  tags: string[];
  evaluation_rubric: Record<string, number>;
  hints: string[];
  quality_score: number;
  validation_status: 'pending' | 'passed' | 'rejected' | 'repaired';
  is_published: boolean;
  visible_tests: TestCase[];
  solutions: ReferenceSolution[];
  bug_traps: BugTrap[];
  created_at: string;
}

export interface TestCase {
  id: string;
  test_name: string;
  test_code: string;
  category: 'unit' | 'boundary' | 'edge_case' | 'security';
  is_hidden: boolean;
  weight: number;
}

export interface ReferenceSolution {
  id: string;
  variant_name: string;
  code: string;
  approach_explanation: string;
  time_complexity: string;
  space_complexity: string;
  is_primary: boolean;
}

export interface BugTrap {
  id: string;
  name: string;
  bug_type: string;
  expected_failure_reason: string;
  detected: boolean;
  detection_details?: Record<string, any>;
}

export interface SubmissionResult {
  test_name: string;
  passed: boolean;
  error?: string;
  duration_ms: number;
}

export interface FeedbackReport {
  overall_score: number;
  correctness_summary: string;
  time_complexity_analysis?: string;
  edge_cases_failed: string[];
  code_smells_detected: string[];
  security_concerns: string[];
  conceptual_gaps: string[];
  improvement_recommendation?: string;
}

export interface SkillProfile {
  user_id: string;
  username: string;
  full_name?: string;
  skill_matrix: Record<string, number>;
  total_attempted: number;
  total_passed: number;
  recurring_error_patterns: string[];
  recommended_difficulty: string;
}
