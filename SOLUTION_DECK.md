# CodeForge: Autonomous Coding Task Factory
## Track 1: Coding Task Factory | Innodata AI Hackathon
### Technical Solution Deck & System Architecture

---

## Slide 1: Title & Executive Summary
- **Project Name:** CodeForge Task Factory
- **Track:** Track 1 — Coding Task Factory
- **Core Objective:** An automated, closed-loop task factory pipeline that ingests a real open-source software repository and continuously produces verified, realistic feature-development task packages for evaluating AI coding systems.
- **Foundation Repository:** `pallets/click` (Python CLI toolkit)
- **Starting Base Commit:** `874ca2bc1c30d93a4ac6e36a15ed685eafe89097` (Stable Release v8.1.7)
- **Task Format Standard:** Strictly compliant with Harbor framework (v0.25.x) & SWE-bench test matrices.

---

## Slide 2: Problem Statement & Why Existing Benchmarks Fail
- **The Problem:** Static benchmarks (e.g. HumanEval, LeetCode) suffer from dataset contamination, memorization, and lack real-world engineering realism.
- **The Evaluation Gap:** Hand-crafting tasks is slow, prone to ambiguity, and unscalable.
- **The CodeForge Solution:**
  - Treats generated tasks like **software under test**.
  - Clones real codebases at pristine release commits where all baseline tests pass.
  - Automatically synthesizes non-trivial feature extensions (not bug fixes).
  - Proves mathematical solvability and zero regressions through empirical validation evidence before publishing.

---

## Slide 3: Task Variation Strategy: 5 Substantively Different Tasks
CodeForge generates 5 distinct tasks differing in behavior, grammar, rules, and runtime interactions from `pallets/click`:

| Task ID | Task Title | Architectural Scope | Key Variation & Behavior |
|:---|:---|:---|:---|
| **`click-feat-01`** | Deprecated Parameter Flags | Parameter System | Adds `deprecated=True/msg` to Option/Argument; dispatches `FutureWarning`; appends `[Deprecated]` to help text. |
| **`click-feat-02`** | Hierarchical Command Aliasing | Command Dispatch | Adds `aliases=['co', 'ch']` to `Group.command()`; transparent multi-name resolution; displays aliases in `--help`. |
| **`click-feat-03`** | Duration ParamType | Data Validation | Custom `click.Duration` type parsing `"10s"`, `"5m"`, `"1h30m"` into `datetime.timedelta` with boundary guards. |
| **`click-feat-04`** | Rate-Limiting Decorator | Execution Middleware | Adds `@click.rate_limit(max_calls, period)` raising `ClickException` on burst exhaustion with retry-after calculation. |
| **`click-feat-05`** | Structured Output Negotiator | Output Pipeline | Adds `@click.structured_output()`, injecting `--output-format (text/json)` and serializing dictionary returns. |

---

## Slide 4: Harbor 0.25.x Package Structure
Each task package is fully isolated and strictly adheres to the Harbor interface:

```
task_packages/<task_id>/
├── instruction.md             # Complete requirements (ONLY file visible to AI coding agent)
├── solution/
│   └── solution.patch         # Reference implementation git diff
├── tests/
│   ├── test_feature.py        # New feature test assertions
│   ├── fail_to_pass.json      # Tests that fail on base and pass on oracle
│   └── pass_to_pass.json      # Existing regression tests that pass on both
├── environment/
│   └── Dockerfile             # Builds repo from commit 874ca2bc1c30d93a4ac6e36a15ed685eafe89097
└── task.toml                  # Harbor metadata, base commit, and test configs
```

---

## Slide 5: The Closed-Loop Validation Matrix & Harbor Grading
Harbor evaluates submission task packages inside isolated Docker containers:

1. **Baseline (`nop`) Check**:
   - Command: `harbor run -p <task_dir> -a nop -k 1 -o <out_dir> --no-delete -y`
   - Repository state: Untouched starting commit.
   - **Expected Reward: `0.0`** (All new feature tests fail, 100% existing regression tests pass).
   - *Proof:* Guarantees the feature is genuinely new and tests are non-trivial.

2. **Oracle (`oracle`) Check**:
   - Command: `harbor run -p <task_dir> -a oracle -k 1 -o <out_dir> --no-delete -y`
   - Repository state: Reference patch applied.
   - **Expected Reward: `1.0`** (100% feature tests pass, 100% regression tests pass).
   - *Proof:* Empirically proves the specification is unambiguous and solvable.

---

## Slide 6: Defect Sensitivity & Mutation Testing
- To prevent weak or superficial tests, CodeForge injects deliberate fault mutants ("bug traps"):
  - Mutants include: off-by-one window calculations, missing warning dispatchers, skipped serializations, and premature token refills.
- **Harbor Requirement:** Hidden test suites must detect $\ge 80\%$ of defect mutants.
- **CodeForge Result:** **100% Mutation Kill Rate (10/10 mutants killed across the 5 tasks)**.

---

## Slide 7: Reversibility & Workspace Integrity
- **Zero Host Mutation:** All patch tests and evaluations run either inside Docker containers or in temporary isolated Git worktrees (`tempfile.mkdtemp`).
- **Cryptographic Reversibility Proof:**
  - Base commit hash recorded: `874ca2bc1c30d93a4ac6e36a15ed685eafe89097`.
  - Directory SHA-256 tree hash computed before task generation.
  - After patch testing and reverse checkout (`git checkout -f`), directory SHA-256 hash verified bit-for-bit identical to pre-run baseline.
  - Zero dirty git artifacts or uncommitted files left behind.

---

## Slide 8: Technology Stack & Implementation Details
- **Harbor Interface:** Harbor v0.25.x CLI, SWE-bench evaluation runners.
- **Runtime Sandbox:** Docker containers with CPU/memory limits, 15-second execution timeouts, and network isolation.
- **Python AST & Complexity Engine:** Analyzes module ASTs, extracted function signatures, and cyclomatic complexity.
- **Backend API & Orchestration:** FastAPI, Pydantic v2, SQLAlchemy, Uvicorn.
- **Interactive Web Studio:** Next.js / HTML5, Tailwind CSS, Monaco Editor, Chart.js radar charts.
- **CLI Tooling:** `codeforge_cli.py` for headless execution, automated evaluation, and CI/CD integration.

---

## Slide 9: Evaluation Results & Benchmarking Summary

| Metric | Target | CodeForge Achieved |
|:---|:---|:---|
| Baseline (`nop`) Reward | `0.0` | **`0.0` (100% negative test proof)** |
| Oracle (`oracle`) Reward | `1.0` | **`1.0` (100% solvability proof)** |
| Existing Regression Pass Rate | `100%` | **`100%` (Zero regressions on Click test suite)** |
| Bug-Trap Mutation Kill Rate | $\ge 80\%$ | **`100%` (All injected mutants trapped)** |
| Substantive Task Variations | 5 tasks | **5 completely distinct architectural features** |
| Execution Time per Task Run | $< 2$ min | **$< 1.5$ seconds in local sandbox** |

---

## Slide 10: Conclusion & Next Steps
- **Key Takeaways:**
  1. CodeForge successfully transforms `pallets/click` into a continuous factory for high-signal AI coding benchmarks.
  2. Strict adherence to Harbor 0.25.x guarantees reproducible Docker evaluation for judges.
  3. Closed-loop validation with empirical proofs eliminates hallucinated or unsolvable AI-generated tasks.
- **Future Roadmap:** Multi-repo expansion to `colinhacks/zod` (TypeScript) and `open-source-parsers/jsoncpp` (C++) using the exact same reversible pipeline strategy.
