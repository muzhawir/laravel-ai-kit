---
name: testing-best-practices
description: "Laravel test design and review. Use when selecting coverage, naming or structuring tests, choosing assertions or test data, isolating dependencies, testing HTTP or security boundaries, improving suite performance, or reviewing test value, and when explaining what Pest test impact analysis (Tia) reran or replayed. Use framework guidance or search-docs for Pest and PHPUnit syntax."
license: MIT
metadata:
  author: laravel
---

> Project fork of the Laravel Boost skill, aligned with the project's Engineering Principles (`.ai/guidelines/engineering-principles/guidelines.md`); where the two differ, the principles win.

# Testing best practices

This skill provides rules for designing Laravel tests. Each rule file explains what to do and why. Use `search-docs` for Laravel and Pest API syntax.
This project uses Pest. Follow the corresponding guidance in each rule.

## Test Design first

Read [`rules/test-design.md`](rules/test-design.md) (TDS) before you write, change, or review any test. It binds every test: state the specification, partition the input space, exhaust finite domains, name the counterexample each test kills, prove each property at the cheapest layer, keep the time budget, and group tests by context. [`rules/test-conventions.md`](rules/test-conventions.md) (TCV) says where tests live and which tools this project uses. Where another rule file of this skill differs from TDS or TCV, TDS and TCV win.

## Consistency first

Read nearby tests before you choose syntax and organization.

A pattern repeated throughout the project is a convention, and project conventions take precedence over this skill. Follow them and give new tests the same structure. A convention that contradicts the Engineering Principles is the exception: follow the principles and report the convention (DSG3).

These rules govern the tests you write now. An existing test that follows a project convention is not defective merely because it conflicts with this skill. Do not delete or rewrite it. If the convention has drawbacks, explain them and let the user decide.

## What to test

Read this section before you write a test.

- Test observable behavior and application contracts. A test must pass after an implementation change if the behavior stays the same.
- Cover every changed decision: each rule, branch, guard, limit, and failure path, with every edge class the change touches and every denial (VER4, VER9, HNT2). A decision is a branch, a validation, a calculation, or an authorization.
- Exercise declarations through behavior instead of repeating their text.
- Leave framework behavior to framework tests. Testing project configuration is not testing the framework. A constrained relationship, cast, scope, or validation rule belongs to this project.
- Keep every test that can detect a distinct defect. When two existing tests detect the same defect, report the duplication. Do not delete, trim, or rewrite an existing test without the user's approval (WRK3, VER6).
- Write a feature test first. Write a unit test only for logic that does not use the framework.
- Browser tests are not available in this project: Playwright is not set up where the tests run, so `visit()` cannot run. Do not write a `tests/Browser` test or a `visit()` snippet. When behavior in JavaScript cannot be reached by a feature test, ask the user first.
- Judge an architecture test by the convention it protects, not by the rules above. An `arch()` test declares a rule for an entire directory, such as the parent class of every model, the classes that may use an enum, or the methods every factory declares. It intentionally checks declarations and fails when a new file breaks the convention.
- Use the test tools that the project installs. Add a new test dependency, plugin, or browser only after the user asks for it.

## How to apply

1. Read the code under test. Read the tests in the same directory. Identify every decision in the code.
2. Select every applicable branch in the rule index. Read every selected rule file.
3. Report each defect in the code to the user before you write a test. Examples are a method with no body, a policy that no action calls, and a write action with no validation. Take each expected value from the requirement, never from what the code does now (VER3). When the code and the requirement differ, never write a test that asserts the defective behavior: the test states the requirement and fails until the defect is fixed (VER2). When the fix is outside the task, or the requirement does not settle the behavior, ask the user (WRK3, EVD6).
4. Write the tests. Show that each new test fails at its assertion for the rule it names: watch it fail before the change, or break that rule in the smallest way and restore it (VER1, VER2). Run tests only as RUN1 in the Test Runs guideline (`.ai/guidelines/test-runs/guidelines.blade.php`) says: the targeted run of the test files you write or change, then the default run at the end (VER8). The tests must pass, and never by weakening an assertion (VER6).
5. Check every applicable item in `rules/review.md` and every selected rule file. Resolve every mismatch before completion.

## Rule index

Most changes need more than one rule file.

| Subject | Rule file |
| --- | --- |
| Designing any test: specification, input classes, speed, and grouping (always read) | [`rules/test-design.md`](rules/test-design.md) |
| Where test files live and which test tools the project uses | [`rules/test-conventions.md`](rules/test-conventions.md) |
| Test framework features that may already do the work | [`rules/finding-features.md`](rules/finding-features.md) |
| File layout, test names, and groups | [`rules/naming.md`](rules/naming.md) |
| Arrange-act-assert and choosing the correct assertion | [`rules/assertions.md`](rules/assertions.md) |
| Endpoint coverage, authentication, authorization, tenant isolation, validation, and browser tests | [`rules/endpoint-tests.md`](rules/endpoint-tests.md) |
| Factories, test data ownership, and repeated input values | [`rules/test-data.md`](rules/test-data.md) |
| Fakes, mocks, outbound HTTP, time, randomness, and databases | [`rules/isolation.md`](rules/isolation.md) |
| Escaping, injection, cross-tenant access, and privilege checks | [`rules/security.md`](rules/security.md) |
| Finding a slow suite, file, or test (Tia profile, timing, xhprof) and environment settings | [`rules/performance.md`](rules/performance.md) |
| What Tia reruns, replays, and cannot see, and hub files | [`rules/test-impact-analysis.md`](rules/test-impact-analysis.md) |
| The project's test run setup, run timings, and test databases | [`rules/test-runs.md`](rules/test-runs.md) |
| Reviewing a test or suite | [`rules/review.md`](rules/review.md) |
