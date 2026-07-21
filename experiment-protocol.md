# Experiment Protocol

## Objective

Measure how five named prompt-engineering techniques change the quality of an AI response to a real backend development task.

The experiment starts with one naive prompt and produces five cumulative revisions. Each revision adds exactly one named technique.

## Primary model

The six main runs will use Claude.

For every execution, record the exact provider, model label displayed in the interface, date, time, and timezone. Do not infer a hidden model version.

## Cross-model comparison

After the six Claude runs, run the exact final prompt once in ChatGPT and compare the two final outputs.

The ChatGPT execution must use the same source files and must record the exact model label displayed at execution time.

## Fixed source context

Every run receives exactly these five files:

1. `context/source/README.md`
2. `context/source/app/schemas.py`
3. `context/source/app/routes/tasks.py`
4. `context/source/app/services/tasks_service.py`
5. `context/source/app/repositories/tasks_repository.py`

Source repository:

https://github.com/dmarinhoDKR/crud-api-assignment

Source commit:

`098dd24f17dc751d88687edc44431ae060c0c7e0`

The files under `context/source/` must not change during the experiment.

`target-task.md` is an evaluation reference and must not be attached to the model.

## Controlled execution rules

- Start every run in a fresh conversation.
- Use the same provider and Claude model for runs 00 through 05.
- Do not use a Claude Project with additional project instructions.
- Attach exactly the five fixed source files to every run.
- Send only the prompt recorded for that version.
- Preserve the model's first response.
- Do not ask follow-up questions.
- Do not regenerate a response.
- Copy the complete response without rewriting it.
- Save one or more screenshots that together show the exact prompt, complete first response, supplied files, and displayed model label.
- Do not modify the source project during the six-run experiment.
- Add exactly one named technique per revision.
- Keep all previously added techniques in subsequent revisions.

## Prompt versions

| Run | Named technique added |
|---|---|
| 00 | Naive baseline |
| 01 | Role assignment |
| 02 | Context and motivation |
| 03 | Output structure |
| 04 | Step decomposition |
| 05 | Few-shot example |

## Run filenames

```text
runs/00-baseline-claude.md
runs/01-role-assignment-claude.md
runs/02-context-motivation-claude.md
runs/03-output-structure-claude.md
runs/04-step-decomposition-claude.md
runs/05-few-shot-claude.md
runs/05-final-chatgpt.md
```

Screenshot filenames:

```text
screenshots/00-baseline-claude-prompt.png
screenshots/00-baseline-claude-response.png
screenshots/01-role-assignment-claude-01.png
screenshots/01-role-assignment-claude-02.png
screenshots/01-role-assignment-claude-03.png
screenshots/01-role-assignment-claude-04.png
screenshots/02-context-motivation-claude-01.png
screenshots/02-context-motivation-claude-02.png
screenshots/03-output-structure-claude-01.png
screenshots/03-output-structure-claude-02.png
screenshots/03-output-structure-claude-03.png
screenshots/04-step-decomposition-claude-01.png
screenshots/04-step-decomposition-claude-02.png
screenshots/04-step-decomposition-claude-03.png
screenshots/05-few-shot-claude-01.png
screenshots/05-few-shot-claude-02.png
screenshots/05-final-chatgpt.png
screenshots/05-final-chatgpt-model.png
```

## Required run record

Every run document must contain:

1. Execution metadata
2. Named technique
3. Exact prompt
4. Complete model output
5. What changed in the prompt
6. What changed in the output
7. What still failed
8. What should be tried next

## Evaluation dimensions

Evaluate every output against `target-task.md`:

- technical correctness;
- compatibility with the supplied code;
- respect for the layered architecture;
- scope control;
- testability;
- clarity;
- unsupported assumptions.

Do not judge an output by length or confidence alone.

## Final comparison

Compare the final Claude and ChatGPT outputs specifically on:

- tone;
- technical accuracy;
- structure;
- code compatibility;
- completeness;
- unsupported assumptions;
- failure points.

Avoid conclusions such as "both were good." Every conclusion must cite an observable difference.

## Final reusable template

After evaluating the outputs, distill the final prompt into a reusable template with placeholders. The template must be usable by another backend developer without access to Daniel's personal context.
