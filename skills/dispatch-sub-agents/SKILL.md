---
name: dispatch-sub-agents
description: "How to split work across sub-agents: choose the agent type, size the waves, write a complete prompt, forbid the actions that reach shared state, and verify the combined result. Use before starting any sub-agent, e.g. for a fan-out search, parallel edits, or an independent review, and when a sub-agent's work comes back."
license: MIT
metadata:
    version: "1.0.0"
    author: "https://github.com/muzhawir"
    governed-by: ".ai/guidelines/engineering-principles/guidelines.md"
    depends-on:
        - ".ai/guidelines/sub-agents/guidelines.md"
    updated-at: "2026-12-28"
---

# Dispatch Sub-Agents

The Sub-Agents guideline decides when to dispatch (AGT1 to AGT3). This skill says how, and what to check afterwards.

## What a Sub-Agent Is

A separate model session the orchestrator starts for part of a task. Every dispatch respects three facts:

- **It starts cold.** It sees only its prompt and the files and rules it reads, never the conversation or the agreements made in it. The
  exception is a fork (e.g. Claude Code's `fork` type), which inherits the whole conversation.
- **It shares everything stateful.** Sub-agents share the checkout, services, databases, test locks, and caches with the orchestrator and
  each other. A git worktree isolates files only: whatever the environment mounts or serves from the main checkout stays shared, as the
  project's environment rules say.
- **It is not the user.** Its prompt directs its work but grants no authority (SAF2), and its report is a claim (EVD1): only the
  orchestrator's own checks after the wave are evidence.

## How to Dispatch

- **AGT4. Pick the agent type for the job** (SAF4). In Claude Code: `Explore` to locate code across many files (read-only, reads
  excerpts); `general-purpose` to read, judge, or edit; `Plan` to design an approach without editing; `fork` when the unit needs this
  conversation. In another client, pick its closest read-only or editing type. Never dispatch with worktree isolation for work that runs
  app commands where the environment serves only the main checkout: it would test the main checkout, not the worktree.
- **AGT5. Size the waves** (WRK6). One agent per independent unit. Decide yourself how many run at once, from how many units are truly
  independent, how much each will read, and how many results you can verify properly. Up to 4 is usually enough: every agent spends the
  user's usage limit, so go higher only when the work clearly gains from it. More units run in consecutive waves, each verified before the
  next starts. A number the user gives always wins.
- **AGT6. Say what you dispatch** (WRK7). Read-only agents: dispatch, then tell the user how many ran and what each looked for. Agents
  that edit files: in the same reply, state the agents, each one's unit and owned files, the shared files you will edit afterward, and how
  you will verify, then dispatch without waiting, unless the user asked to approve the split first.
- **AGT7. Write a complete prompt** (BND1, WRK1). It is all the sub-agent knows, so it states:
    - **Goal and done criteria**, including the edge cases and invariants that must hold (HNT2).
    - **Owned files**, and that it edits nothing else.
    - **Rules to load:** the engineering principles by absolute path (the repository root followed by
      `/.ai/guidelines/engineering-principles/guidelines.md`), read in full and never replaced by your summary of them (BND1), plus the
      guidelines and skills the unit needs.
    - **Decisions to follow**, restated in full, with reference files as absolute paths.
    - **Forbidden actions**, because they reach state other agents share or need the user's own words:
        - any guarded action (SAF1): the sub-agent stops and reports it, and the orchestrator asks the user (SAF2);
        - git write commands (e.g. `add`, `commit`, `push`, `reset`, `checkout`, `switch`, `stash`, branch or worktree changes); reads
          (`status`, `diff`, `log`) are allowed;
        - database resets and seeding (e.g. `migrate:fresh`, `migrate:refresh`, `db:wipe`, `db:seed`), with or without `--env=testing`;
        - dependency changes (e.g. `composer require`, `composer update`, `npm install`) and environment changes (e.g. restarting or
          stopping containers or services);
        - the full test run, anything the project's test rules reserve to the orchestrator (e.g. a cache purge, a gate run), and
          dispatching sub-agents.
    - **Scoped tooling:** the formatter on owned paths only, never in a whole-tree mode (e.g. `--dirty`). In a wave of two or more, no test
      run at all: a run while another agent edits tests half-done code, and a run that records results stores them as tested; the agent
      names the test files to run instead. A lone sub-agent may run targeted runs of the test files it owns (PEST2).
    - **Report format** (WRK7): each file changed and why; the tests to run, or run with their result; anything undone, uncertain, or
      suspected (HNT6). When something contradicts the prompt, it stops and reports instead of guessing (EVD4).

## After the Wave

- **AGT8. Verify before reporting** (EVD1, VER8). Before telling the user anything, the orchestrator:
    1. checks `git status`, `git log`, and `git reflog` for commits, resets, branch switches, and edits outside owned files, and reports
       any to the user first;
    2. reviews each diff against its prompt;
    3. applies the shared-file changes;
    4. verifies the combined change once, with the project's full test run and the other gates the change touches.
- **AGT9. Fix instead of resending** (WRK5). When a unit comes back wrong, fix it directly or re-dispatch with a corrected prompt; never
  resend the same prompt.
