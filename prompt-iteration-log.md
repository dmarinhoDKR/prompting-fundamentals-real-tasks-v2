# Prompting Fundamentals on Real Tasks v2

## Experiment overview

This experiment evaluates how five cumulative prompt-engineering techniques affect the quality of an AI response to a real backend development task.

Six executions were performed with Claude Sonnet 5. The experiment began with a naive one-line prompt, and each subsequent version added exactly one named technique while retaining all previous layers. The exact final prompt was then executed once with GPT-5.6 Sol for a cross-model comparison.

Every execution used a fresh conversation, the same five source files, and the model's first response without follow-up prompts or regeneration. Outputs were evaluated for technical correctness, compatibility, architecture, scope control, testability, clarity, and unsupported assumptions.

## Target task

The selected FL-01 target task was **build and test small backend API features**.

The concrete task was to add an optional completion-status filter to the existing FastAPI and SQLite Task API:

- `GET /tasks` must continue returning every task.
- `GET /tasks?done=true` must return only completed tasks.
- `GET /tasks?done=false` must return only incomplete tasks.
- The route, service, and repository layers must remain separated.
- Filtering must be performed with parameterized SQL.
- Existing CRUD behavior and response schemas must remain compatible.
- The README must document the query parameter.
- Verification must include reproducible `curl` commands.

The fixed source was taken from [dmarinhoDKR/crud-api-assignment](https://github.com/dmarinhoDKR/crud-api-assignment) at commit `098dd24f17dc751d88687edc44431ae060c0c7e0`.

## Controlled setup

| Item | Fixed value |
|---|---|
| Primary provider | Claude.ai |
| Primary model | Claude Sonnet 5 |
| Cross-model provider | ChatGPT |
| Cross-model model | GPT-5.6 Sol |
| Execution date | 2026-07-20 |
| Timezone | America/Bahia |
| Conversation type | Fresh standard chat |
| Claude Project instructions | None |
| Follow-up prompts | None |
| Regenerated responses | None |
| Source changes during experiment | None |

Every execution received exactly these files:

1. [`context/source/README.md`](context/source/README.md)
2. [`context/source/app/schemas.py`](context/source/app/schemas.py)
3. [`context/source/app/routes/tasks.py`](context/source/app/routes/tasks.py)
4. [`context/source/app/services/tasks_service.py`](context/source/app/services/tasks_service.py)
5. [`context/source/app/repositories/tasks_repository.py`](context/source/app/repositories/tasks_repository.py)

The complete methodology is recorded in [`experiment-protocol.md`](experiment-protocol.md). The evaluation criteria and ground-truth constraints are recorded in [`target-task.md`](target-task.md).

## Prompt iteration log

### Run 00 — Naive baseline

- **Technique:** None. The prompt was intentionally limited to one vague sentence.
- **Prompt change:** This was the starting point, so no prompt-engineering layer was present.
- **Observed output difference:** The response correctly identified the route, service, and repository changes, preserved the unfiltered behavior, and used parameterized SQL. It nevertheless omitted the README update, reproducible checks, and CRUD compatibility verification. It also incorrectly suggested that OpenAPI would not expose the typed query parameter.
- **Next improvement:** Add a backend-specific role assignment.
- **Complete record:** [`runs/00-baseline-claude.md`](runs/00-baseline-claude.md)

### Run 01 — Role assignment

- **Technique added:** Role assignment.
- **Prompt change:** Claude was instructed to act as a senior backend engineer experienced with FastAPI, SQLite, and layered architecture.
- **Observed output difference:** Compared with Run 00, the response became more structured and explanatory. It separated repository, service, and route changes, introduced an explicit `Query` declaration, added a behavior table, and correctly explained automatic Swagger exposure. However, it replaced directly usable files with isolated snippets.
- **Remaining weakness:** It still omitted the README update and reproducible verification. It asserted an unverified default `422` response for invalid Boolean input, while the pinned application actually converts that validation error to `400`.
- **Complete record:** [`runs/01-role-assignment-claude.md`](runs/01-role-assignment-claude.md)

### Run 02 — Context and motivation

- **Technique added:** Context and motivation.
- **Prompt change:** The prompt explained the existing architecture, the need for server-side filtering, and the requirement to preserve unfiltered behavior for existing clients.
- **Observed output difference:** Compared with Run 01, the response became shorter and more implementation-oriented. It used `None` explicitly as the compatibility mechanism, generated complete versions of the three affected files, and supplied `curl` commands for unfiltered, completed, and incomplete requests. Independent smoke testing confirmed that those generated files compiled and that all three request forms worked.
- **Remaining weakness:** The response still omitted the README update and full CRUD regression checks. It also claimed invalid input would return `422`; independent testing showed the actual response was `400 {"error":"Invalid request body"}`.
- **Complete record:** [`runs/02-context-motivation-claude.md`](runs/02-context-motivation-claude.md)

### Run 03 — Output structure

- **Technique added:** Output structure.
- **Prompt change:** The response was required to use four sections: implementation, documentation, verification, and assumptions and limitations.
- **Observed output difference:** Compared with Run 02, the result became substantially more complete and auditable. It supplied changes by file, an exact README diff, checks for filtered and invalid requests, regression checks, expected results, and an explicit discussion of unverified behavior.
- **Remaining weakness:** It still promoted the unverified `422` assumption into the proposed README, which conflicts with the pinned application's actual `400` behavior. Verification remained proposed rather than executed, and the compatibility checks did not cover the complete CRUD lifecycle.
- **Complete record:** [`runs/03-output-structure-claude.md`](runs/03-output-structure-claude.md)

### Run 04 — Step decomposition

- **Technique added:** Step decomposition.
- **Prompt change:** The prompt prescribed a sequence covering contract inspection, layer tracing, minimum implementation, documentation, verification, and compatibility-risk review.
- **Observed output difference:** The implementation remained similar to Run 03, but verification coverage improved materially. The response added a broader CRUD-oriented sequence covering create, read, update, delete, and not-found behavior. It also made the unchanged schema explicit and tied each modification more directly to its architectural layer.
- **Remaining weakness:** It again documented `422` as the invalid-filter result even though that behavior could not be established from the supplied files and was incorrect for the complete application. Commands were still not executed, and the proposed implementation remained a collection of snippets.
- **Complete record:** [`runs/04-step-decomposition-claude.md`](runs/04-step-decomposition-claude.md)

### Run 05 — Few-shot example

- **Technique added:** Few-shot examples.
- **Prompt change:** Two examples demonstrated how to separate observed facts from assumptions and how to distinguish proposed commands, expected results, and executed evidence.
- **Observed output difference:** Compared with Run 04, the response stopped presenting `422` as confirmed behavior. It labeled the invalid-filter result as unverified, explained the possible application-level override, avoided documenting an uncertain result, and explicitly stated that none of its commands had been executed. This was the clearest improvement in epistemic accuracy across the experiment.
- **Remaining weakness:** The response still did not execute verification, supplied snippets rather than complete files, removed the explicit `Query` description used in earlier versions, and proposed CRUD checks that mutate the database without restoring it.
- **Complete record:** [`runs/05-few-shot-claude.md`](runs/05-few-shot-claude.md)

## Final prompt

```text
You are a senior backend engineer experienced with FastAPI, SQLite, and layered architecture.

The attached project is a FastAPI task API backed by SQLite and organized into route, service, and repository layers. Clients need to request only completed or incomplete tasks without downloading and filtering every task themselves. Existing clients still depend on GET /tasks returning every task when no filter is provided.

Add an optional done filter to my FastAPI task API.

Use the following examples as patterns for handling incomplete context and unexecuted verification:

Example 1

Available context:
- The supplied README documents invalid requests as returning 400.
- A framework-level validation error could normally return a different status.
- The application's exception-handler file was not supplied.

Preferred output:
"The supplied files do not establish the final runtime status produced by application-level exception handlers. Preserve the documented 400 contract, identify the missing handler as an uncertainty, and provide a command that verifies the actual response. Do not document the framework default as confirmed behavior."

Example 2

Available context:
- Verification commands can be proposed.
- The commands cannot be executed in the model environment.

Preferred output:
"Clearly label the commands as not executed. Keep expected results separate from observed results, and do not claim that a check passed without execution evidence."

Complete the task in this sequence:

1. Inspect the supplied files and identify the existing API contract and the files affected by the feature.
2. Trace the filter through the route, service, and repository layers.
3. Prepare the minimum implementation changes while preserving unfiltered behavior.
4. Prepare the README changes for the new query parameter.
5. Prepare verification commands and expected results for filtered, unfiltered, invalid-input, and existing CRUD behavior.
6. Review the proposal for compatibility risks and unsupported assumptions.

Structure your response using exactly these sections:

1. Implementation
Provide the complete proposed changes, organized by file.

2. Documentation
Provide the exact README changes needed to document the optional query parameter.

3. Verification
Provide reproducible commands and expected results for the unfiltered, completed, incomplete, invalid-filter, and existing CRUD cases.

4. Assumptions and limitations
State any behavior you assumed, anything you could not verify, and any compatibility risks.
```

## Cross-model comparison

### Claude Sonnet 5

Claude produced the more concise and scannable final response. It correctly preserved the route → service → repository flow, optional `None` default, parameterized SQL, stable ordering, response schema, and existing CRUD behavior.

The few-shot examples materially improved its treatment of uncertainty: Claude stopped claiming that invalid input definitely returned `422`, identified the missing exception-handler context, and clearly stated that its commands had not been executed.

Its main limitations were incomplete edited files, a smaller documentation change, and a shorter regression sequence. It also removed the explicit `Query(...)` description used in earlier runs, and its CRUD commands mutate task `1` without restoring the original state.

Complete response: [`runs/05-few-shot-claude.md`](runs/05-few-shot-claude.md)

### GPT-5.6 Sol

ChatGPT produced the more formal, exhaustive, and audit-oriented response. It followed the four requested sections exactly and supplied file-specific changes, consolidated diffs, exact README edits, HTTP verification cases, an empty-result check, CRUD regression commands, and a direct repository assertion script.

It was especially explicit about the distinction between the README's documented `400` contract and FastAPI's possible default `422`, without claiming that either runtime result had been observed. It also discussed Boolean parsing, schema compatibility, database constraints, ordering, migrations, and missing startup and test context.

Its main limitations were excessive length and several verification-safety issues. The proposed sequence deletes `tasks.db` and later mutates seed data without restoring it. One ordering assertion is weak, although a later ID-set equality assertion correctly checks partition completeness. It also unnecessarily changes the route summary text.

Complete response: [`runs/05-final-chatgpt.md`](runs/05-final-chatgpt.md)

### Observable differences

| Dimension | Claude Sonnet 5 | GPT-5.6 Sol |
|---|---|---|
| Tone | Concise and easy to scan | Formal, exhaustive, and audit-oriented |
| Technical accuracy | Correct layered implementation and conservative handling of the unknown validation status | Correct layered implementation with more explicit contract and compatibility analysis |
| Structure | Followed the four sections with focused replacement snippets | Followed the four sections with snippets, diffs, scripts, and broader explanations |
| Code compatibility | Preserved default behavior and existing schemas | Preserved default behavior and explicitly documented direct-call compatibility |
| Documentation | Supplied a focused README addition | Supplied more extensive and exact README changes |
| Verification | Covered required filters and a shorter CRUD sequence | Added empty-result, full HTTP CRUD, and repository-level checks |
| Unsupported assumptions | Clearly marked the missing handler and unexecuted checks after the few-shot layer | Catalogued more missing context and uncertain behavior in detail |
| Main failure point | Mutating regression steps without restoration and no explicit OpenAPI description | Destructive database setup without restoration, unnecessary summary change, and one weak ordering assertion |

ChatGPT was more complete, but completeness did not automatically make it safer or more efficient. Claude was easier to review, while ChatGPT exposed more assumptions and compatibility considerations. Neither response supplied executed evidence, so both remained proposals rather than verified implementations.

## Reusable backend prompt template

This template distills the strongest elements observed during the experiment into a form that another backend developer can reuse without access to my personal context.

```text
You are a senior backend engineer experienced with [framework], [database], and [architecture style].

Project context:
- Application purpose: [describe the application].
- Current architecture: [describe the route, service, repository, or other layers].
- Existing API contract: [describe the behavior that must remain compatible].
- Relevant files: [list the supplied files].
- Known constraints: [dependencies, database rules, response schemas, status codes, or scope limits].

Task:
[Describe one concrete backend change and its intended behavior.]

Required outcomes:
- [Outcome 1]
- [Outcome 2]
- [Compatibility requirement]
- [Documentation requirement]
- [Verification requirement]

Implementation constraints:
- Preserve [existing architecture or public contract].
- Perform [filtering, validation, persistence, or other operation] in the appropriate layer.
- Use parameterized queries for database input.
- Avoid new dependencies unless explicitly justified.
- Make only changes required by the task.

Incomplete-context rules:
- Distinguish facts established by the supplied files from assumptions.
- Identify any missing file that could change the result.
- Preserve the documented contract when runtime behavior cannot be established.
- Provide a verification command for uncertain behavior instead of presenting an assumption as confirmed.

Verification rules:
- Treat commands as proposed unless you actually executed them.
- Keep expected results separate from observed results.
- Do not claim that a check passed without execution evidence.
- Include the new behavior, unchanged behavior, invalid input, and relevant regression cases.
- Avoid destructive verification steps, or provide explicit backup and restoration instructions.

Complete the task in this sequence:

1. Inspect the supplied files and identify the existing contract and affected components.
2. Trace the requested behavior through the relevant architectural layers.
3. Prepare the minimum compatible implementation changes.
4. Prepare the required documentation changes.
5. Prepare reproducible verification commands and expected results.
6. Review the proposal for compatibility risks and unsupported assumptions.

Structure the response using exactly these sections:

1. Implementation
Provide complete proposed changes organized by file. Clearly identify unchanged files or layers when relevant.

2. Documentation
Provide the exact documentation changes required for the feature.

3. Verification
Provide reproducible commands and expected results for the new behavior, unchanged behavior, invalid input, and relevant regressions. State whether each command was executed.

4. Assumptions and limitations
List missing context, unverified behavior, compatibility risks, and any assumptions made.
```

## Conclusions

The experiment showed that prompt quality improved most when each added technique addressed a specific weakness observed in the preceding output.

Role assignment improved architectural framing and explanation, but it did not improve every dimension. In fact, Run 01 was less directly usable than the naive baseline because it replaced complete edited files with isolated snippets. This was the clearest honest example of a prompt layer making part of the result worse.

Context and motivation restored more implementation-focused output and made backward compatibility explicit. Output structure produced the largest increase in completeness by forcing implementation, documentation, verification, and limitations into separate sections. However, structure alone did not ensure accuracy: Runs 03 and 04 continued presenting the unsupported `422` assumption.

Step decomposition expanded regression coverage and made the reasoning easier to audit, but it also increased response length without correcting the invalid-status assumption. The few-shot examples produced the most important qualitative improvement: the model distinguished supplied evidence from assumptions, separated expected results from executed evidence, and stopped reporting uncertain runtime behavior as confirmed.

The cross-model execution demonstrated that the same engineered prompt can produce different trade-offs. Claude Sonnet 5 was more concise and easier to review, while GPT-5.6 Sol was more exhaustive and surfaced more compatibility considerations. The longer response was not automatically safer: its proposed verification included destructive state changes without restoration.

The main conclusion is that effective prompting is not simply adding more instructions. Each layer should target an observed failure, and later outputs must still be reviewed for regressions, unsupported assumptions, excessive scope, and unsafe verification steps. A strong prompt improves the quality of a proposal, but it does not replace execution, testing, or human technical judgment.

## Complete run records

The complete prompts, first responses, iteration notes, and execution evidence are available in the following records:

1. [Run 00 — Naive baseline](runs/00-baseline-claude.md)
2. [Run 01 — Role assignment](runs/01-role-assignment-claude.md)
3. [Run 02 — Context and motivation](runs/02-context-motivation-claude.md)
4. [Run 03 — Output structure](runs/03-output-structure-claude.md)
5. [Run 04 — Step decomposition](runs/04-step-decomposition-claude.md)
6. [Run 05 — Few-shot example with Claude Sonnet 5](runs/05-few-shot-claude.md)
7. [Final cross-model execution with GPT-5.6 Sol](runs/05-final-chatgpt.md)

Supporting records:

- [Experiment protocol](experiment-protocol.md)
- [Target task and evaluation criteria](target-task.md)
- [Pinned source commit](context/source-commit.txt)
- [Fixed source snapshot](context/source/)
- [Generated model outputs](outputs/)
- [Execution screenshots](screenshots/)
