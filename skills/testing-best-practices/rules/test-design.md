# Test Design (TDS) - MANDATORY

The suite only grows, and every test is paid for again on every run that reaches it: a test that is slow, redundant, or
scattered costs the whole team a little more every day, even with parallel workers and test impact analysis. So every
test is written to be **correct, formally reasoned, fast, and organized**, all four at once: none of them is traded for
another. These rules bind every test you write or change, in any framework, on top of the Engineering Principles; a
framework or package named below is only an example. Each rule has an ID (e.g. TDS2) for reports to cite and names the principles it
rests on.

## Formal Verification Mindset

PHP has no proof checker, so the reasoning a proof would demand is done by hand and written down as tests. A test suite
written this way is an argument that the code meets its specification for **every** input and state, not a collection
of examples that happened to pass.

- **TDS1. Specify before you test** (WRK1, EVD6). Before writing a test, state the specification of the unit it covers,
  in the test names, `describe()` titles, and a short comment where the code cannot say it:
    - **preconditions**: what callers must guarantee, and what the unit does when they do not (rejects, throws, never
      guesses; COR5);
    - **postconditions**: what holds after each operation, stated as values a test can assert (the stored row, the
      returned value, the refusal);
    - **invariants**: what holds in every reachable state (e.g. a total equals its rows; at most one active record per
      owner; a range never ends before it starts) (COR1);
    - **the state machine**, when behavior depends on a stage: its states, its allowed transitions, and every forbidden
      one (COR3).
  A test with no statable property behind it proves nothing; find the property or do not write the test.
- **TDS2. Partition the input space and cover every part** (HNT2, VER4). Split each input and state into the equivalence
  classes the rule treats alike, from the rule's own boundaries: e.g. below, at, and above a limit; empty, one, many;
  each lifecycle state; each role. One case per class and one per boundary, on both sides, is the completeness argument:
  name the classes in the test or dataset names so a reader can check none is missing. Two cases from the same class
  prove nothing more than one and cost twice (TDS6).
- **TDS3. Exhaust finite domains from their source** (VER4, COR5). When an input ranges over a closed set (an enum's
  cases, the roles, the states of a machine, each state × transition pair, allowed and forbidden), test **every** member,
  with the dataset built from the set itself (e.g. `Enum::cases()`, the role list the policy reads), never from a
  hand-picked subset. A new member then either passes the rule or fails a test the day it is added; it can never be
  silently uncovered. A branch over a closed set is also tested for the rejection of a value outside it.
- **TDS4. Check invariants after every transition** (COR1, COR6). A test that drives several transitions asserts the
  invariants after each one, not only at the end, through one helper per invariant reused across tests (COR2), so the
  state in which a rule breaks is named in the failure.
- **TDS5. Every test kills a named counterexample** (VER1, VER3). For each test, know the smallest wrong implementation it
  rejects (a boundary moved by one, a condition dropped, a filter that ignores one value, an authorization check
  removed) and confirm it fails at its assertion when that mutation is made and restored. Take every expected value from
  the specification or a hand calculation, never from the code under test; where a value has two independent routes
  (e.g. a stored total and the sum of its rows, a query and the screen that lists it), assert they agree. A test that
  still passes with its rule removed is not a test: fix it before relying on it.

## Speed by Construction

- **TDS6. Prove each property at the cheapest layer that holds it** (PRF2, DSG2). Prove a rule exhaustively where it
  lives and runs cheaply (a pure function, a query, a model method), then prove the wiring once per path through the
  expensive layer (one request, one page mount, one job run). Never repeat the exhaustive proof through the expensive
  layer: e.g. a page that links each table cell to a filtered list needs the cell-to-filter mapping proven per filter
  kind at the query, and one real page round trip per filter shape, not one page round trip per cell.
- **TDS7. Pay only for what the assertion needs** (PRF1, VER5). Create only the rows the assertion reads; never render,
  mount, boot, or request inside a loop when one render plus a cheaper check proves the same thing; keep a dataset to one
  row per equivalence class (each row repeats the whole setup); keep `beforeEach()` to what every test of its block uses;
  fake time and outside services instead of waiting for them. Before adding a test that loops over many records, pages,
  or requests, measure one iteration and multiply.
- **TDS8. Measure and keep a budget** (PRF3). After writing or changing a test file, time it alone and sequentially, with
  test impact analysis off so nothing is replayed. A test above 0.5 seconds or a file above 60 seconds needs either a
  redesign by TDS6 and TDS7 or a comment stating why its cost is necessary; a file above 60 seconds also holds back every
  parallel run, because one file runs on one worker. Report the times of the files you changed.
- **TDS9. Keep tests off hub files** (PRF3). A test reruns whenever a file it executes changes. Logic placed in a file
  every test boots through (a provider, a base class, a panel or route registration, a shared test helper) makes every
  test rerun when it changes: put new logic in the narrowest class that needs it, and new test helpers in the narrowest
  helper file that serves their tests.

## Organization

- **TDS10. One context per group, never scattered** (DSG3). Group tests by the context they verify, one `describe()` per
  context, and put a new test inside the group of its context, never appended wherever the file ends. For a UI resource,
  e.g., all table tests (columns, search, sort, filters) form one group, all form tests (fields, validation, reactive
  behavior) another, all infolist or detail-view tests another, actions and authorization their own: a reader finds
  every test of a surface in one place, and a missing case is visible. Within a group, order the tests as the
  specification reads: the main behavior, then each boundary and edge class, then each denial. Follow the group names
  and order the project's framework conventions set, where they exist.
- **TDS11. Names state the rule** (VER1). A test name states the property it proves and the class of input it uses
  (e.g. "refuses an end date before the start date"), never the steps it takes or a ticket number; a dataset key names
  the equivalence class of its row.
- **TDS12. One rule, one home** (COR2). Each property is proven in one place. Before adding a test, search for one that
  already proves the property; extend that one instead of writing a second. Shared fixtures and invariant checks live in
  one helper, never copied between files.
- **TDS13. Leave touched tests better** (WRK3, VER6). When you change a test file, bring the tests you touch up to these
  rules, and report the others that fall short instead of rewriting them unasked. Never make a test faster by asserting
  less: a faster test proves every property and kills every counterexample (TDS5) the slower one did, and you say which
  ones.
