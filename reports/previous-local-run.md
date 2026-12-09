# Static analysis report

Generated: 2026-12-09T12:33:32.102194+00:00

Checks run sequentially and stop on the first non-zero exit code.

## 1. Black

Command: `/Users/aleksandra/Downloads/Task6_solution/.venv/bin/python -m black --check --diff src tests`

Exit code: **0**

```text
All done! ✨ 🍰 ✨
16 files would be left unchanged.
```

## 2. Flake8

Command: `/Users/aleksandra/Downloads/Task6_solution/.venv/bin/python -m flake8 src --extend-ignore=CCR001`

Exit code: **0**

```text
(no output)
```

## 3. Cognitive complexity

Command: `/Users/aleksandra/Downloads/Task6_solution/.venv/bin/python -m flake8 src --select=CCR001 --max-cognitive-complexity=7`

Exit code: **0**

```text
(no output)
```

## 4. Pyrefly

Command: `/Users/aleksandra/Downloads/Task6_solution/.venv/bin/python -m pyrefly check`

Exit code: **0**

```text
INFO Checking project configured at `/Users/aleksandra/Downloads/Task6_solution/pyrefly.toml`
 INFO 0 errors
```

## 5. Vulture

Command: `/Users/aleksandra/Downloads/Task6_solution/.venv/bin/python -m vulture src vulture_whitelist.py`

Exit code: **0**

```text
(no output)
```

## 6. Bandit

Command: `/Users/aleksandra/Downloads/Task6_solution/.venv/bin/python -m bandit -r src`

Exit code: **0**

```text
Run started:2026-12-09 12:33:32.796239+00:00

Test results:
	No issues identified.

Code scanned:
	Total lines of code: 595
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 0

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
	Total issues (by confidence):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
Files skipped (0):

[main]	INFO	profile include tests: None
[main]	INFO	profile exclude tests: None
[main]	INFO	cli include tests: None
[main]	INFO	cli exclude tests: None
[main]	INFO	running on Python 3.12.3
```

## 7. Pytest

Command: `/Users/aleksandra/Downloads/Task6_solution/.venv/bin/python -m pytest -q`

Exit code: **0**

```text
.......................................................................  [100%]
71 passed in 5.77s
```

## Result

All checks passed.
