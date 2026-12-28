# Test Enforcement

Replaces Boost's test enforcement rules, which ask for a test only where it adds "meaningful regression coverage", less than VER9
requires. Every behavior ships with a test that fails without it (VER9), a bug starts with a failing test (VER2), the edges and denials
are covered (VER4), and the task is done only when every gate passes on the final code, the project's full test run included (VER8). Every
test you write or change follows the Test Design rules (TDS): specified and partitioned like a proof, fast by construction, and grouped
by context. They are in the `/testing-best-practices` skill's `rules/test-design.md`: load the skill and read that file before writing a
test.
