---
name: todo
description: Keep a live todo list of the task's steps in the agent's own todo tool (TodoWrite in Claude Code, todo in omp), one item per requirement and workflow step, updated as work proceeds. Use when starting a multi-step task or when asked to track progress with a todo list.
metadata:
  invokes: ""
---

# Todo

## Tool
- Claude Code: `TodoWrite`; send the full list on every update.
- omp: `todo`; `init` once, then `start`, `done`, `append` by verbatim item text.
- Neither available: keep the list in your replies in the same format.

## Rules
1. Create the list before the first edit or command, from the caller's steps and the `clarify` requirements: one item per requirement, one per workflow step that applies, and one final `Verify` item.
2. Item text is imperative and stable (`Write failing tests for R2`). Never reword an item after creating it; omp finds items by their text.
3. Exactly one item is in progress. Mark it done as soon as it finishes, then start the next in the same response as the next tool call.
4. Mark an item done only after its check ran and passed. A failed check keeps it in progress.
5. New work found mid-task is appended, not folded into an existing item. A step that turns out unneeded is removed, never marked done.
6. Never yield with an item pending unless it is blocked; say what blocks it.

## Output
The final list with each item `done`, `removed` or `blocked (<reason>)`.
