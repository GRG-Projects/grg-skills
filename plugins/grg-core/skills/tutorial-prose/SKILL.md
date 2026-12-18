---
name: tutorial-prose
description: Make tutorial and example prose explain why each step is done (the problem it solves, the reason for a parameter value, what to look for in the output) instead of narrating what the code does ("Now we load the data", "Let's import the modules", "Create sphere data with positions and colors"). Use when writing or editing a tutorial, example or CLI doc page, when reviewing one, or when asked to make tutorial text explain rather than narrate.
metadata:
  invokes: project
---

# Tutorial prose

The code already shows what a tutorial does; its text earns its place by saying why. Which tutorials a code change outdates belongs to `check-tutorials`.

## Invokes
- `project` (invoke skill `project`): first, for `$TUTORIALS`.

## Mode
`apply` (from `develop`, or asked to fix tutorial text): rewrite. `check` (from `review`): report only, never edit.

## Rules
1. Prose = the module docstring, each text cell (the `#` block after a `####...` separator line) and, in `.rst` and `.md` pages, the paragraphs around code blocks. Never check `#` comments inside code cells: they help the reader follow the tutorial.
2. Narration = a sentence the reader loses nothing from once they read the code next to it: it names the step (`Let's load the necessary modules`, `First import the necessary modules.`, `Now the moving image`, `Create sphere data with positions, colors, and radii.`), announces the next cell (`Next, we will ...`, `Here we ...`), or repeats a call, argument or value the cell shows.
3. Every sentence gives at least one of: why the step is needed (the problem it solves, what goes wrong without it); why this function, parameter value or data over the obvious alternative (`Since the data has 67 volumes, patch_radius=2 gives a 5x5x5 window of 125 voxels, more voxels than volumes.`); what to look for in the output and what it means; when a reader should do it differently; the model, assumption or citation behind it.
4. Fix narration: rewrite it to the reason when the cell has one (`Create billboard spheres.` -> `Impostors draw each sphere as one camera-facing quad, so thousands stay cheap to render.`); delete it when it has none. A text cell left empty loses its separator line too, so its code joins the previous cell.
5. Keep titles, the intro saying which problem the tutorial solves, citations (`:footcite:`, `:ref:`), data credits and download sizes, and output interpretation. State only reasons the code, its docstrings or the cited sources support; never invent one.
6. Write as `we` or the imperative, one idea per sentence, without filler (`simply`, `basically`, `Note that`, `go ahead and`).
7. Scope: prose lines the diff adds or changes in $TUTORIALS, or all prose in files the user names. Never reword untouched prose.

## Steps
1. PROSE = prose on added lines of DIFF (the caller's diff, else `git diff -U0 HEAD -- $TUTORIALS`, plus all prose in untracked files under $TUTORIALS), or all prose in the files the user names.
2. For each sentence, read the code cell it introduces and the output it describes; classify it by rules 2-3.
3. `apply`: rewrite or delete per rules 4-6; a reason rule 5 cannot support stays as written and is listed as `needs reason`. `check`: report.

## Output
`apply`: `path:line: rewritten: <before> -> <after>`, `path:line: removed: <before>`, `path:line: needs reason: <sentence>`. `check`: `path:line: narration: <sentence>: <rewrite>|delete|needs reason`. None: `Tutorial prose explains`.
