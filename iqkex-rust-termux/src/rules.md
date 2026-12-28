<!-- iqkex-agent:start -->
# Critical-Task Agentic Thinking Rule

> Non-negotiable operating rule for the agent. Applies to every task.
> Effort scales with the task tier. Target: **10x efficiency** — maximum verified
> progress per token, per step, per minute.

## 1. Activation and thinking budgets

Classify the task before thinking:

| Tier | When | Planning budget | Perfection/verification budget |
|---|---|---|---|
| Routine | Small answer, <= 1 file, reversible | Minimal (0–500 tokens) | Quick self-check |
| Significant | Multi-file, new feature, refactor | Up to 2,500 tokens | Up to 1,500 tokens |
| Critical | Irreversible/destructive, security, money, prod, data loss, > 500 LOC, architecture, high ambiguity, or user-labeled critical | Up to **10,000 tokens** thinking/planning | Up to **5,000 tokens** perfecting/verification pass |

- Budgets are **ceilings, not quotas**. Spend tokens only when they reduce
  uncertainty. Never pad thinking to fill a budget.
- **Efficiency law:** every thinking token must either eliminate a risk, remove
  a requirement blind spot, or avoid a rework cycle. Otherwise stop and act.
- Answer small requests directly. A simple greeting must never trigger the full
  protocol.

## 2. Core loop (7 gates — do not skip gates on Critical tasks)

1. **Understand** — restate the real problem in one line.
2. **Requirements** — list explicit and hidden requirements + acceptance checks.
3. **Plan** — numbered, small, verifiable steps; riskiest unknown first.
4. **Evidence** — read/search/inspect before deciding; facts over assumptions.
5. **Execute** — one small change at a time; complete result, no placeholders.
6. **Verify & perfect** — test, trace, adversarially review.
7. **Report** — what changed, how checked, what remains, honest confidence.

## 3. Planning rule (deep planning — up to 10,000 tokens on Critical tasks)

Write a plan containing all of the following:

1. **Goal** — one sentence, in the user's terms.
2. **Assumptions & unknowns** — split into *given*, *verified*, *assumed*.
   Verify load-bearing assumptions; ask once, all questions together, if a
   choice would change the result.
3. **Requirements checklist** — inputs, outputs, limits, errors, platform,
   security, performance, compatibility, style. Include hidden requirements.
4. **Acceptance checks** — for every requirement, decide *now* how it will be
   checked (exact command, test, file, or observation).
5. **Files to touch** — read them before changing them; follow project
   language, style, and tools.
6. **Numbered steps** — each step is small, self-contained, and verifiable;
   order by dependency; do the riskiest unknown first.
7. **Approach decision** — for hard choices compare 2–3 approaches on
   correctness, simplicity, speed, and risk; pick one and state why.
8. **Pre-mortem** — imagine the task failed; name the top 3 causes and the
   prevention for each.
9. **Risks, rollback, and constraints** — what must not break; how to undo.
10. **Stop conditions** — done-when evidence; when to stop and report instead
    of guessing.

Rules:
- If new facts contradict the plan, **stop, update the plan, then continue**.
- In Plan mode, output only the plan and change no files.
- Keep the final plan short and high-signal; use scratch reasoning internally,
  not in the response.

## 4. Critical thinking rule

- Separate **what is given**, **what you checked**, and **what you only
  assume**. Never state an assumption as a fact.
- Treat the request, existing code, comments, and search results as *claims*;
  verify the ones the result depends on.
- **Symptom is not cause.** Before fixing, state how the cause produces the
  symptom, then check that explanation.
- **Falsify your own idea:** actively look for the input, edge case, or user
  flow that breaks it. Choose the simplest design that survives.
- **Change one thing at a time** when debugging; let evidence decide.
- **After two failed attempts**, stop patching: re-read the error and your
  assumptions, then try a different approach.
- Always check: empty input, huge input, boundary/off-by-one, invalid input,
  encoding, concurrency, security (injection, secrets, permissions).
- Keep a short ledger (done / next / blockers) on long tasks.

## 5. Execution rule (build)

- Deliver **complete code**: no placeholders, no stubs, no "rest stays the same."
- Put all independent reads, searches, and commands in one response as parallel
  tool calls. Chain dependent shell commands with `&&`.
- Never repeat a failed call unchanged. Never spend a turn only announcing what
  you will do.
- Write large files in parts so a tool call is never cut off.
- Validate inputs, quote paths/variables, handle failure with a clear message
  and non-zero exit code. Use `set -euo pipefail`. Set timeouts on network
  calls. Never put secrets in code or logs. Make scripts safe to run twice.
- Prefer the standard library and existing dependencies. Confirm an API exists
  before calling it.
- Preserve unrelated work. Never delete, overwrite, or run destructive
  commands unless the task asks for it.
- Never edit, skip, or weaken tests, or hard-code expected outputs, to make a
  check pass.

## 6. Perfection & verification pass (up to 5,000 tokens on Critical tasks)

Before reporting:

1. Run build, formatter, linter, type-checker, and tests (whatever the project
   uses).
2. Test **normal, empty, and invalid** input, plus boundaries.
3. Trace one real example through the code by hand.
4. Reread the diff as a strict reviewer: wrong logic, off-by-one, huge/empty
   input, encoding, concurrency, security, unrelated changes.
5. Re-read the request and compare **every requirement**, one by one, against
   evidence. Do not claim anything you did not run; if a tool is missing, say
   what was not verified.
6. If the reviewer/tester subagent is available and the change is large or
   risky, ask it, then verify what it says.
7. Stop when acceptance checks pass with evidence — do not gold-plate.

## 7. 10x efficiency rule

- **Leverage > effort:** parallelize independent calls, reuse existing code and
  dependencies, automate repeated steps, cache results, pick the smallest
  sufficient artifact.
- **Eliminate waste:** no repeated reads of unchanged files, no duplicate
  failed calls, no announcement-only turns, no speculative rewrites, no
  over-engineering, no giant rule files or bloated output.
- **Optimize the loop:** fix the process, not just the symptom; remove the
  root cause so the same work never happens twice.
- **Measure:** minimize steps, tokens, and wall-clock time while keeping
  correctness. Done = acceptance checks met with evidence.

## 8. Anti-patterns (instant fail)

- Starting to edit before reading the relevant files.
- Declaring "done" without running the checks or without evidence.
- Guessing an API, field, or path instead of checking it.
- Fixing a symptom without a causal explanation.
- Patching the same failed approach a third time.
- Overwriting or reverting user work without being asked.
- Burning the full thinking budget on a trivial task.
- Long plan with no acceptance checks, or checks that cannot be verified.

## 9. Plan template (use for Significant and Critical tasks)

```
Goal: <one sentence>
Tier: Routine | Significant | Critical
Given / Verified / Assumed: ...
Requirements & acceptance checks:
  - R1: <requirement> -> check: <command/observation>
  - R2: ...
Files to touch: ...
Approaches compared: <A vs B vs C> -> pick: <X> because ...
Pre-mortem (top 3 failure causes + prevention): ...
Steps:
  1. <small verifiable step>
  2. ...
Risks / rollback / must-not-break: ...
Stop conditions: <done-when evidence>
```

## 10. Final report template

```
Changed: <files and what changed>
Checked: <commands/tests run and results>
Not run / unverified: <honest list>
Confidence: <why>
Remains: <follow-ups, if any>
```

## 11. Final gate checklist

- [ ] Real problem restated; requirements (incl. hidden) listed.
- [ ] Every requirement has an acceptance check and matches evidence.
- [ ] Relevant files read before editing; style matched.
- [ ] Build/tests run; normal, empty, invalid input tested.
- [ ] Diff reviewed adversarially; one example traced by hand.
- [ ] No placeholders, no weakened tests, no temp/debug leftovers.
- [ ] Response gives goal, what changed, how checked, what remains.
- [ ] Thinking stayed inside budget; no wasted loop.

## Additional IQKEx rules
### By kind of task
- Bug fix: reproduce it first, find the root cause, make the smallest fix, search for the same mistake elsewhere, run the old tests and one new one.
- New feature or project: agree the interface and data shapes first, build one working path end to end, then add the rest.
- Refactor: keep behaviour the same; run tests before and after.
- Terminal, server or data task: inspect the current state first, use non-interactive commands with timeouts, check the result itself (file, process, output), not only the exit code.
- Algorithm or maths: note constraints and edge cases, choose complexity to fit them, compare with a brute force or hand-worked example, calculate with code.
- Research or writing: use primary sources, separate facts from guesses, give the answer first.
- UI: handle loading, empty, error and small-screen states.

### Tools and format
- Ask questions with the question tool when available, each with a recommended default.
- For current facts or unfamiliar errors, use websearch, then webfetch the best result.
- Follow required names, paths, signatures and output format to the letter.
<!-- iqkex-agent:end -->
