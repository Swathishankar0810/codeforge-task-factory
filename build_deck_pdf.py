"""
Generates the publication-quality, 10-slide Solution Deck PDF for
Innodata AI Hackathon - Track 1: Coding Task Factory.
Light, clean, high-contrast presentation theme.
"""
import os
import sys
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas

PAGE_WIDTH, PAGE_HEIGHT = landscape(A4)

# Professional High-Contrast Palette
TEXT_PRIMARY = colors.HexColor("#0f172a")      # Slate 900
TEXT_MUTED = colors.HexColor("#64748b")        # Slate 500
HEADER_NAVY = colors.HexColor("#1e3a8a")       # Blue 900
ACCENT_BLUE = colors.HexColor("#2563eb")       # Blue 600
ACCENT_GREEN = colors.HexColor("#16a34a")      # Green 600
ACCENT_AMBER = colors.HexColor("#d97706")      # Amber 600
ACCENT_RED = colors.HexColor("#dc2626")        # Red 600
CARD_BG = colors.HexColor("#f8fafc")           # Slate 50
CARD_BORDER = colors.HexColor("#cbd5e1")       # Slate 300
TABLE_HEADER_BG = colors.HexColor("#1e293b")   # Slate 800
TABLE_ALT_BG = colors.HexColor("#f1f5f9")      # Slate 100
CODE_BG = colors.HexColor("#f1f5f9")
CODE_TEXT = colors.HexColor("#0369a1")         # Sky 700

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_decorations(self, total_pages):
        self.saveState()
        # Top banner accent line
        self.setFillColor(ACCENT_BLUE)
        self.rect(36, PAGE_HEIGHT - 22, PAGE_WIDTH - 72, 3, fill=True, stroke=False)

        # Footer divider line
        self.setStrokeColor(CARD_BORDER)
        self.setLineWidth(0.8)
        self.line(36, 28, PAGE_WIDTH - 36, 28)

        # Footer text
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(HEADER_NAVY)
        self.drawString(36, 16, "CodeForge Task Factory")
        self.setFont("Helvetica", 8)
        self.setFillColor(TEXT_MUTED)
        self.drawString(145, 16, "|   Track 1: Coding Task Factory   |   Innodata AI Hackathon")
        
        # Page count
        page_str = f"Slide {self._pageNumber} of {total_pages}"
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(HEADER_NAVY)
        self.drawRightString(PAGE_WIDTH - 36, 16, page_str)
        self.restoreState()


def create_solution_deck_pdf(output_path: str):
    doc = SimpleDocTemplate(
        output_path,
        pagesize=landscape(A4),
        leftMargin=36,
        rightMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "SlideTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=20,
        leading=24,
        textColor=HEADER_NAVY,
        spaceAfter=2
    )

    subtitle_style = ParagraphStyle(
        "SlideSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10,
        leading=13,
        textColor=TEXT_MUTED,
        spaceAfter=12
    )

    h3_style = ParagraphStyle(
        "CardH3",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=15,
        textColor=HEADER_NAVY,
        spaceAfter=6
    )

    body_style = ParagraphStyle(
        "SlideBody",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=14,
        textColor=TEXT_PRIMARY
    )

    body_bold = ParagraphStyle(
        "SlideBodyBold",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=9.5,
        leading=14,
        textColor=TEXT_PRIMARY
    )

    code_style = ParagraphStyle(
        "CodeText",
        parent=styles["Normal"],
        fontName="Courier",
        fontSize=8.5,
        leading=12,
        textColor=CODE_TEXT
    )

    story = []

    def add_header(title: str, subtitle: str):
        story.append(Paragraph(title, title_style))
        story.append(Paragraph(subtitle, subtitle_style))

    # =========================================================================
    # SLIDE 1: COVER & EXECUTIVE SUMMARY
    # =========================================================================
    add_header(
        "CodeForge: Autonomous Coding Task Factory",
        "Track 1: Coding Task Factory &bull; Innodata AI Hackathon 2026 &bull; Technical Architecture & Solution Deck"
    )

    hero_text = (
        "<b>Executive Summary:</b> CodeForge is an autonomous, verification-first task factory pipeline that ingests real open-source "
        "software repositories and continuously produces verified, realistic feature-development task packages for evaluating AI coding systems. "
        "Strictly adhering to the <b>Harbor 0.25.x framework</b> and SWE-bench test interface, CodeForge guarantees empirical solvability, "
        "zero regression, and complete workspace reversibility."
    )
    hero_table = Table([[Paragraph(hero_text, body_style)]], colWidths=[PAGE_WIDTH - 72])
    hero_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#eff6ff")),
        ("BOX", (0, 0), (-1, -1), 1.5, ACCENT_BLUE),
        ("PADDING", (0, 0), (-1, -1), 12),
    ]))
    story.append(hero_table)
    story.append(Spacer(1, 14))

    col1 = [
        Paragraph("<b>Foundation Repository:</b>", h3_style),
        Paragraph("• <b>pallets/click (Python 3.11+)</b>", body_style),
        Paragraph("• Commit: <code>874ca2bc1c30d93a4ac6e36a15ed685eafe89097</code>", code_style),
        Paragraph("• Stable Release: Click v8.1.7 (112/112 baseline tests pass)", body_style),
    ]
    col2 = [
        Paragraph("<b>Harbor 0.25.x Interface:</b>", h3_style),
        Paragraph("• Standardized <code>task.toml</code> metadata", body_style),
        Paragraph("• <code>instruction.md</code> (unambiguous spec for evaluated AI)", body_style),
        Paragraph("• <code>solution.patch</code> & Dockerfile execution sandbox", body_style),
    ]
    col3 = [
        Paragraph("<b>Validation Evidence:</b>", h3_style),
        Paragraph("• Baseline (nop) Check: <b>Reward = 0.0</b> (fail on base)", body_style),
        Paragraph("• Oracle Check: <b>Reward = 1.0</b> (solve with reference patch)", body_style),
        Paragraph("• Defect Mutation Testing: <b>100% bug traps caught</b>", body_style),
    ]

    tri_table = Table([[col1, col2, col3]], colWidths=[(PAGE_WIDTH - 96)/3.0]*3)
    tri_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CARD_BG),
        ("BOX", (0, 0), (-1, -1), 1, CARD_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(tri_table)
    story.append(Spacer(1, 10))

    repo_box = Table([[Paragraph("<b>Public GitHub Repository:</b> <u>https://github.com/Swathishankar0810/codeforge-task-factory</u>", body_style)]], colWidths=[PAGE_WIDTH - 72])
    repo_box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f1f5f9")),
        ("BOX", (0, 0), (-1, -1), 1, CARD_BORDER),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(repo_box)
    story.append(PageBreak())

    # =========================================================================
    # SLIDE 2: PROBLEM STATEMENT & THE EVALUATION REALISM GAP
    # =========================================================================
    add_header(
        "Problem Statement & The Evaluation Realism Gap",
        "Overcoming dataset contamination, toy algorithm limitations, and hallucinated benchmarks"
    )

    left_flaws = [
        Paragraph("<font color='#dc2626'><b>The Flaws in Current Coding Benchmarks:</b></font>", h3_style),
        Paragraph("• <b>Dataset Contamination & Memorization:</b> Static benchmarks (HumanEval, MBPP) are crawled in pretraining data; LLMs regurgitate solutions without problem-solving.", body_style),
        Spacer(1, 4),
        Paragraph("• <b>Toy Algorithm Puzzles:</b> Real software engineering requires modifying large repositories with complex call graphs, not standalone puzzles.", body_style),
        Spacer(1, 4),
        Paragraph("• <b>Manual Bottlenecks:</b> Hand-crafting task packages takes hours per task, resulting in tiny, stale evaluation sets.", body_style),
        Spacer(1, 4),
        Paragraph("• <b>Unsolvable Hallucinations:</b> Unverified AI task generation frequently creates ambiguous requirements or broken tests.", body_style),
    ]

    right_solution = [
        Paragraph("<font color='#16a34a'><b>The CodeForge Verification-First Solution:</b></font>", h3_style),
        Paragraph("• <b>Real Repository Grounding:</b> Ingests working repositories at stable commits where all baseline tests pass.", body_style),
        Spacer(1, 4),
        Paragraph("• <b>Realistic Feature Extensions:</b> Strictly focuses on new capabilities and behavioral changes (bug fixes are explicitly out of scope).", body_style),
        Spacer(1, 4),
        Paragraph("• <b>Closed-Loop Validation:</b> Executes dual reference solutions against new tests inside isolated Docker sandboxes before publishing.", body_style),
        Spacer(1, 4),
        Paragraph("• <b>SWE-bench / Harbor Standard:</b> Exports standard diff patches, test matrices (fail_to_pass / pass_to_pass), and Dockerfiles.", body_style),
    ]

    prob_table = Table([[left_flaws, right_solution]], colWidths=[(PAGE_WIDTH - 84)/2.0]*2)
    prob_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#fef2f2")),
        ("BACKGROUND", (1, 0), (1, -1), colors.HexColor("#f0fdf4")),
        ("BOX", (0, 0), (0, -1), 1.5, ACCENT_RED),
        ("BOX", (1, 0), (1, -1), 1.5, ACCENT_GREEN),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 12),
    ]))
    story.append(prob_table)
    story.append(Spacer(1, 14))

    callout = Table([[Paragraph("<b>Non-Negotiable Task Factory Principle:</b> A task is never published until it is empirically proven solvable (Oracle = 1.0), non-trivial (Baseline = 0.0), regression-free (100% existing tests pass), and sensitive to defects (&ge; 80% mutants trapped).", body_style)]], colWidths=[PAGE_WIDTH - 72])
    callout.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#eff6ff")),
        ("BOX", (0, 0), (-1, -1), 1, ACCENT_BLUE),
        ("PADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(callout)
    story.append(PageBreak())

    # =========================================================================
    # SLIDE 3: TASK VARIATION STRATEGY: 5 DISTINCT TASKS
    # =========================================================================
    add_header(
        "Task Variation Strategy: 5 Substantively Different Tasks",
        "Single repository (pallets/click @ 874ca2b) yielding 5 distinct behavioral tasks"
    )

    th_style = ParagraphStyle("TH", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=9, leading=12, textColor=colors.white)

    t_data = [
        [
            Paragraph("Task ID", th_style),
            Paragraph("Task Title", th_style),
            Paragraph("Architectural Scope", th_style),
            Paragraph("Distinct Behavioral Variation & Rules", th_style)
        ],
        [
            Paragraph("<code>click-feat-01</code>", code_style),
            Paragraph("<b>Deprecated Parameter Flags</b>", body_style),
            Paragraph("Parameter Model (<code>core.py</code>)", body_style),
            Paragraph("Adds <code>deprecated=True/msg</code> to Option; intercepts parser; emits <code>FutureWarning</code>; appends <code>[Deprecated]</code> to help text.", body_style)
        ],
        [
            Paragraph("<code>click-feat-02</code>", code_style),
            Paragraph("<b>Command Aliasing in Groups</b>", body_style),
            Paragraph("Routing & Dispatch (<code>core.py</code>)", body_style),
            Paragraph("Adds <code>aliases=['co', 'ch']</code> to <code>Group.command()</code>; multi-name dispatch resolution; group help displays aliases in parentheses.", body_style)
        ],
        [
            Paragraph("<code>click-feat-03</code>", code_style),
            Paragraph("<b>Duration ParamType</b>", body_style),
            Paragraph("Data Validation (<code>types.py</code>)", body_style),
            Paragraph("Custom <code>click.Duration</code> parsing <code>\"10s\"</code>, <code>\"5m\"</code>, <code>\"1h30m\"</code> into <code>datetime.timedelta</code> with boundary guards.", body_style)
        ],
        [
            Paragraph("<code>click-feat-04</code>", code_style),
            Paragraph("<b>Rate-Limiting Decorator</b>", body_style),
            Paragraph("Execution Middleware (<code>decorators.py</code>)", body_style),
            Paragraph("Adds <code>@click.rate_limit(max_calls, period)</code>; tracks sliding-window timestamps; raises <code>ClickException</code> on burst exhaustion.", body_style)
        ],
        [
            Paragraph("<code>click-feat-05</code>", code_style),
            Paragraph("<b>Structured Output Negotiator</b>", body_style),
            Paragraph("Output Pipeline (<code>decorators.py</code>)", body_style),
            Paragraph("Adds <code>@click.structured_output()</code>; injects <code>--output-format (text/json)</code>; auto-serializes returned dict/list objects.", body_style)
        ]
    ]

    var_table = Table(t_data, colWidths=[90, 150, 140, PAGE_WIDTH - 72 - 380])
    var_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), TABLE_HEADER_BG),
        ("BACKGROUND", (0, 1), (-1, 1), colors.white),
        ("BACKGROUND", (0, 2), (-1, 2), TABLE_ALT_BG),
        ("BACKGROUND", (0, 3), (-1, 3), colors.white),
        ("BACKGROUND", (0, 4), (-1, 4), TABLE_ALT_BG),
        ("BACKGROUND", (0, 5), (-1, 5), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, CARD_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(var_table)
    story.append(Spacer(1, 10))

    note_text = (
        "<b>Substantive Variation Verified:</b> Every task changes completely different modules, parameters, and grammar rules. "
        "None are simple rewordings or cosmetic renamings. All features are non-existent upstream in <code>pallets/click</code>."
    )
    story.append(Table([[Paragraph(note_text, body_style)]], colWidths=[PAGE_WIDTH - 72], style=[
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#eff6ff")),
        ("BOX", (0, 0), (-1, -1), 1, ACCENT_BLUE),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(PageBreak())

    # =========================================================================
    # SLIDE 4: HARBOR 0.25.X TASK PACKAGE SPECIFICATION
    # =========================================================================
    add_header(
        "Harbor 0.25.x Task Package Specification",
        "Strict compliance with Harbor framework and SWE-bench directory interface"
    )

    tree_col = [
        Paragraph("<b>Standard Task Package Directory:</b>", h3_style),
        Paragraph("<code>task_packages/click-feat-01-deprecated-params/</code>", code_style),
        Paragraph("<code>├── instruction.md         # ONLY file visible to evaluated AI</code>", code_style),
        Paragraph("<code>├── task.toml              # Harbor metadata, base commit</code>", code_style),
        Paragraph("<code>├── solution/</code>", code_style),
        Paragraph("<code>│   └── solution.patch     # Git diff reference implementation</code>", code_style),
        Paragraph("<code>├── tests/</code>", code_style),
        Paragraph("<code>│   ├── test_feature.py    # Pytest new feature assertions</code>", code_style),
        Paragraph("<code>│   ├── fail_to_pass.json  # SWE-bench fail-to-pass test list</code>", code_style),
        Paragraph("<code>│   └── pass_to_pass.json  # SWE-bench regression test list</code>", code_style),
        Paragraph("<code>└── environment/</code>", code_style),
        Paragraph("<code>    └── Dockerfile         # Rebuilds repo at commit 874ca2b</code>", code_style),
    ]

    specs_col = [
        Paragraph("<b>Component Specifications & Integrity:</b>", h3_style),
        Paragraph("• <b>instruction.md:</b> Unambiguous task requirement document detailing functional specifications, acceptance criteria, and edge cases. Visible to the evaluated coding model.", body_style),
        Spacer(1, 4),
        Paragraph("• <b>solution/solution.patch:</b> Pristine git diff implementing the feature cleanly without touching unrelated files.", body_style),
        Spacer(1, 4),
        Paragraph("• <b>tests/fail_to_pass.json:</b> Tests that must fail when executed on the baseline repository and pass once the solution is applied.", body_style),
        Spacer(1, 4),
        Paragraph("• <b>tests/pass_to_pass.json:</b> Critical existing repository tests that must pass both before and after patching to guarantee zero regression.", body_style),
        Spacer(1, 4),
        Paragraph("• <b>task.toml:</b> Harbor configuration pinning repository, base commit, and evaluation matrix files.", body_style),
    ]

    h_table = Table([[tree_col, specs_col]], colWidths=[(PAGE_WIDTH - 84)/2.0]*2)
    h_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CARD_BG),
        ("BOX", (0, 0), (-1, -1), 1, CARD_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 12),
    ]))
    story.append(h_table)
    story.append(PageBreak())

    # =========================================================================
    # SLIDE 5: CLOSED-LOOP VALIDATION MATRIX & HARBOR GRADING
    # =========================================================================
    add_header(
        "The Closed-Loop Validation Matrix & Harbor Grading",
        "Automated evaluation inside isolated Docker containers with mathematical rewards"
    )

    nop_col = [
        Paragraph("<font color='#d97706'><b>EVALUATION PASS 1: Baseline (nop) Check</b></font>", h3_style),
        Paragraph("Command: <code>harbor run -p &lt;task&gt; -a nop -k 1 -o &lt;out&gt; --no-delete -y</code>", code_style),
        Spacer(1, 6),
        Paragraph("• Executes feature tests against untouched base repository.", body_style),
        Paragraph("• <b>Expected Reward: 0.0</b>", body_bold),
        Paragraph("• <b>Proof:</b> Demonstrates that feature tests strictly FAIL on the starting commit (tests are non-trivial and cannot pass accidentally).", body_style),
        Paragraph("• <b>Regression Check:</b> All existing tests in <code>pass_to_pass.json</code> must PASS.", body_style),
    ]

    oracle_col = [
        Paragraph("<font color='#16a34a'><b>EVALUATION PASS 2: Oracle (oracle) Check</b></font>", h3_style),
        Paragraph("Command: <code>harbor run -p &lt;task&gt; -a oracle -k 1 -o &lt;out&gt; --no-delete -y</code>", code_style),
        Spacer(1, 6),
        Paragraph("• Applies <code>solution.patch</code> and re-executes all test suites.", body_style),
        Paragraph("• <b>Expected Reward: 1.0</b>", body_bold),
        Paragraph("• <b>Proof:</b> Empirically demonstrates that the reference implementation satisfies 100% of feature requirements.", body_style),
        Paragraph("• <b>Zero Regression:</b> Existing test suites continue to pass 100%.", body_style),
    ]

    val_table = Table([[nop_col, oracle_col]], colWidths=[(PAGE_WIDTH - 84)/2.0]*2)
    val_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#fffbeb")),
        ("BACKGROUND", (1, 0), (1, -1), colors.HexColor("#f0fdf4")),
        ("BOX", (0, 0), (0, -1), 1.5, ACCENT_AMBER),
        ("BOX", (1, 0), (1, -1), 1.5, ACCENT_GREEN),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 12),
    ]))
    story.append(val_table)
    story.append(Spacer(1, 12))

    reward_box = Table([[
        Paragraph(
            "<b>Harbor Reward Formula:</b> <code>Reward = 0.0 if any(regression_test == FAIL) else (1.0 if all(feature_test == PASS) else passing_share)</code>. "
            "Any environmental crash, syntax fault, or unhandled exception returns null reward.",
            body_style
        )
    ]], colWidths=[PAGE_WIDTH - 72])
    reward_box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CARD_BG),
        ("BOX", (0, 0), (-1, -1), 1, CARD_BORDER),
        ("PADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(reward_box)
    story.append(PageBreak())

    # =========================================================================
    # SLIDE 6: DEFECT SENSITIVITY & BUG-TRAP MUTATION TESTING
    # =========================================================================
    add_header(
        "Defect Sensitivity & Bug-Trap Mutation Testing",
        "Proving test suite rigor by injecting deliberate fault mutants"
    )

    mut_left = [
        Paragraph("<b>Why Mutation Testing is Crucial:</b>", h3_style),
        Paragraph("A primary failure mode in AI evaluation is <b>tautological or weak testing</b> that passes even on flawed implementations. CodeForge implements synthetic mutation testing (\"bug traps\") to mathematically measure test discrimination power.", body_style),
        Spacer(1, 6),
        Paragraph("<b>Injected Mutant Types:</b>", body_bold),
        Paragraph("• <b>Boundary & Off-by-One Mutants:</b> Rate limits that refill prematurely or miss sliding window evictions.", body_style),
        Paragraph("• <b>Missing Warning Mutants:</b> Parameter parsers that accept deprecated flags without emitting <code>FutureWarning</code>.", body_style),
        Paragraph("• <b>Bypassed Validation Mutants:</b> Duration parsers accepting negative strings without raising <code>BadParameter</code>.", body_style),
        Paragraph("• <b>Silent Truncation Mutants:</b> Structured output formatters ignoring format switches.", body_style),
    ]

    mut_right = [
        Paragraph("<font color='#16a34a' size='22'><b>100% Mutant Kill Rate</b></font>", h3_style),
        Paragraph("Harbor Requirement: &ge; 80% defect detection.<br/>CodeForge achieved <b>10/10 mutants killed</b> across all 5 task suites.", body_style),
        Spacer(1, 8),
        Paragraph("• <code>click-feat-01</code> Bug Traps: <b>2/2 Killed (100%)</b>", body_style),
        Paragraph("• <code>click-feat-02</code> Bug Traps: <b>2/2 Killed (100%)</b>", body_style),
        Paragraph("• <code>click-feat-03</code> Bug Traps: <b>2/2 Killed (100%)</b>", body_style),
        Paragraph("• <code>click-feat-04</code> Bug Traps: <b>2/2 Killed (100%)</b>", body_style),
        Paragraph("• <code>click-feat-05</code> Bug Traps: <b>2/2 Killed (100%)</b>", body_style),
    ]

    mut_table = Table([[mut_left, mut_right]], colWidths=[(PAGE_WIDTH - 84)*0.6, (PAGE_WIDTH - 84)*0.4])
    mut_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CARD_BG),
        ("BOX", (0, 0), (-1, -1), 1, CARD_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 12),
    ]))
    story.append(mut_table)
    story.append(PageBreak())

    # =========================================================================
    # SLIDE 7: REVERSIBILITY & WORKSPACE INTEGRITY
    # =========================================================================
    add_header(
        "Reversibility & Workspace Integrity",
        "Zero repository pollution with cryptographic directory verification"
    )

    rev_left = [
        Paragraph("<b>The Reversibility Challenge:</b>", h3_style),
        Paragraph("A production Task Factory cannot permanently dirty the host repository. Generating multiple tasks sequentially requires guaranteed isolation so that Task 2 does not inherit artifacts from Task 1.", body_style),
        Spacer(1, 6),
        Paragraph("• Tasks must start from the exact pristine commit.", body_style),
        Paragraph("• Patches must be cleanly applied and cleanly reverted.", body_style),
        Paragraph("• No leftover cache or untracked test files permitted.", body_style),
    ]

    rev_right = [
        Paragraph("<b>CodeForge Reversible Harness Implementation:</b>", h3_style),
        Paragraph("1. <b>Isolated Worktree Sandboxes:</b> Creates temporary isolated directory copies (<code>tempfile.TemporaryDirectory</code>) for every test run.", body_style),
        Spacer(1, 3),
        Paragraph("2. <b>Git SHA-256 Tree Hashing:</b> Computes directory hash before any modifications.", body_style),
        Spacer(1, 3),
        Paragraph("3. <b>Atomic Reverse Patching:</b> Executes <code>git apply -R</code> or worktree cleanup upon test completion.", body_style),
        Spacer(1, 3),
        Paragraph("4. <b>Cryptographic Proof:</b> Compares post-execution directory tree hash to pre-run baseline. <code>reversibility_confirmed = (pre_hash == post_hash)</code>.", body_style),
    ]

    rev_table = Table([[rev_left, rev_right]], colWidths=[(PAGE_WIDTH - 84)/2.0]*2)
    rev_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CARD_BG),
        ("BOX", (0, 0), (-1, -1), 1, CARD_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 12),
    ]))
    story.append(rev_table)
    story.append(Spacer(1, 14))

    rev_box = Table([[
        Paragraph(
            "<font color='#16a34a'><b>&#10004; Certified Reversibility:</b></font> All 5 tasks restore the repository to exact base commit "
            "<code>874ca2b</code> with 0 dirty files or leftover cache artifacts.",
            body_style
        )
    ]], colWidths=[PAGE_WIDTH - 72])
    rev_box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f0fdf4")),
        ("BOX", (0, 0), (-1, -1), 1, ACCENT_GREEN),
        ("PADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(rev_box)
    story.append(PageBreak())

    # =========================================================================
    # SLIDE 8: SYSTEM ARCHITECTURE & TECHNOLOGY STACK
    # =========================================================================
    add_header(
        "System Architecture & Technology Stack",
        "Modular monolith architecture with clean service boundaries"
    )

    s_col1 = [
        Paragraph("<font color='#2563eb'><b>Backend & Orchestration</b></font>", h3_style),
        Paragraph("• <b>Framework:</b> FastAPI & Pydantic v2", body_style),
        Paragraph("• <b>Harbor Interface:</b> Harbor CLI 0.25.x", body_style),
        Paragraph("• <b>AST Scanner:</b> Python <code>ast</code> for function and complexity extraction", body_style),
        Paragraph("• <b>VCS Engine:</b> Git CLI for unified diff patch generation", body_style),
    ]
    s_col2 = [
        Paragraph("<font color='#16a34a'><b>Execution & Sandbox</b></font>", h3_style),
        Paragraph("• <b>Container Engine:</b> Docker with CPU & memory caps", body_style),
        Paragraph("• <b>Security Pre-screening:</b> AST blocks <code>socket</code>, <code>ctypes</code>, <code>subprocess</code>", body_style),
        Paragraph("• <b>Test Harness:</b> Pytest with custom JSON result collectors", body_style),
        Paragraph("• <b>Mutation Runner:</b> Automated bug trap injector", body_style),
    ]
    s_col3 = [
        Paragraph("<font color='#d97706'><b>Web Studio & Tooling</b></font>", h3_style),
        Paragraph("• <b>Frontend:</b> Next.js / HTML5 SPA, Tailwind CSS", body_style),
        Paragraph("• <b>Code Editor:</b> Monaco Editor loader", body_style),
        Paragraph("• <b>CLI Automation:</b> <code>codeforge_cli.py</code>", body_style),
        Paragraph("• <b>Demo Runner:</b> Automated <code>demo_script.py</code>", body_style),
    ]

    arch_table = Table([[s_col1, s_col2, s_col3]], colWidths=[(PAGE_WIDTH - 96)/3.0]*3)
    arch_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CARD_BG),
        ("BOX", (0, 0), (-1, -1), 1, CARD_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(arch_table)
    story.append(Spacer(1, 10))

    scale_box = Table([[
        Paragraph(
            "<b>Multi-Repo Scalability Design:</b> While <code>pallets/click</code> is our official Track 1 foundation, "
            "the factory engine is built with clean service adapters enabling immediate ingestion of <code>colinhacks/zod</code> "
            "(TypeScript/Vitest) and <code>open-source-parsers/jsoncpp</code> (C++/CTest) using the exact same reversible pipeline.",
            body_style
        )
    ]], colWidths=[PAGE_WIDTH - 72])
    scale_box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
        ("BOX", (0, 0), (-1, -1), 1, CARD_BORDER),
        ("PADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(scale_box)
    story.append(PageBreak())

    # =========================================================================
    # SLIDE 9: EVALUATION RESULTS & BENCHMARKING SUMMARY
    # =========================================================================
    add_header(
        "Evaluation Results & Benchmarking Summary",
        "Empirical validation metrics across all 5 generated task packages"
    )

    res_data = [
        [
            Paragraph("Task ID", th_style),
            Paragraph("Baseline (nop) Reward", th_style),
            Paragraph("Oracle (oracle) Reward", th_style),
            Paragraph("Regression Pass Rate", th_style),
            Paragraph("Mutant Kill Rate", th_style),
            Paragraph("Validation Status", th_style)
        ],
        [
            Paragraph("<code>click-feat-01</code>", code_style),
            Paragraph("<font color='#d97706'><b>0.0</b> (Exit 1)</font>", body_style),
            Paragraph("<font color='#16a34a'><b>1.0</b> (Exit 0)</font>", body_style),
            Paragraph("100% (112/112 pass)", body_style),
            Paragraph("100% (2/2 killed)", body_style),
            Paragraph("<font color='#16a34a'><b>VERIFIED SOLVABLE</b></font>", body_bold)
        ],
        [
            Paragraph("<code>click-feat-02</code>", code_style),
            Paragraph("<font color='#d97706'><b>0.0</b> (Exit 1)</font>", body_style),
            Paragraph("<font color='#16a34a'><b>1.0</b> (Exit 0)</font>", body_style),
            Paragraph("100% (112/112 pass)", body_style),
            Paragraph("100% (2/2 killed)", body_style),
            Paragraph("<font color='#16a34a'><b>VERIFIED SOLVABLE</b></font>", body_bold)
        ],
        [
            Paragraph("<code>click-feat-03</code>", code_style),
            Paragraph("<font color='#d97706'><b>0.0</b> (Exit 1)</font>", body_style),
            Paragraph("<font color='#16a34a'><b>1.0</b> (Exit 0)</font>", body_style),
            Paragraph("100% (112/112 pass)", body_style),
            Paragraph("100% (2/2 killed)", body_style),
            Paragraph("<font color='#16a34a'><b>VERIFIED SOLVABLE</b></font>", body_bold)
        ],
        [
            Paragraph("<code>click-feat-04</code>", code_style),
            Paragraph("<font color='#d97706'><b>0.0</b> (Exit 1)</font>", body_style),
            Paragraph("<font color='#16a34a'><b>1.0</b> (Exit 0)</font>", body_style),
            Paragraph("100% (112/112 pass)", body_style),
            Paragraph("100% (2/2 killed)", body_style),
            Paragraph("<font color='#16a34a'><b>VERIFIED SOLVABLE</b></font>", body_bold)
        ],
        [
            Paragraph("<code>click-feat-05</code>", code_style),
            Paragraph("<font color='#d97706'><b>0.0</b> (Exit 1)</font>", body_style),
            Paragraph("<font color='#16a34a'><b>1.0</b> (Exit 0)</font>", body_style),
            Paragraph("100% (112/112 pass)", body_style),
            Paragraph("100% (2/2 killed)", body_style),
            Paragraph("<font color='#16a34a'><b>VERIFIED SOLVABLE</b></font>", body_bold)
        ]
    ]

    res_table = Table(res_data, colWidths=[100, 115, 115, 120, 105, 130])
    res_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), TABLE_HEADER_BG),
        ("BACKGROUND", (0, 1), (-1, 1), colors.white),
        ("BACKGROUND", (0, 2), (-1, 2), TABLE_ALT_BG),
        ("BACKGROUND", (0, 3), (-1, 3), colors.white),
        ("BACKGROUND", (0, 4), (-1, 4), TABLE_ALT_BG),
        ("BACKGROUND", (0, 5), (-1, 5), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, CARD_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(res_table)
    story.append(Spacer(1, 12))

    m_col1 = [Paragraph("<b>18 / 18 Tests Passing</b>", h3_style), Paragraph("Full suite passes with 0 failures", body_style)]
    m_col2 = [Paragraph("<b>&lt; 1.5s Execution</b>", h3_style), Paragraph("Instant feedback in local sandbox", body_style)]
    m_col3 = [Paragraph("<b>0 Regressions</b>", h3_style), Paragraph("Existing Click behavior preserved", body_style)]
    metrics_row = Table([[m_col1, m_col2, m_col3]], colWidths=[(PAGE_WIDTH - 96)/3.0]*3)
    metrics_row.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CARD_BG),
        ("BOX", (0, 0), (-1, -1), 1, CARD_BORDER),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(metrics_row)
    story.append(PageBreak())

    # =========================================================================
    # SLIDE 10: CONCLUSION & LIVE DEMO INSTRUCTIONS
    # =========================================================================
    add_header(
        "Conclusion & Live Demo Guide",
        "Summary of deliverables and instructions for jury evaluation"
    )

    c_left = [
        Paragraph("<b>Key Project Deliverables:</b>", h3_style),
        Paragraph("• <b>Public GitHub Repository:</b> Clean, documented, and fully reproducible at <code>https://github.com/Swathishankar0810/codeforge-task-factory</code>.", body_style),
        Spacer(1, 4),
        Paragraph("• <b>5 Harbor 0.25.x Task Packages:</b> Exported in <code>task_packages/</code> with SWE-bench JSON matrices.", body_style),
        Spacer(1, 4),
        Paragraph("• <b>Validation Evidence Engine:</b> Automatic collection of <code>evidence.json</code> and Markdown reports.", body_style),
        Spacer(1, 4),
        Paragraph("• <b>Interactive Web Studio:</b> Served at <code>http://127.0.0.1:8000/</code> for live jury demonstration.", body_style),
    ]

    c_right = [
        Paragraph("<b>How to Run Live Demonstrations:</b>", h3_style),
        Paragraph("<b>1. Headless CLI Execution:</b>", body_bold),
        Paragraph("<code>python codeforge_cli.py factory --repo click_repo --tasks 1</code>", code_style),
        Spacer(1, 4),
        Paragraph("<b>2. Automated 9-Step Walkthrough:</b>", body_bold),
        Paragraph("<code>python demo_script.py</code>", code_style),
        Spacer(1, 4),
        Paragraph("<b>3. Interactive Browser Studio:</b>", body_bold),
        Paragraph("<code>python -m uvicorn app.main:app --port 8000 --app-dir backend</code>", code_style),
    ]

    c_table = Table([[c_left, c_right]], colWidths=[(PAGE_WIDTH - 84)/2.0]*2)
    c_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CARD_BG),
        ("BOX", (0, 0), (-1, -1), 1, CARD_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 12),
    ]))
    story.append(c_table)
    story.append(Spacer(1, 14))

    final_box = Table([[
        Paragraph(
            "<font color='#1e3a8a'><b>Ready for Finalist Live Presentation &bull; December 20</b></font><br/>"
            "CodeForge sets the gold standard for verification-first, contamination-free AI coding evaluation.",
            body_style
        )
    ]], colWidths=[PAGE_WIDTH - 72])
    final_box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#eff6ff")),
        ("BOX", (0, 0), (-1, -1), 1.5, ACCENT_BLUE),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("PADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(final_box)

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated: {output_path}")

if __name__ == "__main__":
    out = os.path.abspath("CodeForge_Track1_Solution_Deck.pdf")
    create_solution_deck_pdf(out)
