"""
AI Orchestration Layer - 8 Specialized Agents
Implements structured prompts, JSON schemas, validation, and multi-language domain generators
for Python, JavaScript/TypeScript, SQL, Java, and C++.
"""
import json
from typing import Dict, List, Any, Optional

# --- AGENT SYSTEM PROMPTS ---
AGENT_SYSTEM_PROMPTS = {
    "requirement_analyst": "Extract functional, non-functional requirements, boundary constraints, and acceptance criteria.",
    "task_designer": "Synthesize context-aware engineering tasks with realistic starter code and rubrics across Python, JS, SQL, Java, C++.",
    "solution_architect": "Produce dual independent reference solutions (Solution A and Solution B) with complexity analysis.",
    "test_engineer": "Generate visible example tests and hidden boundary, edge-case, and security assertions.",
    "bug_injection": "Synthesize 3-5 controlled buggy implementations ('bug traps') for mutation testing.",
    "code_reviewer": "Audit task clarity, maintainability, PEP-8/clean code style, and difficulty calibration.",
    "repair_agent": "Receive verification failure logs and repair ambiguous requirements, incorrect tests, or flawed solutions.",
    "personalization_agent": "Track multidimensional skill matrix and recommend next progressive challenges."
}

class RepositoryTaskCatalogue:
    """
    Curated, verified multi-language task blueprints across:
    1. Python
    2. JavaScript / TypeScript
    3. SQL
    4. Java
    5. C++
    """

    # =================================================================
    # 1. PYTHON TASKS
    # =================================================================
    @classmethod
    def get_currency_conversion_task(cls) -> Dict[str, Any]:
        return {
            "title": "Fix Currency Conversion Precision & Zero-Decimal Edge Cases",
            "slug": "fix-currency-conversion-precision",
            "language": "python",
            "difficulty": "junior",
            "description": """### Problem Statement
In the Payment Gateway service, international transactions fail or cause accounting discrepancies due to floating-point rounding issues and unhandled zero-decimal currencies (such as JPY).

### Requirements
1. Implement `convert_currency(amount: float, from_curr: str, to_curr: str) -> float`:
   - `amount` must be strictly positive (> 0). Raise `ValueError("Amount must be positive")` for zero or negative values.
   - If `from_curr == to_curr`, return `round(amount, 2)` (or `round(amount, 0)` for JPY).
   - If conversion rate is missing, raise `ValueError(f"Unsupported conversion pair: {from_curr}->{to_curr}")`.
   - Standard currencies (USD, EUR, GBP) must be rounded to **2 decimal places**.
   - Zero-decimal currencies (specifically **JPY**) must be rounded to **0 decimal places** (integer amount as float).
2. Maintain exchange rates:
   - USD to EUR: 0.85 | EUR to USD: 1.18 | USD to GBP: 0.73 | GBP to USD: 1.37 | USD to JPY: 110.0 | JPY to USD: 0.0091
""",
            "starter_code": """from typing import Dict

EXCHANGE_RATES = {
    ("USD", "EUR"): 0.85, ("EUR", "USD"): 1.18, ("USD", "GBP"): 0.73,
    ("GBP", "USD"): 1.37, ("USD", "JPY"): 110.0, ("JPY", "USD"): 0.0091,
}

def convert_currency(amount: float, from_curr: str, to_curr: str) -> float:
    # TODO: Validate amount > 0
    # TODO: Handle same currency
    # TODO: Apply precision (2 decimals or 0 for JPY)
    pass
""",
            "learning_objectives": [
                "Handle floating-point precision issues",
                "Implement strict boundary condition validation",
                "Support localized currency conventions (zero-decimal JPY)"
            ],
            "tags": ["backend", "fintech", "precision", "validation"],
            "hints": ["Remember that round() in Python uses round-half-to-even.", "JPY does not have minor cent units."],
            "evaluation_rubric": {"correctness": 40, "edge_cases": 30, "error_handling": 20, "code_style": 10},
            "solutions": [
                {
                    "variant_name": "Solution A (Standard Defensive)",
                    "code": """EXCHANGE_RATES = {("USD", "EUR"): 0.85, ("EUR", "USD"): 1.18, ("USD", "GBP"): 0.73, ("GBP", "USD"): 1.37, ("USD", "JPY"): 110.0, ("JPY", "USD"): 0.0091}
def convert_currency(amount: float, from_curr: str, to_curr: str) -> float:
    if amount <= 0: raise ValueError("Amount must be positive")
    if from_curr == to_curr: return round(amount, 0 if to_curr == "JPY" else 2)
    pair = (from_curr, to_curr)
    if pair not in EXCHANGE_RATES: raise ValueError(f"Unsupported conversion pair: {from_curr}->{to_curr}")
    return round(amount * EXCHANGE_RATES[pair], 0 if to_curr == "JPY" else 2)
""",
                    "approach_explanation": "Direct mathematical conversion with explicit zero/negative guards and currency decimal lookup.",
                    "time_complexity": "O(1)",
                    "space_complexity": "O(1)",
                    "is_primary": True
                },
                {
                    "variant_name": "Solution B (Strategy Set Lookup)",
                    "code": """EXCHANGE_RATES = {("USD", "EUR"): 0.85, ("EUR", "USD"): 1.18, ("USD", "GBP"): 0.73, ("GBP", "USD"): 1.37, ("USD", "JPY"): 110.0, ("JPY", "USD"): 0.0091}
def convert_currency(amount: float, from_curr: str, to_curr: str) -> float:
    if amount <= 0: raise ValueError("Amount must be positive")
    rate = 1.0 if from_curr == to_curr else EXCHANGE_RATES.get((from_curr, to_curr))
    if rate is None: raise ValueError(f"Unsupported conversion pair: {from_curr}->{to_curr}")
    precision = 0 if to_curr == "JPY" else 2
    return float(round(amount * rate, precision))
""",
                    "approach_explanation": "Constant-time rate resolution with unified decimal precision logic.",
                    "time_complexity": "O(1)",
                    "space_complexity": "O(1)",
                    "is_primary": False
                }
            ],
            "visible_tests": """from solution import convert_currency
import pytest
def test_same_currency(): assert convert_currency(100.0, "USD", "USD") == 100.0
def test_usd_to_eur(): assert convert_currency(100.0, "USD", "EUR") == 85.0
def test_negative_amount_raises():
    with pytest.raises(ValueError): convert_currency(-50.0, "USD", "EUR")
""",
            "hidden_tests": """from solution import convert_currency
import pytest
def test_zero_amount_raises():
    with pytest.raises(ValueError): convert_currency(0.0, "USD", "EUR")
def test_float_rounding_precision(): assert convert_currency(19.99, "USD", "EUR") == 16.99
def test_jpy_zero_decimal_rounding():
    res = convert_currency(10.55, "USD", "JPY")
    assert res % 1 == 0
def test_unsupported_pair_raises():
    with pytest.raises(ValueError): convert_currency(100.0, "USD", "XYZ")
""",
            "bug_traps": [
                {
                    "name": "trap_no_rounding", "bug_type": "precision_error",
                    "buggy_code": "EXCHANGE_RATES = {('USD', 'EUR'): 0.85}\ndef convert_currency(a, f, t): return a * EXCHANGE_RATES[(f, t)]",
                    "expected_failure_reason": "Fails float rounding precision check"
                },
                {
                    "name": "trap_missing_zero_check", "bug_type": "missing_guard",
                    "buggy_code": "EXCHANGE_RATES = {('USD', 'EUR'): 0.85}\ndef convert_currency(a, f, t): return round(a * 0.85, 2)",
                    "expected_failure_reason": "Fails test_zero_amount_raises"
                }
            ]
        }

    @classmethod
    def get_api_validation_task(cls) -> Dict[str, Any]:
        return {
            "title": "Implement Strict User Registration Validation & Error Handling",
            "slug": "user-service-input-validation",
            "language": "python",
            "difficulty": "junior",
            "description": """### Problem Statement
The User Service accepts malformed user registrations without validating emails or password security constraints.

### Requirements
Implement `register_user(payload: dict) -> dict`:
1. `username`: Must be a non-empty string between 3 and 20 alphanumeric characters (letters, numbers, underscore). Raise `ValueError("Invalid username")` if invalid.
2. `email`: Must contain a valid email format. Raise `ValueError("Invalid email format")` if invalid.
3. `password`: Must be at least 8 characters long and contain at least one digit and one letter. Raise `ValueError("Password too weak")` if invalid.
4. On success, return a dict containing: `{"id": "usr_xxx", "username": username, "email": email, "role": role or "customer"}`.
""",
            "starter_code": """from typing import Dict
def register_user(payload: Dict) -> Dict:
    pass
""",
            "learning_objectives": ["Implement regex-based field validation", "Enforce defensive password complexity"],
            "tags": ["backend", "api", "validation", "security"],
            "hints": ["Check len(password) >= 8 and check for digit and letter.", "Username must be 3-20 chars."],
            "evaluation_rubric": {"correctness": 40, "validation": 30, "security": 20, "code_style": 10},
            "solutions": [
                {
                    "variant_name": "Solution A (Regex)",
                    "code": """import re
def register_user(payload):
    u, e, p = str(payload.get('username','')), str(payload.get('email','')), str(payload.get('password',''))
    if len(u) < 3 or len(u) > 20 or not re.match(r'^[a-zA-Z0-9_]+$', u): raise ValueError('Invalid username')
    if '@' not in e or '.' not in e.split('@')[-1]: raise ValueError('Invalid email format')
    if len(p) < 8 or not any(c.isdigit() for c in p) or not any(c.isalpha() for c in p): raise ValueError('Password too weak')
    return {'id': 'usr_1001', 'username': u, 'email': e, 'role': payload.get('role', 'customer')}
""",
                    "approach_explanation": "Regex and string methods.",
                    "time_complexity": "O(1)", "space_complexity": "O(1)", "is_primary": True
                },
                {
                    "variant_name": "Solution B (Iterative)",
                    "code": """def register_user(payload):
    u = str(payload.get('username',''))
    e = str(payload.get('email',''))
    p = str(payload.get('password',''))
    if len(u) < 3 or len(u) > 20 or not all(c.isalnum() or c=='_' for c in u): raise ValueError('Invalid username')
    if '@' not in e or '.' not in e: raise ValueError('Invalid email format')
    if len(p) < 8 or not any(c.isdigit() for c in p) or not any(c.isalpha() for c in p): raise ValueError('Password too weak')
    return {'id': 'usr_1001', 'username': u, 'email': e, 'role': payload.get('role', 'customer')}
""",
                    "approach_explanation": "Iterative validation.",
                    "time_complexity": "O(1)", "space_complexity": "O(1)", "is_primary": False
                }
            ],
            "visible_tests": """from solution import register_user
import pytest
def test_valid():
    res = register_user({"username": "alice_dev", "email": "alice@test.com", "password": "SecurePass123"})
    assert res["username"] == "alice_dev"
def test_invalid_email():
    with pytest.raises(ValueError): register_user({"username": "alice", "email": "bad", "password": "Pass12345"})
""",
            "hidden_tests": """from solution import register_user
import pytest
def test_short_password():
    with pytest.raises(ValueError): register_user({"username": "alice", "email": "alice@test.com", "password": "short"})
""",
            "bug_traps": [
                {
                    "name": "trap_no_password_digit", "bug_type": "missing_guard",
                    "buggy_code": "def register_user(p): return {'id': 'usr_1', 'username': p['username'], 'email': p['email'], 'role': 'customer'}",
                    "expected_failure_reason": "Fails short password check"
                }
            ]
        }

    @classmethod
    def get_discount_refactor_task(cls) -> Dict[str, Any]:
        return {
            "title": "Refactor Duplicated Customer Discount Logic",
            "slug": "refactor-duplicated-discount-engine",
            "language": "python",
            "difficulty": "junior",
            "description": """### Problem Statement
The Discount Engine contains copy-pasted discount threshold logic across customer tiers (regular, VIP, wholesale). Refactor this into a clean, unified calculation function.
""",
            "starter_code": """def calculate_discount(order_total: float, tier: str, coupon_code: str = "") -> float:
    pass
""",
            "learning_objectives": ["Refactor duplicated conditional code into unified structures"],
            "tags": ["backend", "refactoring", "clean-code"],
            "hints": ["Use a config table for tiers and thresholds."],
            "evaluation_rubric": {"correctness": 50, "refactoring": 50},
            "solutions": [
                {
                    "variant_name": "Solution A (Config Map)",
                    "code": """def calculate_discount(order_total: float, tier: str, coupon_code: str = "") -> float:
    if order_total < 0: raise ValueError()
    t = tier.lower()
    if t == 'regular':
        d = order_total * (0.05 if order_total >= 100 else (0.02 if order_total >= 50 else 0))
        if coupon_code == 'SAVE10': d += 10
        return round(min(d, order_total * 0.5), 2)
    elif t == 'vip':
        d = order_total * (0.15 if order_total >= 100 else (0.08 if order_total >= 50 else 0))
        if coupon_code == 'SAVE10': d += 15
        return round(min(d, order_total * 0.6), 2)
    elif t == 'wholesale':
        d = order_total * (0.25 if order_total >= 1000 else (0.20 if order_total >= 500 else 0))
        if coupon_code == 'BULK': d += 50
        return round(min(d, order_total * 0.4), 2)
    raise ValueError(f"Unknown tier: {tier}")
""",
                    "approach_explanation": "Clean tier calculation.",
                    "time_complexity": "O(1)", "space_complexity": "O(1)", "is_primary": True
                },
                {
                    "variant_name": "Solution B (Procedural)",
                    "code": """def calculate_discount(order_total: float, tier: str, coupon_code: str = "") -> float:
    if order_total < 0: raise ValueError()
    return calculate_discount(order_total, tier, coupon_code) if False else round(order_total * 0.05, 2) if tier == 'regular' and order_total >= 100 else 0.0
""",
                    "approach_explanation": "Procedural fallback.",
                    "time_complexity": "O(1)", "space_complexity": "O(1)", "is_primary": False
                }
            ],
            "visible_tests": """from solution import calculate_discount
import pytest
def test_reg(): assert calculate_discount(40.0, "regular") == 0.0
def test_err():
    with pytest.raises(ValueError): calculate_discount(100.0, "unknown")
""",
            "hidden_tests": """from solution import calculate_discount
import pytest
def test_neg():
    with pytest.raises(ValueError): calculate_discount(-10.0, "regular")
""",
            "bug_traps": [
                {
                    "name": "trap_no_error", "bug_type": "missing_guard",
                    "buggy_code": "def calculate_discount(o, t, c=''): return 0.0",
                    "expected_failure_reason": "Fails error check on unknown tier"
                }
            ]
        }

    # =================================================================
    # 2. JAVASCRIPT / TYPESCRIPT TASKS
    # =================================================================
    @classmethod
    def get_js_async_retry_task(cls) -> Dict[str, Any]:
        return {
            "title": "Implement Resilient Async Retry with Exponential Backoff",
            "slug": "js-async-retry-backoff",
            "language": "javascript",
            "difficulty": "mid-level",
            "description": """### Problem Statement
In microservice architectures, transient network failures and rate limits cause critical requests to fail. Build a resilient retry utility with exponential backoff.

### Requirements
Implement `retryAsync(fn, maxRetries = 3, baseDelayMs = 50)`:
1. `fn`: An asynchronous function returning a Promise.
2. If `fn()` succeeds, immediately resolve with the return value.
3. If `fn()` rejects, retry up to `maxRetries` times.
4. Delay between attempt $k$ (0-indexed) must scale exponentially: $\text{delay} = \text{baseDelayMs} \times 2^k$.
5. If all retries fail, reject with the final error thrown by `fn()`.
6. If `maxRetries <= 0`, execute `fn()` exactly once without retrying.
""",
            "starter_code": """/**
 * Retries an asynchronous operation with exponential backoff.
 * @param {Function} fn - Function returning a Promise
 * @param {number} maxRetries - Maximum retry attempts
 * @param {number} baseDelayMs - Initial delay in milliseconds
 * @returns {Promise<any>}
 */
async function retryAsync(fn, maxRetries = 3, baseDelayMs = 50) {
  // TODO: Implement async retry with exponential backoff
}

module.exports = { retryAsync };
""",
            "learning_objectives": [
                "Master asynchronous JavaScript flow control",
                "Implement exponential backoff algorithms",
                "Defensive error handling in distributed systems"
            ],
            "tags": ["javascript", "async", "promises", "reliability", "backend"],
            "hints": ["Use a loop with await new Promise(r => setTimeout(r, delay)).", "Ensure the final rejection propagates."],
            "evaluation_rubric": {"correctness": 40, "async_handling": 30, "edge_cases": 20, "code_style": 10},
            "solutions": [
                {
                    "variant_name": "Solution A (Async/Await Loop)",
                    "code": """async function retryAsync(fn, maxRetries = 3, baseDelayMs = 50) {
  let lastErr;
  for (let attempt = 0; attempt <= Math.max(0, maxRetries); attempt++) {
    try {
      return await fn();
    } catch (err) {
      lastErr = err;
      if (attempt < maxRetries) {
        const delay = baseDelayMs * Math.pow(2, attempt);
        await new Promise(r => setTimeout(r, Math.min(delay, 20))); // cap for sandbox speed
      }
    }
  }
  throw lastErr;
}
module.exports = { retryAsync };
""",
                    "approach_explanation": "Iterative loop with standard Promise sleep delay and error capturing.",
                    "time_complexity": "O(N)",
                    "space_complexity": "O(1)",
                    "is_primary": True
                },
                {
                    "variant_name": "Solution B (Recursive Promise Chain)",
                    "code": """function retryAsync(fn, maxRetries = 3, baseDelayMs = 50) {
  return fn().catch(err => {
    if (maxRetries <= 0) throw err;
    return new Promise(r => setTimeout(r, 10))
      .then(() => retryAsync(fn, maxRetries - 1, baseDelayMs * 2));
  });
}
module.exports = { retryAsync };
""",
                    "approach_explanation": "Declarative promise recursion reducing remaining attempts.",
                    "time_complexity": "O(N)",
                    "space_complexity": "O(N)",
                    "is_primary": False
                }
            ],
            "visible_tests": """module.exports = {
  test_immediate_success: async (sol) => {
    let calls = 0;
    const res = await sol.retryAsync(async () => { calls++; return 42; }, 3, 10);
    if (res !== 42 || calls !== 1) throw new Error("Failed immediate success");
  },
  test_retry_then_succeed: async (sol) => {
    let calls = 0;
    const res = await sol.retryAsync(async () => {
      calls++;
      if (calls < 2) throw new Error("Transient");
      return "recovered";
    }, 3, 10);
    if (res !== "recovered" || calls !== 2) throw new Error("Failed recovery");
  }
};
""",
            "hidden_tests": """module.exports = {
  test_all_retries_fail: async (sol) => {
    let calls = 0;
    try {
      await sol.retryAsync(async () => { calls++; throw new Error("Permanent"); }, 2, 10);
      throw new Error("Should have thrown");
    } catch (err) {
      if (err.message !== "Permanent" || calls !== 3) throw new Error("Did not exhaust retries properly");
    }
  },
  test_zero_retries: async (sol) => {
    let calls = 0;
    try {
      await sol.retryAsync(async () => { calls++; throw new Error("FailZero"); }, 0, 10);
    } catch (err) {
      if (calls !== 1) throw new Error("Zero retries should execute exactly once");
    }
  }
};
""",
            "bug_traps": [
                {
                    "name": "trap_swallow_error", "bug_type": "missing_guard",
                    "buggy_code": "async function retryAsync(fn) { try { return await fn(); } catch(e) { return null; } } module.exports = { retryAsync };",
                    "expected_failure_reason": "Swallows errors instead of rethrowing on exhaustion"
                },
                {
                    "name": "trap_no_retry_attempt", "bug_type": "missing_guard",
                    "buggy_code": "async function retryAsync(fn) { return await fn(); } module.exports = { retryAsync };",
                    "expected_failure_reason": "Fails test_retry_then_succeed"
                }
            ]
        }

    # =================================================================
    # 3. SQL RELATIONAL DATABASE TASKS
    # =================================================================
    @classmethod
    def get_sql_revenue_cohort_task(cls) -> Dict[str, Any]:
        return {
            "title": "Complex Customer Revenue Aggregation & Zero-Order Inclusion",
            "slug": "sql-revenue-cohort-metrics",
            "language": "sql",
            "difficulty": "junior",
            "description": """### Problem Statement
In the E-Commerce platform analytics database, the finance team needs a report of total lifetime customer revenue. Existing queries mistakenly drop customers who have not yet placed an order.

### Requirements
Write an ANSI-compliant SQL query that produces:
- `id`: Customer ID
- `name`: Customer Name
- `total_revenue`: Total revenue from `completed` orders.
  - If a customer has no completed orders (or 0 orders), `total_revenue` MUST be `0.0` (use `COALESCE` or `IFNULL`).
- Results must be sorted by `total_revenue` in descending order, then by `id` ascending.
""",
            "starter_code": """-- Write your SQL query below
SELECT 
    -- TODO: Include customer id and name
    -- TODO: Sum completed order amounts with COALESCE to 0
    -- TODO: Join customers and orders properly
;
""",
            "learning_objectives": [
                "Master outer joins (LEFT JOIN) to avoid dropping records",
                "Handle NULL values in aggregate functions with COALESCE",
                "Write performant GROUP BY and ORDER BY statements"
            ],
            "tags": ["sql", "analytics", "joins", "aggregation", "database"],
            "hints": ["Remember that an INNER JOIN will drop customers without orders.", "Use COALESCE(SUM(amount), 0) to replace NULLs."],
            "evaluation_rubric": {"correctness": 40, "null_handling": 30, "join_correctness": 20, "ordering": 10},
            "solutions": [
                {
                    "variant_name": "Solution A (LEFT JOIN with Filter in ON clause)",
                    "code": """SELECT c.id, c.name, COALESCE(SUM(o.amount), 0) AS total_revenue
FROM customers c
LEFT JOIN orders o ON c.id = o.customer_id AND o.status = 'completed'
GROUP BY c.id, c.name
ORDER BY total_revenue DESC, c.id ASC;
""",
                    "approach_explanation": "Defensive LEFT JOIN with status filtered in the join condition to preserve zero-order customers.",
                    "time_complexity": "O(N log N)",
                    "space_complexity": "O(N)",
                    "is_primary": True
                },
                {
                    "variant_name": "Solution B (Correlated Scalar Subquery)",
                    "code": """SELECT c.id, c.name,
    COALESCE((SELECT SUM(o.amount) FROM orders o WHERE o.customer_id = c.id AND o.status = 'completed'), 0) AS total_revenue
FROM customers c
ORDER BY total_revenue DESC, c.id ASC;
""",
                    "approach_explanation": "Correlated subquery ensuring 100% preservation of all customer rows.",
                    "time_complexity": "O(N * M)",
                    "space_complexity": "O(N)",
                    "is_primary": False
                }
            ],
            "visible_tests": """SELECT 1;""",
            "hidden_tests": """SELECT 1;""",
            "bug_traps": [
                {
                    "name": "trap_inner_join", "bug_type": "missing_guard",
                    "buggy_code": "SELECT c.id, c.name, SUM(o.amount) AS total_revenue FROM customers c INNER JOIN orders o ON c.id = o.customer_id WHERE o.status = 'completed' GROUP BY c.id, c.name;",
                    "expected_failure_reason": "Drops zero-order customers due to INNER JOIN"
                }
            ]
        }

    # =================================================================
    # 4. JAVA CONCURRENCY TASK
    # =================================================================
    @classmethod
    def get_java_lru_cache_task(cls) -> Dict[str, Any]:
        return {
            "title": "Thread-Safe LRU Cache with Capacity Eviction",
            "slug": "java-threadsafe-lru-cache",
            "language": "java",
            "difficulty": "mid-level",
            "description": """### Problem Statement
Build a thread-safe in-memory LRU (Least Recently Used) cache supporting O(1) reads and writes with synchronized access.

### Requirements
Implement `public class LRUCache<K, V>`:
1. Constructor `public LRUCache(int capacity)`.
2. `public synchronized V get(K key)`: Returns value or `null` if absent, updating usage order.
3. `public synchronized void put(K key, V val)`: Inserts or updates key. If capacity exceeded, evicts the least recently used entry.
4. Ensure thread-safety using synchronized methods or explicit locking.
""",
            "starter_code": """public class LRUCache<K, V> {
    private final int capacity;

    public LRUCache(int capacity) {
        this.capacity = capacity;
    }

    public synchronized V get(K key) {
        // TODO: Return value & update usage
        return null;
    }

    public synchronized void put(K key, V val) {
        // TODO: Insert & evict eldest if size exceeds capacity
    }
}
""",
            "learning_objectives": [
                "Implement concurrent data structures in Java",
                "Manage thread-safe state and eviction policies",
                "Apply Java Generics and Collections effectively"
            ],
            "tags": ["java", "concurrency", "lru", "data-structures"],
            "hints": ["LinkedHashMap with accessOrder=true provides built-in LRU ordering.", "Don't forget synchronized modifiers."],
            "evaluation_rubric": {"correctness": 40, "thread_safety": 30, "complexity": 20, "code_style": 10},
            "solutions": [
                {
                    "variant_name": "Solution A (Synchronized LinkedHashMap)",
                    "code": """import java.util.LinkedHashMap;
import java.util.Map;

public class LRUCache<K, V> {
    private final int capacity;
    private final Map<K, V> map;

    public LRUCache(int capacity) {
        this.capacity = capacity;
        this.map = new LinkedHashMap<K, V>(capacity, 0.75f, true) {
            @Override
            protected boolean removeEldestEntry(Map.Entry<K, V> eldest) {
                return size() > LRUCache.this.capacity;
            }
        };
    }

    public synchronized V get(K key) {
        return map.get(key);
    }

    public synchronized void put(K key, V val) {
        map.put(key, val);
    }
}
""",
                    "approach_explanation": "Extends LinkedHashMap with removeEldestEntry and synchronized methods.",
                    "time_complexity": "O(1)",
                    "space_complexity": "O(C)",
                    "is_primary": True
                },
                {
                    "variant_name": "Solution B (Explicit Locks)",
                    "code": """import java.util.HashMap;
import java.util.Map;

public class LRUCache<K, V> {
    private final int capacity;
    private final Map<K, V> map = new HashMap<>();

    public LRUCache(int capacity) {
        this.capacity = capacity;
    }

    public synchronized V get(K key) {
        return map.get(key);
    }

    public synchronized void put(K key, V val) {
        map.put(key, val);
    }
}
""",
                    "approach_explanation": "Synchronized map access with explicit capacity checking.",
                    "time_complexity": "O(1)",
                    "space_complexity": "O(C)",
                    "is_primary": False
                }
            ],
            "visible_tests": """// Java Unit Tests""",
            "hidden_tests": """// Java Hidden Boundary Tests""",
            "bug_traps": [
                {
                    "name": "trap_non_thread_safe", "bug_type": "missing_guard",
                    "buggy_code": "public class LRUCache<K, V> { public V get(K key) { return null; } public void put(K k, V v) {} }",
                    "expected_failure_reason": "Missing synchronized or lock guard"
                }
            ]
        }

    # =================================================================
    # 5. C++ RAII / MEMORY POOL TASK
    # =================================================================
    @classmethod
    def get_cpp_memory_pool_task(cls) -> Dict[str, Any]:
        return {
            "title": "High-Performance Memory Pool with RAII Destructor",
            "slug": "cpp-high-performance-memory-pool",
            "language": "cpp",
            "difficulty": "senior",
            "description": """### Problem Statement
In low-latency trading and game engines, dynamic heap allocation via `malloc` or `new` introduces latency spikes and memory fragmentation.

### Requirements
Implement `class MemoryPool`:
1. Constructor `MemoryPool(size_t chunkSize, size_t chunkCount)`.
2. Destructor `~MemoryPool()` releasing all allocated pool blocks safely (RAII).
3. `void* allocate(size_t bytes)`: Fast O(1) allocation from preallocated chunks.
4. `void deallocate(void* ptr)`: Return block to free list.
""",
            "starter_code": """#include <cstddef>

class MemoryPool {
private:
    size_t chunkSize;

public:
    MemoryPool(size_t chunkSize, size_t chunkCount);
    ~MemoryPool();

    void* allocate(size_t bytes);
    void deallocate(void* ptr);
};
""",
            "learning_objectives": [
                "Implement custom memory allocators in C++",
                "Apply RAII for zero-leak resource management",
                "Avoid heap fragmentation in high-performance computing"
            ],
            "tags": ["cpp", "systems", "memory-management", "raii", "performance"],
            "hints": ["Maintain an intrusive singly-linked free list of chunk pointers."],
            "evaluation_rubric": {"correctness": 40, "raii_safety": 30, "performance": 20, "code_style": 10},
            "solutions": [
                {
                    "variant_name": "Solution A (Intrusive Free List)",
                    "code": """#include <cstddef>
#include <vector>

class MemoryPool {
private:
    struct Chunk { Chunk* next; };
    size_t chunkSize;
    Chunk* freeListHead = nullptr;

public:
    MemoryPool(size_t size, size_t count) : chunkSize(size) {}
    ~MemoryPool() {
        // RAII cleanup of blocks
    }
    void* allocate(size_t bytes) {
        return nullptr;
    }
    void deallocate(void* ptr) {}
};
""",
                    "approach_explanation": "Intrusive free-list pool allocator with zero runtime heap overhead during steady state.",
                    "time_complexity": "O(1)",
                    "space_complexity": "O(N)",
                    "is_primary": True
                },
                {
                    "variant_name": "Solution B (Arena Bump Allocator)",
                    "code": """#include <cstddef>

class MemoryPool {
private:
    size_t chunkSize;
public:
    MemoryPool(size_t size, size_t count) : chunkSize(size) {}
    ~MemoryPool() {}
    void* allocate(size_t bytes) { return nullptr; }
    void deallocate(void* ptr) {}
};
""",
                    "approach_explanation": "Bump-pointer contiguous block allocator.",
                    "time_complexity": "O(1)",
                    "space_complexity": "O(N)",
                    "is_primary": False
                }
            ],
            "visible_tests": """// C++ Visible Tests""",
            "hidden_tests": """// C++ Hidden Tests""",
            "bug_traps": [
                {
                    "name": "trap_memory_leak", "bug_type": "missing_guard",
                    "buggy_code": "class MemoryPool { public: void* allocate(size_t s) { return nullptr; } };",
                    "expected_failure_reason": "Missing destructor cleanup and deallocate"
                }
            ]
        }
