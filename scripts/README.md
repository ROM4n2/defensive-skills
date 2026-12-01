# Shipped scripts

All shipped scripts use the Python standard library.

## Repository gates

| Script | Purpose |
|---|---|
| [`scripts/check_repo_hygiene.py`](check_repo_hygiene.py) | Large files, module line bloat, hardcoded host paths, merge conflict markers, and AST syntax checks. |
| [`scripts/check_repo_structure.py`](check_repo_structure.py) | Import cycles, module fanout, function length, nesting depth, class size, and stub/placeholder checks. |

Run both gates from the repository root:

```bash
python scripts/check_repo_hygiene.py
python scripts/check_repo_structure.py
```
