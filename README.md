# Домашнее задание 6: статический анализ и CI

Проект исправлен и настроен для последовательного запуска Black, Flake8,
flake8-cognitive-complexity, Pyrefly, Vulture, Bandit и Pytest.

## Локальный запуск

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python scripts/run_static_analysis.py
```

Фактический отчёт сохраняется в `reports/static-analysis.md`. В GitHub Actions
этот же файл публикуется в summary задания и загружается как artifact
`static-analysis-report`.

Перед сдачей создайте публичный репозиторий и замените содержимое
`GitHubURL.txt` на его URL.

## Дополнительная диагностика для отчёта на 10 баллов

После основной цепочки выполните:

```bash
.venv/bin/python scripts/collect_diagnostics.py
```

Скрипт собирает вывод анализаторов для исходного архива и полный анализ
тестов в `reports/additional-diagnostics.md`. Это не заменяет обязательные
проверки. `reports/source-changes.diff` содержит точные изменения исходников
и тестов. `reports/previous-local-run.md` — исторический локальный отчёт,
не подтверждение нового CI. Для сдачи используйте свежий artifact из Actions.
