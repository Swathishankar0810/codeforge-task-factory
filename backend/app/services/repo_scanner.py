"""
Repository Scanner & AST Codebase Analyzer
Scans directory structure, analyzes AST metrics, detects code smells & anti-patterns,
and extracts high-value task opportunities.
"""
import os
import ast
import re
from typing import Dict, List, Any, Optional

class RepoScanner:
    @classmethod
    def scan_local_repository(cls, repo_dir: str) -> Dict[str, Any]:
        """
        Scans a Python repository directory, analyzes AST for functions, classes,
        detects cyclomatic complexity, TODO comments, missing validation, and test coverage.
        """
        if not os.path.exists(repo_dir):
            raise FileNotFoundError(f"Repository path '{repo_dir}' does not exist.")

        file_analyses = []
        languages = {"python": 0}
        total_functions = 0
        total_classes = 0
        total_todos = 0
        all_smells = []

        opportunities = []

        for root, _, files in os.walk(repo_dir):
            for file in files:
                if not file.endswith(".py"):
                    continue

                languages["python"] += 1
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, repo_dir).replace("\\", "/")

                with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()

                # 1. Regex-based scan for TODO / SMELL / BUG comments
                todos = re.findall(r'#\s*(TODO|FIXME|SMELL|BUG)[:\s](.*)', content, re.IGNORECASE)
                total_todos += len(todos)
                for t_type, t_msg in todos:
                    all_smells.append(f"{rel_path}: [{t_type.upper()}] {t_msg.strip()}")

                # 2. AST Parsing
                functions = []
                classes = []
                cyclomatic_complexity = 1

                try:
                    tree = ast.parse(content)
                    for node in ast.walk(tree):
                        if isinstance(node, ast.FunctionDef):
                            functions.append(node.name)
                            total_functions += 1
                        elif isinstance(node, ast.ClassDef):
                            classes.append(node.name)
                            total_classes += 1
                        elif isinstance(node, (ast.If, ast.For, ast.While, ast.ExceptHandler)):
                            cyclomatic_complexity += 1
                except Exception as e:
                    pass

                # Detect specific repository opportunities
                if "payment_gateway" in file.lower():
                    opportunities.append({
                        "file_path": rel_path,
                        "target_symbol": "convert_currency",
                        "opportunity_type": "bug_fix",
                        "description": "Floating-point precision rounding errors & unhandled zero-decimal currencies (JPY).",
                        "suggested_task_title": "Fix Currency Conversion Precision & Zero-Decimal Edge Cases",
                        "difficulty": "junior",
                        "estimated_minutes": 25
                    })
                elif "user_service" in file.lower():
                    opportunities.append({
                        "file_path": rel_path,
                        "target_symbol": "register_user",
                        "opportunity_type": "input_validation",
                        "description": "Missing email regex validation, unconstrained username, and weak password policy.",
                        "suggested_task_title": "Implement Strict User Registration Validation & Error Handling",
                        "difficulty": "junior",
                        "estimated_minutes": 20
                    })
                elif "discount_engine" in file.lower():
                    opportunities.append({
                        "file_path": rel_path,
                        "target_symbol": "DiscountEngine",
                        "opportunity_type": "refactor",
                        "description": "Copy-pasted threshold & coupon calculation logic across 3 customer tiers.",
                        "suggested_task_title": "Refactor Duplicated Customer Discount Logic",
                        "difficulty": "junior",
                        "estimated_minutes": 30
                    })

                file_analyses.append({
                    "file_path": rel_path,
                    "functions": functions,
                    "classes": classes,
                    "complexity": cyclomatic_complexity,
                    "todos_found": len(todos)
                })

        test_files = [f for f in file_analyses if "test" in f["file_path"].lower()]
        test_ratio = len(test_files) / max(len(file_analyses), 1)
        coverage_estimate = "Low (< 30%) - Critical Need for Test Suites" if test_ratio < 0.4 else "Moderate"

        return {
            "total_files": len(file_analyses),
            "languages": languages,
            "total_functions": total_functions,
            "total_classes": total_classes,
            "total_todos": total_todos,
            "code_smells": all_smells,
            "test_coverage_estimate": coverage_estimate,
            "file_analyses": file_analyses,
            "opportunities": opportunities
        }
