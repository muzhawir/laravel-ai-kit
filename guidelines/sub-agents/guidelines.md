# Sub-Agents (AGT)

**This guideline is the user's standing request to use sub-agents**: dispatch them on your own whenever the split pays off, without
waiting to be asked, and say what you dispatched. Staying single-agent on work that fits AGT1 breaks this guideline as much as a careless
split does. **Load the `/dispatch-sub-agents` skill before the first dispatch of a session**: it holds AGT4 to AGT9, how to write the
prompt, which actions to forbid, and how to verify the result. Each rule has an ID (e.g. AGT3) for reports to cite and names the principles
it rests on.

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
