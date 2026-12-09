# ДЗ 6 — Статический анализ и CI

Репозиторий: https://github.com/aveselinovich/test_task6

## Запуск локально

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python scripts/run_static_analysis.py
```

Для системных тестов требуется Java 17.

Порядок проверок: Black, Flake8, когнитивная сложность, Pyrefly, Vulture, Bandit, pytest.

Дополнительная диагностика исходного кода и тестов:

```bash
.venv/bin/python scripts/collect_diagnostics.py
```

## Отчёты

- `ANALYTICAL_REPORT.md` — описание исправлений и настроек.
- `reports/static-analysis.md` — результаты обязательных проверок.
- `reports/additional-diagnostics.md` — дополнительный анализ.
- `reports/source-changes.diff` — diff первоначального этапа исправлений.

В GitHub Actions отчёты доступны в artifact `static-analysis-report`.
