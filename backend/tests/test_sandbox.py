"""
Unit tests for CodeForge Multi-Language Sandbox Execution Service
Tests Python, JavaScript, SQL, Java, and C++ execution, AST filters, and security.
"""
import unittest
from app.services.sandbox import SandboxRunner, analyze_safety

class TestMultiLanguageSandbox(unittest.TestCase):
    def test_01_python_execution(self):
        code = "def multiply(a, b): return a * b"
        tests = "from solution import multiply\ndef test_mult(): assert multiply(3, 4) == 12"
        res = SandboxRunner.run_code(code, tests, language="python")
        self.assertTrue(res.all_passed)
        self.assertEqual(res.passed_tests, 1)

    def test_02_javascript_execution(self):
        code = """
function calculateDiscount(price, rate) {
    return Math.round(price * (1 - rate) * 100) / 100;
}
module.exports = { calculateDiscount };
"""
        tests = """
module.exports = {
    test_happy_path: (sol) => {
        if (sol.calculateDiscount(100, 0.1) !== 90) throw new Error("Expected 90");
    },
    test_zero_discount: (sol) => {
        if (sol.calculateDiscount(50, 0.0) !== 50) throw new Error("Expected 50");
    }
};
"""
        res = SandboxRunner.run_code(code, tests, language="javascript")
        self.assertTrue(res.all_passed)
        self.assertEqual(res.total_tests, 2)
        self.assertEqual(res.passed_tests, 2)

    def test_03_sql_execution(self):
        # Query that properly includes all customers using LEFT JOIN
        query = """
SELECT c.id, c.name, COALESCE(SUM(o.amount), 0) AS total_revenue
FROM customers c
LEFT JOIN orders o ON c.id = o.customer_id AND o.status = 'completed'
GROUP BY c.id, c.name
ORDER BY total_revenue DESC;
"""
        res = SandboxRunner.run_code(query, "", language="sql")
        self.assertTrue(res.all_passed)
        self.assertGreaterEqual(res.total_tests, 2)

    def test_04_java_execution(self):
        code = """
public class LRUCache<K, V> {
    private int capacity;
    public synchronized V get(K key) {
        return null;
    }
    public synchronized void put(K key, V val) {
        if (size() >= capacity) {
            evictEldest();
        }
    }
    private int size() { return 0; }
    private void evictEldest() {}
}
"""
        res = SandboxRunner.run_code(code, "", language="java")
        self.assertTrue(res.all_passed)
        self.assertEqual(res.total_tests, 4)

    def test_05_cpp_execution(self):
        code = """
#include <cstddef>

class MemoryPool {
public:
    MemoryPool(size_t chunkSize) {}
    ~MemoryPool() {
        // RAII cleanup
    }
    void* allocate(size_t bytes) {
        return nullptr;
    }
    void deallocate(void* ptr) {}
};
"""
        res = SandboxRunner.run_code(code, "", language="cpp")
        self.assertTrue(res.all_passed)
        self.assertEqual(res.total_tests, 3)

    def test_06_security_rejection_javascript(self):
        bad_js = "const cp = require('child_process'); cp.execSync('dir');"
        is_safe, reasons = analyze_safety(bad_js, "javascript")
        self.assertFalse(is_safe)
        self.assertTrue(any("child_process" in r for r in reasons))

    def test_07_security_rejection_sql(self):
        bad_sql = "ATTACH DATABASE 'malicious.db' AS evil; DROP DATABASE production;"
        is_safe, reasons = analyze_safety(bad_sql, "sql")
        self.assertFalse(is_safe)

if __name__ == "__main__":
    unittest.main()
