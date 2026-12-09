## What this changes, and why

<!-- What someone running the test would notice, and the reasoning behind the change. The diff shows the how. -->

## Does it touch the evidence the posts cite?

<!-- Only if it changes a path AGENTS.md lists under "Ask before changing these": a directory in
runs/, the semantic layers in dbt/ or dbt_bi/ and the models they read, the reference values or
judge instructions in grade.py and grade_layers.py, or the system prompt, questions and rule in
ask.py. Say which, and whether the runs or a post would need to change with it. Otherwise delete
this section. -->

## Checklist

- [ ] `uvx ruff@0.17.2 check .`, `uvx ruff@0.17.2 format --check .` and `uvx codespell@2.4.3` pass
- [ ] If the change touches `dbt/` or `dbt_bi/`: `dbt build` and `mf validate-configs` pass in that project
- [ ] No run log was edited by hand, and any new directory in `runs/` was checked for API keys before it was committed
- [ ] Every commit is signed off (`git commit -s`)

## Did a coding agent help? (optional)

<!-- Agents are welcome, and telling us is welcome, not required. If one helped, a line on what it
did and what you checked yourself tells a reviewer where to look. Either way, you answer for every
line and have read every one. -->
