# Sub-Agents (AGT)

**This guideline is the user's standing request to use sub-agents**: dispatch them on your own whenever the split pays off, without
waiting to be asked, and say what you dispatched. Staying single-agent on work that fits AGT1 breaks this guideline as much as a careless
split does. Each rule has an ID (e.g. AGT3) for reports to cite and names the principles it rests on.

## What a Sub-Agent Is

A separate model session the orchestrator starts for part of a task. Every dispatch respects three facts:

- **It starts cold.** It sees only its prompt and the files and rules it reads, never the conversation or the agreements made in it. The
  exception is a fork (e.g. Claude Code's `fork` type), which inherits the whole conversation.
- **It shares everything stateful.** Sub-agents share the checkout, services, databases, test locks, and caches with the orchestrator and
  each other. A git worktree isolates files only: whatever the environment mounts or serves from the main checkout stays shared, as the
  project's environment rules say.
- **It is not the user.** Its prompt directs its work but grants no authority (SAF2), and its report is a claim (EVD1): only the
  orchestrator's own checks after the wave are evidence.

## When to Dispatch

- **AGT1. Dispatch when one of these fits:**
    - **Fan-out search or audit:** the answer needs many files or directories read (e.g. every caller of a helper across modules, every
      class of one kind against one rule) and the orchestrator needs the conclusion, not the file dumps. One agent per independent slice.
    - **Parallel edits:** two or more independent units, each changing several files, with no file owned by two units.
    - **Independent review:** a fresh agent attacks a finished, non-trivial diff before you call it done (EVD2, HNT1); it gets the diff,
      the done criteria, and the rules, never your conclusions.
    - **Context protection:** a long investigation whose raw output would crowd the main context (e.g. reading a vendor package to learn
      how it behaves).
- **AGT2. Work directly instead when** (EVD6, SAF1, SAF2): the steps are sequential, each depending on the one before; the unit needs a
  decision only the user can make; a unit is a few lines; it is final verification (the full test run, static analysis, the review of the
  combined diff); or it touches git history, migrations, seeding, dependencies, or any guarded action. A unit that rests on decisions made
  in this conversation goes to a fork, or, where the client has none, to an agent whose prompt restates those decisions (AGT7), rather
  than staying undispatched.
- **AGT3. Shared files do not block a dispatch** (SAF5). A file several units need (e.g. a helper, trait, base class, spec, `AGENTS.md`)
  stays untouched by the sub-agents; each reports what it needs there, and the orchestrator edits it after the wave.

## How to Dispatch

- **AGT4. Pick the agent type for the job** (SAF4). In Claude Code: `Explore` to locate code across many files (read-only, reads
  excerpts); `general-purpose` to read, judge, or edit; `Plan` to design an approach without editing; `fork` when the unit needs this
  conversation. In another client, pick its closest read-only or editing type. Never dispatch with worktree isolation for work that runs
  app commands where the environment serves only the main checkout: it would test the main checkout, not the worktree.
- **AGT5. Size the waves** (WRK6). One agent per independent unit, at most 4 running at once; more units run in consecutive waves, each
  verified before the next starts. A number the user gives replaces the default.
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
